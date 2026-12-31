#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Run the corpus against any tool that reads and checks a FLUID contract.

The tool is a program in any language. It gets one contract as a file, and it
answers with its exit code: 0 when it accepts the contract, 1 when it refuses
it. Anything else is no answer: another code, a signal, or no end in time.

    python3 conformance/check_tool.py --version 0.7.6 -- my-tool validate
    python3 conformance/check_tool.py --version 0.7.6 -- my-tool {} --strict

Everything after the first ``--`` is the command. It runs without a shell, in the
current folder, with stdin closed. An argument that is exactly ``{}`` is replaced
by the path of the contract. Without one, the path is the last argument.

The tool has to accept a contract when the case says it is valid and names no
``problems``. It has to refuse every other one. The optional cases are counted by
themselves and never change the exit code.

A case whose contract names another published version is left out. A tool that
knows that version can take its schema, and the answer can be another one.

Exit 0 when every answer is right, 1 when an answer is wrong or missing, and 2
when nothing can be judged.

Prior art, under borrow-before-build: toml-test v1.5.0
(https://github.com/toml-lang/toml-test, MIT) runs any program as the tool under
test. Its rule is ours too: only the exit code 1 is a refusal, so a crash never
counts as one. No code is copied.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set

sys.path.insert(0, str(Path(__file__).resolve().parent))

from consistency import RULES  # noqa: E402
from run import CorpusError, discover_versions, load_corpus, write_junit  # noqa: E402
from schema_versions import versions_here  # noqa: E402  (run adds scripts/ to the path)

SHOWN = 20  # wrong or missing answers that are printed
LINE = 200  # characters of the last line of a tool
ANSWERS = {0: "accept", 1: "refuse"}
COLOURS = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")


class StartError(RuntimeError):
    """The tool cannot be started."""


class Runs:
    """The processes of the tool that run now, so that all of them can be stopped."""

    def __init__(self) -> None:
        self.stopped = threading.Event()
        self.running: Set[subprocess.Popen] = set()

    def stop(self) -> None:
        self.stopped.set()
        for process in list(self.running):
            kill(process)


def kill(process: subprocess.Popen) -> None:
    """Stop the tool, and where the system can do it, every process that it started."""
    try:
        if hasattr(os, "killpg"):
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()
    except OSError:
        pass  # it has ended already


def write_contract(folder: Path, contract: Any, as_json: bool, name: str = "contract") -> Path:
    """The contract as a file. In YAML every text is in double quotes, so no reader takes it for another type."""
    path = folder / f"{name}.fluid.{'json' if as_json else 'yaml'}"
    if as_json:
        text = json.dumps(contract, ensure_ascii=False, indent=2) + "\n"
    else:
        import yaml

        class Quoted(yaml.SafeDumper):
            pass

        Quoted.add_representer(str, lambda dumper, value: dumper.represent_scalar("tag:yaml.org,2002:str", value, style='"'))
        text = yaml.dump(contract, Dumper=Quoted, sort_keys=False, allow_unicode=True, width=10**9)
    path.write_text(text, encoding="utf-8")
    return path


def last_line(output: Path) -> str:
    """The last line that the tool printed, without control characters."""
    try:
        with output.open("rb") as stream:
            stream.seek(max(0, output.stat().st_size - 8192))
            text = COLOURS.sub("", stream.read().decode("utf-8", errors="replace"))
    except OSError:
        return ""  # the tool has removed the file
    for line in reversed(re.split(r"[\r\n]+", text)):
        clean = "".join(c for c in line.replace("\t", " ") if not unicodedata.category(c).startswith("C")).strip()
        if clean:
            return clean[:LINE]
    return ""


def ask(command: Sequence[str], contract: Any, as_json: bool, timeout: float, runs: Runs) -> Dict[str, Any]:
    """One run of the tool: its answer, or None, what it did, and what it said last."""
    folder = Path(tempfile.mkdtemp(prefix="fluid-tool-"))
    try:
        # The contract has a folder of its own, so the tool can write what it wants beside it.
        (folder / "contract").mkdir()
        path = write_contract(folder / "contract", contract, as_json)
        args = [str(path) if arg == "{}" else arg for arg in command]
        if "{}" not in command:
            args.append(str(path))
        output = folder / "output"
        # The output goes to a file. A pipe would stay open as long as a process that the tool started.
        with output.open("wb") as stream:
            try:
                process = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
            except OSError as exc:
                raise StartError(str(exc)) from exc
            runs.running.add(process)
            try:
                if runs.stopped.is_set():
                    kill(process)
                code: Optional[int] = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                kill(process)
                process.wait()
                code = None
            finally:
                runs.running.discard(process)
        if code is None:
            did = f"it did not end in {timeout:g} seconds"
        elif code < 0:
            number = -code
            name = signal.Signals(number).name if number in {s.value for s in signal.Signals} else str(number)
            did = f"a signal stopped it: {name}"
        else:
            did = f"it ended with exit code {code}"
        return {"answer": None if code is None else ANSWERS.get(code), "did": did, "said": last_line(output)}
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def is_right(case: Dict[str, Any]) -> bool:
    return case["valid"] and not case.get("problems")


def of_another_version(case: Dict[str, Any], version: str) -> bool:
    """Whether the contract names another published version. Its schema can give another answer."""
    published = set(versions_here()) - {version}
    contract = case["contract"]
    return isinstance(contract, dict) and str(contract.get("fluidVersion")) in published


def what_is_wrong(case: Dict[str, Any]) -> str:
    def at(pointer: str) -> str:
        return pointer or "(the whole contract)"

    if case.get("problems"):
        return "; ".join(f"{at(p['pointer'])}: {RULES[p['rule']]}" for p in case["problems"])
    return "; ".join(f"{at(e.get('pointer', ''))}: {e.get('keyword', 'refused by the schema')}" for e in case["errors"])


def explain(case: Dict[str, Any], outcome: Dict[str, Any]) -> str:
    if outcome["answer"] == "refuse":
        return "your tool refused it, and this contract is right"
    if outcome["answer"] == "accept":
        return f"your tool accepted it, and this contract is wrong: {what_is_wrong(case)}"
    wanted = "0, because this contract is right" if is_right(case) else "1, because this contract is wrong"
    return f"no answer: {outcome['did']}. It has to end with {wanted}"


def keep_name(number: int, case: Dict[str, Any]) -> str:
    return f"{number:04d}-" + re.sub(r"[^A-Za-z0-9]+", "-", case["id"]).strip("-")[:80]


def report(shown: List[Dict[str, Any]]) -> None:
    for item in shown[:SHOWN]:
        case, outcome = item["case"], item["outcome"]
        print(f"{case['id']}\n  {explain(case, outcome)}\n  case file: {case['source']}")
        if outcome["said"]:
            print(f"  last line: {outcome['said']}")
        if item["kept"]:
            print(f"  contract:  {item['kept']}")
        print()
    if len(shown) > SHOWN:
        print(f"and {len(shown) - SHOWN} more\n")


def summary(version: str, group: Optional[str], results: List[Dict[str, Any]], left_out: int) -> int:
    required = [r for r in results if not r["case"]["optional"]]
    optional = [r for r in results if r["case"]["optional"]]
    right = [r for r in required if is_right(r["case"])]
    wrong = [r for r in required if not is_right(r["case"])]
    failed = [r for r in required if not r["ok"]]
    print(f"{version}, {len(required)} cases")
    print(f"  right contracts accepted:   {sum(r['ok'] for r in right)} of {len(right)}")
    print(f"  wrong contracts refused:    {sum(r['ok'] for r in wrong)} of {len(wrong)}")
    print(f"  no answer:                  {sum(r['outcome']['answer'] is None for r in required)}")
    if optional:
        print(f"  optional cases:             {sum(r['ok'] for r in optional)} of {len(optional)} (they do not count)")
    if left_out:
        print(f"  left out:                   {left_out} (contracts of another published version)")
    if not failed:
        print("Every answer in this group is right." if group else f"Your tool gives the right answer for every case of {version}.")
        return 0
    answers = {r["outcome"]["answer"] for r in required}
    if answers == {"refuse"}:
        print(f"Your tool refused every contract. Does it know version {version}?")
    elif answers == {"accept"}:
        print("Your tool accepted every contract. Does it answer with its exit code?")
    return 1


def stop(message: str) -> int:
    print(f"check_tool: {message}", file=sys.stderr)
    return 2


def main(argv: Optional[Sequence[str]] = None) -> int:
    # The exit code 1 says that an answer is wrong. So no other end of this program may use it.
    try:
        return judge(argv)
    except KeyboardInterrupt:
        return stop("stopped before the end")
    except Exception as exc:
        return stop(f"stopped by an unexpected error: {type(exc).__name__}: {' '.join(str(exc).split())}")


def judge(argv: Optional[Sequence[str]]) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    split = argv.index("--") if "--" in argv else None
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0], usage="%(prog)s --version X [options] -- COMMAND [ARGS...]")
    ap.add_argument("--version", required=True, metavar="X", help="the FLUID version, such as 0.7.6")
    ap.add_argument("--group", metavar="NAME", help="run only one file of cases, such as consistency")
    ap.add_argument("--json", action="store_true", help="write the contracts as JSON and not as YAML")
    # The processors that this run may use, which can be fewer than the machine has.
    cpus = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    ap.add_argument("--jobs", type=int, default=cpus, metavar="N", help="runs at the same time (default: %(default)s)")
    ap.add_argument("--timeout", type=float, default=60, metavar="SECONDS", help="time for one run (default: %(default)s)")
    ap.add_argument("--keep", type=Path, metavar="DIR", help="write the contract of each wrong or missing answer here")
    ap.add_argument("--junit", type=Path, metavar="PATH")
    args = ap.parse_args(argv[:split])

    command = [] if split is None else argv[split + 1 :]
    if not command:
        return stop("say which tool to test: -- COMMAND [ARGS...]")
    if args.jobs < 1 or not args.timeout > 0:
        return stop("--jobs and --timeout must be more than 0")
    if not args.json:
        try:
            import yaml  # noqa: F401
        except ImportError:
            return stop("PyYAML is not installed. Run pip install pyyaml, or use --json.")
    try:
        versions = discover_versions()
        if args.version not in versions:
            return stop(f"there are no cases for version {args.version}. There are cases for: {', '.join(versions)}")
        cases = load_corpus(args.version, include_optional=True, group=args.group)
    except CorpusError as exc:
        return stop(str(exc))
    selected = len(cases)
    cases = [case for case in cases if not of_another_version(case, args.version)]
    left_out = selected - len(cases)
    if all(case["optional"] for case in cases):
        return stop(f"no case that counts in the group {args.group} of {args.version}")
    if shutil.which(command[0]) is None:
        return stop(f"cannot start {command[0]}: there is no such program, or it may not run")
    if args.junit and args.junit.is_dir():
        return stop(f"--junit needs the path of a file, and {args.junit} is a folder")
    if args.keep:
        try:
            args.keep.mkdir(parents=True, exist_ok=True)
            used = any(args.keep.iterdir())
        except OSError as exc:
            return stop(f"cannot use the folder of --keep: {exc}")
        if used:
            return stop("The folder of --keep has files already. Use a new one, so that old contracts do not mix with new ones.")
    runs = Runs()

    def one(numbered: Any) -> Dict[str, Any]:
        number, case = numbered
        if runs.stopped.is_set():
            raise KeyboardInterrupt
        outcome = ask(command, case["contract"], args.json, args.timeout, runs)
        ok = outcome["answer"] == ("accept" if is_right(case) else "refuse")
        kept = None
        if args.keep and not ok:
            kept = write_contract(args.keep, case["contract"], args.json, keep_name(number, case))
        return {"case": case, "outcome": outcome, "ok": ok, "kept": kept}

    try:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            try:
                results = list(pool.map(one, enumerate(cases, 1)))
            except BaseException:
                runs.stop()  # Ctrl-C or an error: end what runs, and start nothing more
                raise
    except StartError as exc:
        return stop(f"cannot start {command[0]}: {exc}")

    if all(r["outcome"]["answer"] is None for r in results):
        last = results[-1]["outcome"]
        said = f" The last line that it printed: {last['said']}" if last["said"] else " It printed nothing."
        return stop(f"the tool did not answer a single case. In the last run {last['did']}.{said}")

    report([r for r in results if not r["ok"] and not r["case"]["optional"]])
    code = summary(args.version, args.group, results, left_out)

    if args.junit:
        write_junit(
            args.junit,
            [
                {
                    "id": f"{args.version}/{r['case']['id']}",
                    "group": f"{args.version}.{r['case']['group']}",
                    "source": r["case"]["source"],
                    "status": "pass" if r["ok"] else "skip" if r["case"]["optional"] else "fail",
                    "detail": "" if r["ok"] else f"{explain(r['case'], r['outcome'])}\n{r['outcome']['said']}".strip(),
                }
                for r in results
            ],
        )
        print(f"junit: {args.junit}")
    return code


if __name__ == "__main__":
    # A console that cannot show a character must not end the run.
    for stream in (sys.stdout, sys.stderr):
        getattr(stream, "reconfigure", lambda **_: None)(errors="replace")
    sys.exit(main())

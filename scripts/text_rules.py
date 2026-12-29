# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Does a newer rule for a text accept every text that the older rule accepted?

`pattern`, `enum`, `const`, the lengths, and any combination of them with `not`,
`allOf`, `anyOf`, `oneOf`, `if` and `$ref` are read together. The two rules go
through a text side by side, one character at a time. Characters that no rule
tells apart count as one. What can still happen depends only on the places that
the patterns have reached, so there are finitely many situations, and looking at
each of them gives an answer for all texts.

Patterns are read as ECMA-262 reads them, the dialect of JSON Schema. What this
module cannot read raises Unknown.

The question is known as language inclusion. greenery (MIT) and automata-lib (MIT)
answer it too. They build the complete automaton of each pattern first, which took
greenery 55 seconds for one pattern of FLUID 0.7.6. No code was copied.
"""

from __future__ import annotations

import re
from collections import deque
from typing import Any, Callable, Dict, FrozenSet, List, Optional, Sequence, Set, Tuple, Union

Ranges = Tuple[Tuple[int, int], ...]
Resolve = Callable[[str], Any]

LAST = 0x10FFFF
DIGIT: Ranges = ((48, 57),)
WORD: Ranges = ((48, 57), (65, 90), (95, 95), (97, 122))
SPACE: Ranges = (
    (9, 13), (32, 32), (0xA0, 0xA0), (0x1680, 0x1680), (0x2000, 0x200A), (0x2028, 0x2029),
    (0x202F, 0x202F), (0x205F, 0x205F), (0x3000, 0x3000), (0xFEFF, 0xFEFF),
)
MORE_SPACE: Ranges = ((0x1C, 0x1F), (0x85, 0x85))  # also white space for Python
LINE_END: Ranges = ((10, 10), (13, 13), (0x2028, 0x2029))
CONTROL = {"t": 9, "n": 10, "v": 11, "f": 12, "r": 13}
SYNTAX = "^$\\.*+?()[]{}|/"

# Steps between two places of a pattern that take no character.
FREE, AT_START, AT_END, NOT_AT_END = "free", "at the start", "at the end", "not at the end"

# Keywords that say nothing about a text.
OTHER = frozenset(
    (
        "title", "description", "$comment", "examples", "default", "deprecated", "readOnly", "writeOnly",
        "format", "$defs", "required", "dependentRequired", "dependentSchemas", "properties",
        "additionalProperties", "patternProperties", "propertyNames", "unevaluatedProperties", "minProperties",
        "maxProperties", "items", "prefixItems", "contains", "minContains", "maxContains", "uniqueItems",
        "unevaluatedItems", "minItems", "maxItems", "minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum",
        "multipleOf",
    )
)

# What the value of a keyword is, where this module looks into it.
FORMS: Dict[str, Any] = {
    "type": (str, list), "pattern": str, "enum": list, "minLength": (int, float), "maxLength": (int, float),
    "$ref": str, "allOf": list, "anyOf": list, "oneOf": list,
}

# Beyond one of these the answer is Unknown. No pattern of FLUID needs a tenth of
# them, and two million looks take a few seconds.
MAX_PLACES = 40_000
MAX_LOOKS = 2_000_000
MAX_PARTS = 5_000


class Unknown(Exception):
    """This module cannot tell."""


def _others(ranges: Ranges) -> Ranges:
    """Every character that is not in `ranges`."""
    out, at = [], 0
    for low, high in sorted(ranges):
        if low > at:
            out.append((at, low - 1))
        at = max(at, high + 1)
    if at <= LAST:
        out.append((at, LAST))
    return tuple(out)


def _has(ranges: Ranges, c: int) -> bool:
    return any(low <= c <= high for low, high in ranges)


# A place in the pattern, and the places inside look-aheads that must still be met.
Spot = Tuple[int, FrozenSet[int]]
NOTHING: FrozenSet[int] = frozenset()


class Looks:
    """How much has been looked at, by all patterns of one question together."""

    def __init__(self) -> None:
        self.count = 0

    def add(self, more: int = 1) -> None:
        self.count += more
        if self.count > MAX_LOOKS:
            raise Unknown("too much to look at")


class Pattern:
    """A pattern as places and the steps between them.

    A step is one of the four above, the characters it takes, or the first place
    of a look-ahead.
    """

    def __init__(self, text: str, looks: Optional[Looks] = None) -> None:
        if not isinstance(text, str):
            raise Unknown("a pattern that is no text")
        self.text = text
        self.looks = looks or Looks()
        self.at = 0
        self.steps: List[List[Tuple[Union[str, Ranges, int], int]]] = []
        self.ahead_ends: Set[int] = set()
        # ECMA-262 does not have (?i). FLUID 0.7.2 to 0.7.7 do, and it is read here
        # as Python reads it, for ASCII letters. What else depends on the language
        # beside (?i) is not read. `loose` says that a pattern needed such help.
        self.any_case = self.loose = text.startswith("(?i)")
        if self.any_case:
            self.at = 4
        self.start = self._place()
        try:
            self.end = self._either(self.start)
        except RecursionError as exc:
            raise Unknown(f"a pattern nested too deeply, {text[:40]!r}...") from exc
        if self.at != len(text):
            raise Unknown(f"cannot read {text!r} from {self.at}")

    # -- reading -----------------------------------------------------------

    def _place(self) -> int:
        if len(self.steps) >= MAX_PLACES:
            raise Unknown("a pattern with too many places")
        self.steps.append([])
        return len(self.steps) - 1

    def _go(self, place: int, step: Union[str, Ranges, int], to: Optional[int] = None) -> int:
        to = self._place() if to is None else to
        self.steps[place].append((step, to))
        return to

    def _next(self, text: str) -> bool:
        if self.text.startswith(text, self.at):
            self.at += len(text)
            return True
        return False

    def _take(self) -> str:
        if self.at >= len(self.text):
            raise Unknown(f"{self.text!r} ends too early")
        self.at += 1
        return self.text[self.at - 1]

    def _either(self, place: int) -> int:
        ends = [self._row(place)]
        while self._next("|"):
            ends.append(self._row(place))
        end = self._place()
        for each in ends:
            self._go(each, FREE, end)
        return end

    def _row(self, place: int) -> int:
        while self.at < len(self.text) and self.text[self.at] not in "|)":
            begin = self.at
            self._one(self._place())  # read once to see where it ends
            ended = self.at
            low, high = self._times()
            if self.at != ended and self.text.startswith(("^", "$", "(?=", "(?!"), begin):
                raise Unknown(f"a repeated condition in {self.text!r}")
            behind = self.at

            def again(start: int) -> int:
                self.at = begin
                return self._one(start)

            for _ in range(low):
                place = again(place)
            if high is None:
                loop = self._go(place, FREE)
                self._go(again(loop), FREE, loop)
                place = loop
            elif high > low:
                ends = [place]
                for _ in range(high - low):
                    ends.append(again(ends[-1]))
                place = self._place()
                for each in ends:
                    self._go(each, FREE, place)
            self.at = behind
        return place

    def _times(self) -> Tuple[int, Optional[int]]:
        times: Tuple[int, Optional[int]]
        if self._next("*"):
            times = (0, None)
        elif self._next("+"):
            times = (1, None)
        elif self._next("?"):
            times = (0, 1)
        else:
            m = re.compile(r"\{(\d{1,9})(?:(,)(\d{0,9}))?\}", re.ASCII).match(self.text, self.at)
            if not m:
                return (1, 1)
            self.at = m.end()
            low = int(m.group(1))
            times = (low, low if not m.group(2) else int(m.group(3)) if m.group(3) else None)
            if times[1] is not None and times[1] < low:
                raise Unknown(f"a range that ends before it begins in {self.text!r}")
        self._next("?")  # as few as possible: the same texts are accepted
        return times

    def _one(self, place: int) -> int:
        c = self._take()
        if c == "(":
            if self._next("?="):
                first = self._place()
                self.ahead_ends.add(self._either(first))
                step: Union[str, Ranges, int] = first
            elif self._next("?!"):
                if self._next("$"):
                    step = NOT_AT_END
                elif self._next(r"[\s\S]"):
                    step = AT_END
                else:
                    raise Unknown(f"a negative look-ahead in {self.text!r}")
            else:
                if self._next("?") and not self._next(":"):
                    raise Unknown(f"a special group in {self.text!r}")
                place = self._either(place)
                step = FREE
            if self._take() != ")":
                raise Unknown(f"a group without an end in {self.text!r}")
            return self._go(place, step)
        if c == "^":
            return self._go(place, AT_START)
        if c == "$":
            return self._go(place, AT_END)
        if c == "[":
            return self._go(place, self._class())
        if c == ".":
            self._only_ascii(False)
            return self._go(place, _others(LINE_END))
        if c == "\\":
            return self._go(place, self._both_cases(self._escape(False)))
        if c in "*+?{}])":
            raise Unknown(f"{c!r} in an odd place in {self.text!r}")
        return self._go(place, self._both_cases(((ord(c), ord(c)),)))

    def _class(self) -> Ranges:
        negated = self._next("^")
        found: List[Tuple[int, int]] = []
        while not self._next("]"):
            item = self._class_item()
            if self.text.startswith("-", self.at) and not self.text.startswith("-]", self.at):
                self.at += 1
                to = self._class_item()
                if len(item) != 1 or len(to) != 1 or item[0][0] != item[0][1] or to[0][0] != to[0][1] or to[0][0] < item[0][0]:
                    raise Unknown(f"an odd range in {self.text!r}")
                item = ((item[0][0], to[0][0]),)
            found.extend(item)
        if not found:
            raise Unknown(f"an empty class in {self.text!r}")
        ranges = self._both_cases(tuple(found))
        self._only_ascii(not negated)
        return _others(ranges) if negated else ranges

    def _class_item(self) -> Ranges:
        c = self._take()
        if c == "[":
            raise Unknown(f"a class in a class in {self.text!r}")
        return self._escape(True) if c == "\\" else ((ord(c), ord(c)),)

    def _escape(self, in_class: bool) -> Ranges:
        c = self._take()
        if c == "s" and self.any_case:
            return SPACE + MORE_SPACE
        known = {"d": DIGIT, "w": WORD, "s": SPACE}.get(c.lower())
        if known:
            self._only_ascii(False)
            return known if c.islower() else _others(known)
        if c in CONTROL:
            return ((CONTROL[c], CONTROL[c]),)
        if c in SYNTAX or c == "-" and in_class:
            return ((ord(c), ord(c)),)
        if c.isascii() and not c.isalnum() and c != "_":
            self.loose = True  # many engines read a mark after a backslash as that mark
            return ((ord(c), ord(c)),)
        m = re.compile(r"x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})").match(self.text, self.at - 1)
        if not m or 0xD800 <= int(m.group(1) or m.group(2), 16) <= 0xDFFF:
            raise Unknown(f"\\{c} in {self.text!r}")
        self.at = m.end()
        code = int(m.group(1) or m.group(2), 16)
        return ((code, code),)

    def _only_ascii(self, fine: bool) -> None:
        if self.any_case and not fine:
            raise Unknown(f"beside (?i), a part that languages read differently in {self.text!r}")

    def _both_cases(self, ranges: Ranges) -> Ranges:
        if not self.any_case:
            return ranges
        self._only_ascii(all(high < 128 for r in ranges for high in r[1:] if r not in SPACE + MORE_SPACE))
        out = list(ranges)
        for low, high in ranges:
            for first, last, shift in ((65, 90, 32), (97, 122, -32)):
                if max(low, first) <= min(high, last):
                    out.append((max(low, first) + shift, min(high, last) + shift))
        # Four more letters that Python takes for i, k and s.
        for letter, more in (("i", (0x130, 0x131)), ("k", (0x212A,)), ("s", (0x17F,))):
            if _has(tuple(out), ord(letter)):
                out.extend((c, c) for c in more)
        return tuple(out)

    # -- running -----------------------------------------------------------

    def begin(self) -> FrozenSet[Spot]:
        return frozenset({(self.start, NOTHING)})

    def _reach(self, spots: FrozenSet[Spot], first: bool, last: bool) -> Set[Spot]:
        """Every spot that can be reached without taking a character."""
        seen, todo = set(spots), list(spots)

        def add(spot: Spot) -> None:
            self.looks.add()
            if spot not in seen:
                seen.add(spot)
                todo.append(spot)

        def open_(step: Union[str, Ranges, int]) -> bool:
            return step == FREE or step == AT_START and first or step == AT_END and last or step == NOT_AT_END and not last

        while todo:
            place, waiting = todo.pop()
            for step, to in self.steps[place]:
                if isinstance(step, int):
                    add((to, waiting | {step}))
                elif open_(step):
                    add((to, waiting))
            for one in waiting:
                rest = waiting - {one}
                if one in self.ahead_ends:
                    add((place, rest))
                for step, to in self.steps[one]:
                    if isinstance(step, int):
                        add((place, rest | {to, step}))
                    elif open_(step):
                        add((place, rest | {to}))
        return seen

    def accepts(self, spots: Any, first: bool) -> bool:
        """Whether the pattern matches when the text ends here."""
        return spots is True or (self.end, NOTHING) in self._reach(spots, first, True)

    def after(self, spots: Any, first: bool, c: int) -> Any:
        """The spots after one more character. True once the pattern has matched."""
        if spots is True:
            return True
        here = self._reach(spots, first, False)
        if (self.end, NOTHING) in here:
            return True

        def taken(place: int) -> List[int]:
            return [to for step, to in self.steps[place] if isinstance(step, tuple) and _has(step, c)]

        # A match can begin at any character, so the start is always one of them.
        out: Set[Spot] = {(self.start, NOTHING)}
        for place, waiting in here:
            places = [place] if place == self.end else taken(place)
            rests = [NOTHING] if places else []
            for one in waiting:
                rests = [rest | {to} for rest in rests for to in taken(one)]
                self.looks.add(len(rests))
            out.update((to, rest) for to in places for rest in rests)
        return frozenset(out)


def _listed(texts: Sequence[str]) -> str:
    """A pattern that accepts exactly these texts."""
    return "^(" + "|".join("".join("\\" + c if c in SYNTAX else c for c in text) for text in texts) + ")$"


def _formula(schema: Any, resolve: Resolve, atoms: Dict[str, int], seen: List[int], depth: int = 0) -> Any:
    """What a schema says about a text: a number stands for the pattern with it."""
    if isinstance(schema, bool):
        return schema
    seen[0] += 1
    if not isinstance(schema, dict) or depth > 50 or seen[0] > MAX_PARTS:
        raise Unknown("not a schema, or one with too many parts")

    def below(part: Any) -> Any:
        return _formula(part, resolve, atoms, seen, depth + 1)

    parts: List[Any] = []
    for key, value in schema.items():
        if not isinstance(value, FORMS.get(key, object)):
            raise Unknown(f"{key} is {value!r}")
        if key == "type":
            parts.append("string" in ([value] if isinstance(value, str) else value))
        elif key == "pattern":
            parts.append(atoms.setdefault(value, len(atoms)))
        elif key in ("enum", "const"):
            texts = [v for v in (value if key == "enum" else [value]) if isinstance(v, str)]
            parts.append(atoms.setdefault(_listed(texts), len(atoms)) if texts else False)
        elif key in ("minLength", "maxLength"):
            parts.append((key, int(value)))
        elif key == "$ref":
            target = resolve(value)
            if target is None:
                raise Unknown(f"{value} leads nowhere")
            parts.append(below(target))
        elif key == "not":
            parts.append(("not", below(value)))
        elif key in ("allOf", "anyOf", "oneOf"):
            parts.append((key, [below(part) for part in value]))
        elif key == "if":
            parts.append(("if", below(value), below(schema.get("then", True)), below(schema.get("else", True))))
        elif key not in OTHER and key not in ("then", "else"):
            raise Unknown(f"the keyword {key}")
    return ("allOf", parts)


def _holds(formula: Any, matched: Sequence[bool], length: int) -> bool:
    if isinstance(formula, bool):
        return formula
    if isinstance(formula, int):
        return matched[formula]
    kind, *rest = formula
    if kind == "minLength":
        return length >= rest[0]
    if kind == "maxLength":
        return length <= rest[0]
    if kind == "not":
        return not _holds(rest[0], matched, length)
    if kind == "if":
        return _holds(rest[1 if _holds(rest[0], matched, length) else 2], matched, length)
    held = sum(_holds(part, matched, length) for part in rest[0])
    return held == len(rest[0]) if kind == "allOf" else held > 0 if kind == "anyOf" else held == 1


def _lengths(formula: Any) -> List[int]:
    if isinstance(formula, tuple):
        if formula[0] in ("minLength", "maxLength"):
            return [formula[1]]
        return [n for part in formula[1:] for n in _lengths(part)]
    return [n for part in formula for n in _lengths(part)] if isinstance(formula, list) else []


def _characters(patterns: Sequence[Pattern]) -> List[int]:
    """One character of each kind that the patterns tell apart, a printable one if there is one."""
    taken = sorted({step for p in patterns for steps in p.steps for step, _ in steps if isinstance(step, tuple)})
    cuts = sorted({0} | {n for ranges in taken for low, high in ranges for n in (low, high + 1) if n <= LAST})
    kinds: Dict[Tuple[bool, ...], int] = {}
    for low, after in zip(cuts, cuts[1:] + [LAST + 1]):
        c = max(low, 33) if max(low, 33) < min(after, 127) else low
        kind = tuple(_has(ranges, c) for ranges in taken)
        if kind not in kinds or 33 <= c < 127 and not 33 <= kinds[kind] < 127:
            kinds[kind] = c
    return sorted(kinds.values())


def refused_text(old: Any, new: Any, old_resolve: Resolve, new_resolve: Resolve) -> Optional[str]:
    """A text that `old` accepts and `new` refuses, a shortest one. None when there is none."""
    atoms: Dict[str, int] = {}
    was = _formula(old, old_resolve, atoms, [0])
    before = len(atoms)
    now = _formula(new, new_resolve, atoms, [0])
    looks = Looks()
    patterns = [Pattern(text, looks) for text in atoms]
    if any(p.loose for p in patterns[before:]):
        raise Unknown("a new pattern that is not written as ECMA-262 asks")
    characters = _characters(patterns)
    # Beyond the longest length that a rule names, one more character changes nothing.
    longest = max(_lengths(was) + _lengths(now) + [0]) + 1

    begin = (0, tuple(p.begin() for p in patterns))
    came: Dict[Any, Any] = {begin: None}
    todo = deque([begin])
    while todo:
        here = todo.popleft()
        length, spots = here
        first = length == 0
        matched = [p.accepts(s, first) for p, s in zip(patterns, spots)]
        if _holds(was, matched, length) and not _holds(now, matched, length):
            text: List[str] = []
            while came[here]:
                here, c = came[here]
                text.append(chr(c))
            return "".join(reversed(text))
        for c in characters:
            looks.add()
            there = (min(length + 1, longest), tuple(p.after(s, first, c) for p, s in zip(patterns, spots)))
            if there not in came:
                came[there] = (here, c)
                todo.append(there)
    return None


def matches(pattern: str, text: str) -> bool:
    """Whether the pattern matches somewhere in the text."""
    machine = Pattern(pattern)
    if machine.loose:
        raise Unknown(f"{pattern!r} is not written as ECMA-262 asks")
    spots: Any = machine.begin()
    for i, c in enumerate(text):
        spots = machine.after(spots, i == 0, ord(c))
    return machine.accepts(spots, not text)


def only_texts(schema: Any, resolve: Resolve, depth: int = 0) -> bool:
    """Whether nothing but a text can be valid."""
    if not isinstance(schema, dict) or depth > 50:
        return schema is False
    if schema.get("type") in ("string", ["string"]) or isinstance(schema.get("const"), str):
        return True
    if "enum" in schema and all(isinstance(v, str) for v in schema["enum"]):
        return True

    def below(part: Any) -> bool:
        return only_texts(part, resolve, depth + 1)

    if isinstance(schema.get("$ref"), str) and below(resolve(schema["$ref"])):
        return True
    if any(below(part) for part in schema.get("allOf", [])):
        return True
    return any(schema.get(key) and all(below(part) for part in schema[key]) for key in ("anyOf", "oneOf"))

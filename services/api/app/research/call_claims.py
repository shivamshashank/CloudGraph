"""Checks claims about the calls from one service to another.

A call record gives up to three measurements, each before and after the incident
began: the share of calls that failed, the time 90% of them finished within, and
the number of requests. A claim is supported only if it names one recorded call,
in the right direction, and everything it says about that call matches. That the
two services call each other is not enough: "12% failed" is false if 99% did.
"""

import itertools
import re
from dataclasses import dataclass
from typing import Iterable, Optional

_LINE = re.compile(r"^call\s+\[(?P<caller>[^\]]+?) -> (?P<callee>[^\]]+?)\]\s*(.+)$")
_FAILING = re.compile(r"([\d.]+)% failing before, ([\d.]+)% after")
_TIME = re.compile(r"within ([-\d.e+]+) s before, ([-\d.e+]+) s after")
_GONE = re.compile(r"(\d+) requests? before, none after")
_NEW = re.compile(r"no requests before, (\d+) after")

_APPROX = r"(?:~|≈|approximately |about |around |roughly |nearly |almost )?"
_NUMBER = r"\d+(?:,\d{3})*(?:\.\d+)?(?:e[+-]?\d+)?"
_VALUES = re.compile(
    rf"(?<![\w.])(?P<rough>{_APPROX})(?:(?P<share>{_NUMBER})\s?(?:%|percent)"
    rf"|(?P<time>{_NUMBER})\s?(?P<unit>ms|s|seconds?|sec|milliseconds)(?![a-z])"
    rf"|(?P<count>{_NUMBER})(?![\w%.]))"
)
_EPOCH = re.compile(r"(?<![\w.])1[5-9]\d{8}(?:\.\d+)?(?![\w.])")
# "90% within 1.52 s" is a response time, not a share of calls that failed.
_PERCENTILE = re.compile(
    r"90(?:th)?[- ]?percentile|90% of|p90|(?:at|the) p90"
    r"|90%(?= (?:\w+ )?(?:within|under|below|finish|complet|latenc|time|response))"
)
_NONE = re.compile(r"(?<![\w-])(?:none|no requests|no calls|zero)(?![\w-])")
_REVERSED = re.compile(
    rf"(?:to|at|reached)\s+{_APPROX}{_NUMBER}\s?[a-z%]*\s+from\s+{_APPROX}{_NUMBER}"
)

_UP = re.compile(
    r"(?<![\w-])(?:rose|ris(?:e|en|ing)|increas(?:e|ed|es|ing)|jump(?:ed|s)?|grew"
    r"|climbed|spiked|surged|slowed|slower|delayed|worsened)(?![\w-])"
)
_DOWN = re.compile(
    r"(?<![\w-])(?:fell|fall(?:s|en|ing)?|drop(?:s|ped|ping)?|decreas(?:e|ed|es|ing)"
    r"|collaps(?:ed|es|ing)|declined|plummeted|reduced)(?![\w-])"
)
_SAME = re.compile(r"(?<![\w-])(?:stayed|remained|remains|stays|still)(?![\w-])")
_CEASED = re.compile(
    r"(?<![\w-])(?:ceased|stopped|vanished|disappeared)(?: entirely| completely)?"
    r"(?![\w-])"
)
# What may stand before each number of "rose sharply from 1 before to 2".
_FROM_TO = (r"(?:\s+[a-z]+){0,3}\s+from\s+", r"(?:\s+[a-z]+){0,3}\s+to\s+")
# A time that moved less than this stayed the same. From the second on, it slowed.
_STEADY, _SLOWER = 1.1, 1.5
_SLOWED = re.compile(r"(?<![\w-])(?:slowed|slower|delayed)(?: down)?(?![\w-])")
_FAILED = re.compile(r"(?<![\w-])(?:failed|failing|began to fail)(?![\w-])")

# Words that add no fact of their own. Any other word leaves the claim unchecked.
_FILLER = frozenset(
    """
a an the of in on at by to from for with and as its it is was were are be been has
have had did do that which there while during after before since when then within
call calls called request requests path edge link hop interaction downstream upstream
outbound inbound user-facing service services rate share fail fails failed failing
failure failures error errors errored latency latencies duration response time times
finished finish took take taking went go changed change became becoming moved showed
shows show rose rise risen rising increase increased increases increasing jumped jump
grew climbed spiked surged slowed slower delayed worsened fell fall fallen falling
drop drops dropped dropping decrease decreased decreasing collapsed collapses
collapsing declined plummeted reduced stayed remained remains stays still sharply
dramatically onset incident starting started start began begin window mean average
measured recorded observed value values now down their
""".split()
)


# What is left of "The frontend service calls user" once the names are gone.
_BARE = {"call", "calls", "the", "service"}


@dataclass(frozen=True)
class CallFact:
    """What is recorded about one call. A pair is (before, after)."""

    caller: str
    callee: str
    source: int
    share: Optional[tuple[float, float]] = None
    time: Optional[tuple[float, float]] = None
    count: Optional[tuple[float, float]] = None


def read_call(line: str, source: int) -> Optional[CallFact]:
    """The call a line of evidence describes, if it is such a line."""
    match = _LINE.match(line)
    if not match:
        return None

    def pair(pattern: re.Pattern[str]) -> Optional[tuple[float, float]]:
        found = pattern.search(line)
        return (float(found[1]), float(found[2])) if found else None

    gone, new = _GONE.search(line), _NEW.search(line)
    count = (float(gone[1]), 0.0) if gone else None
    if new:
        count = (0.0, float(new[1]))
    return CallFact(
        match["caller"].lower(),
        match["callee"].lower(),
        source,
        pair(_FAILING),
        pair(_TIME),
        count,
    )


def callers_measured(
    before_after: tuple, services: Iterable[str], facts: Iterable[CallFact]
) -> bool:
    """Whether a pair of response times is what the callers of a service saw.

    "Stock's latency rose to 1.69 s" is then not false, even if stock's own
    reading differs. The claim only leaves out who measured it.
    """
    before, after = before_after
    return any(
        fact.time and before.matches(fact.time[0]) and after.matches(fact.time[1])
        for fact in facts
        if fact.callee in services
    )


@dataclass(frozen=True)
class _Value:
    """A number as the claim writes it."""

    text: str
    scale: float
    rough: bool

    def matches(self, actual: float) -> bool:
        """Whether actual rounds, or is cut off, to this number."""
        text = self.text.replace(",", "")
        digits, _, power = text.partition("e")
        step = 10.0 ** (int(power or 0) - len(digits.partition(".")[2]))
        value, actual = float(text), actual / self.scale
        if self.rough and abs(value - actual) <= 0.05 * abs(actual):
            return True
        return value - 0.5001 * step <= actual < value + step


def _pairs(text: str, names: Iterable[str]) -> tuple[list[tuple[str, str]], str]:
    """The calls a claim names, and the claim without those names."""
    ordered = sorted(names, key=len, reverse=True)
    if not ordered:
        return [], text
    name = rf"(?<![\w-])\[?({'|'.join(map(re.escape, ordered))})\]?(?![a-z0-9])"
    says = r"(?:'s)?\s+(?:(?:service|downstream|outbound)\s+)*(?:calls?|requests)\s+"
    wordings = (
        rf"{name}\s*->\s*{name}",
        rf"{name}-to-{name}",
        rf"(?:calls?|requests?)\s+from\s+(?:the\s+)?{name}\s+to\s+(?:the\s+)?{name}",
        rf"{name}{says}to\s+(?:the\s+)?{name}",
        rf"{name}(?:\s+service)?\s+calls\s+(?:the\s+)?{name}",
    )
    found: list[tuple[str, str]] = []
    if re.search(rf"{name}\s*->\s*{name}\s*->", text):
        return [("", ""), ("", "")], text  # a path, not one call
    for wording in wordings:
        pattern = re.compile(wording)
        found += [(match[1], match[2]) for match in pattern.finditer(text)]
        text = pattern.sub(" call ", text)
    return list(dict.fromkeys(found)), text


def _take_values(text: str) -> tuple[dict[str, list[_Value]], str]:
    """The numbers of a claim by kind, in (before, after) order."""
    text = _PERCENTILE.sub(" latency ", _EPOCH.sub(" ", text))
    swap = bool(_REVERSED.search(text))
    text = _NONE.sub("0", text)
    values: dict[str, list[_Value]] = {}
    for match in _VALUES.finditer(text):
        kind = match.lastgroup or ""
        kind = "time" if kind == "unit" else kind
        scale = 0.001 if (match["unit"] or "").startswith("m") else 1.0
        values.setdefault(kind, []).append(
            _Value(match[kind], scale, bool(match["rough"].strip()))
        )
    if swap:
        values = {kind: found[::-1] for kind, found in values.items()}
    return values, _VALUES.sub(" ", text)


def _word_against_numbers(text: str) -> bool:
    """Whether a claim says "fell from 0.7 s to 17 s", or "rose" for a fall.

    With several numbers in a claim, "fell" is only about the pair that follows it.
    """
    text = _PERCENTILE.sub(" latency ", _EPOCH.sub(" ", text))
    for words, sign in ((_UP, 1), (_DOWN, -1)):
        for word in words.finditer(text):
            rest = text[word.end() :]
            pair = list(itertools.islice(_VALUES.finditer(rest), 2))
            if len(pair) < 2 or pair[0]["count"] and _SLOWED.search(word[0]):
                continue
            gaps = rest[: pair[0].start()], rest[pair[0].end() : pair[1].start()]
            if not all(map(re.fullmatch, _FROM_TO, gaps)):
                continue
            first, second = (
                float((m["share"] or m["time"] or m["count"]).replace(",", ""))
                * (0.001 if (m["unit"] or "").startswith("m") else 1)
                for m in pair
            )
            if (second - first) * sign < 0:
                return True
    return False


def _check_values(
    values: dict[str, list[_Value]], text: str, fact: CallFact
) -> tuple[Optional[bool], str]:
    """Whether every number in the claim is the recorded one. None if unknown."""
    reasons, right = [], True
    for kind, stated in values.items():
        recorded = getattr(fact, kind)
        if recorded is None:
            return None, f"its {kind} is not recorded"
        before, after = recorded
        reasons.append(f"{kind} went from {before:g} to {after:g}")
        if len(stated) == 2:
            right &= stated[0].matches(before) and stated[1].matches(after)
        elif len(stated) > 2:
            return None, "it states too many numbers"
        elif _SAME.search(text):
            steady = stated[0].matches(before)
            if kind == "time" and stated[0].matches(after):
                # Response times always move a little.
                moved = max(before, after) / max(min(before, after), 1e-12)
                if _STEADY < moved < _SLOWER:
                    return None, "; ".join(reasons)
                steady = moved <= _STEADY
            right &= steady and stated[0].matches(after)
        elif re.search(r"\bbefore\b", text) and not re.search(r"\bafter\b", text):
            right &= stated[0].matches(before)
        else:
            right &= stated[0].matches(after)
        # With one kind of number, "rose" and "fell" can only be about it.
        if len(values) == 1:
            right &= not (_UP.search(text) and after < before)
            right &= not (_DOWN.search(text) and after > before)
    return right, "; ".join(reasons)


# pylint: disable-next=too-many-return-statements
def _check_words(text: str, fact: CallFact) -> tuple[Optional[bool], str, str]:
    """A claim without numbers: the calls stopped, slowed down or failed."""
    if _CEASED.search(text):
        rest = _CEASED.sub(" ", text)
        if fact.count:
            return fact.count[1] == 0, "the number of requests is recorded", rest
        return False, "requests went on after the incident began", rest
    if _SLOWED.search(text) and fact.time:
        before, after = fact.time
        said = f"time went from {before:g} to {after:g}"
        if before * _STEADY < after < before * _SLOWER:
            return None, said, text
        return after >= before * _SLOWER, said, text
    if _FAILED.search(text) and fact.share:
        before, after = fact.share
        said = f"share went from {before:g} to {after:g}"
        if 0 < after <= before + 1.0:
            return None, said, text  # some calls failed, but no more than before
        return after > 0, said, text
    return None, "it states no change or value to check", text


def check_call(
    text: str, facts: list[CallFact], names: Iterable[str]
) -> Optional[tuple[Optional[bool], str, list[int]]]:
    """Check a claim about one call: true, false or None for unknown.

    Returns None if the claim is not about a recorded kind of call at all.
    """
    pairs, rest = _pairs(text, names)
    if not pairs or not facts:
        return None
    if len(pairs) > 1:
        return None, "it names several calls", []
    fact = next((f for f in facts if (f.caller, f.callee) == pairs[0]), None)
    label = f"{pairs[0][0]} -> {pairs[0][1]}"
    if fact is None:
        return None, f"no call {label} is recorded", []
    opposite = _word_against_numbers(rest)
    values, rest = _take_values(rest)
    if values:
        right, reason = _check_values(values, rest, fact)
        right = right and not opposite
        if "count" in values and _CEASED.search(rest):
            right = bool(right and fact.count and fact.count[1] == 0)
            rest = _CEASED.sub(" ", rest)
    elif not set(re.findall(r"[a-z][\w'-]*", rest)) - _BARE:
        right, reason = True, "the call is recorded"
    else:
        right, reason, rest = _check_words(rest, fact)
    left = [w for w in re.findall(r"[a-z][\w'-]*", rest) if w not in _FILLER]
    reason = f"{label}: {reason}"
    if right is not None and left:
        return None, f"{reason}; not checked: {' '.join(left[:6])}", [fact.source]
    return right, reason, [fact.source]

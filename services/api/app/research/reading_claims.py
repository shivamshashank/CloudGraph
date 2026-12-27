"""Checks claims that a service stopped, or went on, reporting its CPU and memory.

When a service was gone, its record is one line: "service geo: no CPU or memory
readings after 1777686933". A claim is supported if that line says the same about
every service it names, and contradicted if a service it calls silent has readings.
It does not have to say why: "geo disappeared" or "geo crashed" is more than the
line shows, and stays unchecked.
"""

import re
from typing import Any, Iterable, Optional

_RECORD = re.compile(
    r"^service (?P<service>\S+): no cpu or memory readings "
    r"(?P<when>before|after) (?P<time>\d+)$"
)
_RESOURCES = r"(?:cpu|memory|mem)(?:\s?(?:/|,|and|or)\s?(?:cpu|memory|mem))?"
_READINGS = rf"(?:(?:any|all|its|the|own)\s+)*{_RESOURCES}\s+readings?"
_STOPPED = r"(?:stopped|ceased|ended|disappeared|vanished|(?:is|are|was|were) missing)"
_SILENT = (
    re.compile(rf"\bno\s+{_READINGS}\b"),
    re.compile(rf"\bmissing\s+{_READINGS}\b"),
    re.compile(
        rf"\b(?:stopped|ceased)\s+(?:producing|emitting|reporting|sending)"
        rf"\s+{_READINGS}\b"
    ),
)
# Here the service may stand in between: "CPU readings for geo stopped".
_SILENT_APART = (re.compile(rf"\b{_READINGS}\b"), re.compile(rf"\b{_STOPPED}\b"))
_PRESENT = re.compile(r"\b(?:still|(?:remained|stayed)(?: present)?|continued)\b")
_EPOCH = re.compile(r"(?<![\w.])1[5-9]\d{8}(?![\w.])")

# Words that add no fact of their own. Any other word leaves the claim unchecked.
_FILLER = frozenset(
    """
a an the of for in at on by to from with and its it is are was were has have had
there that which service services timestamp time onset incident start started began
beginning then onwards after before since produced emitted reported recorded observed
showed shows show s
""".split()
)


def _take(patterns: Iterable[re.Pattern[str]], text: str) -> Optional[str]:
    """The text without these wordings, or None if one of them is missing."""
    for pattern in patterns:
        if not pattern.search(text):
            return None
        text = pattern.sub(" ", text)
    return text


def _read(text: str) -> tuple[Optional[bool], str]:
    """Whether the claim says a service was silent, and the words left over.

    None if it is not about missing readings.
    """
    for patterns in (*((silent,) for silent in _SILENT), _SILENT_APART):
        rest = _take(patterns, text)
        if rest is not None:
            return True, rest
    rest = _take((_SILENT_APART[0], _PRESENT), text)
    return (None, text) if rest is None else (False, rest)


def _check_service(
    service: str,
    silent: bool,
    when: str,
    logs: Iterable[tuple[str, str, int]],
    metrics: Iterable[Any],
) -> tuple[Optional[bool], str, list[int]]:
    """Compare the claim with what is recorded about one service."""
    for _, line, source in logs:
        record = _RECORD.match(line)
        if record and record["service"] == service:
            said = line.removeprefix("service ")
            if record["when"] != when:
                return None, said, [source]
            return silent, said, [source]
    readings = [
        fact
        for fact in metrics
        if fact.service == service
        and fact.metric in ("cpu", "mem")
        and fact.before is not None
    ]
    if readings:
        reason = f"{service} has readings before and after {readings[0].time}"
        return not silent, reason, [fact.source for fact in readings]
    return None, f"no CPU or memory readings of {service} are recorded", []


def _combine(
    results: list[tuple[Optional[bool], str, list[int]]], times: list[str]
) -> tuple[Optional[bool], str, list[int]]:
    """True only if it holds for every service, at the time the claim gives."""
    for wanted in (False, None):
        for result in results:
            if result[0] is wanted:
                return result
    if any(time not in reason for time in times for _, reason, _ in results):
        return None, "that is recorded, but not at the time stated", []
    reason = "; ".join(result[1] for result in results)
    return True, reason, [source for result in results for source in result[2]]


def check_readings(
    text: str,
    names: Iterable[str],
    logs: Iterable[tuple[str, str, int]],
    metrics: Iterable[Any],
) -> Optional[tuple[Optional[bool], str, list[int]]]:
    """Check a claim about missing readings: true, false or None for unknown.

    Returns None if the claim is not about that at all.
    """
    ordered = sorted(names, key=len, reverse=True)
    name = rf"(?<![\w-])(?:{'|'.join(map(re.escape, ordered))})(?![\w-])"
    services = list(dict.fromkeys(re.findall(name, text))) if ordered else []
    if not services:
        return None
    silent, rest = _read(re.sub(name, " ", text))
    if silent is None:
        return None
    words = re.findall(r"[a-z0-9][\w-]*", _EPOCH.sub(" ", rest))
    left = [word for word in words if word not in _FILLER]
    if left:
        return None, f"not checked: {' '.join(left[:6])}", []
    if {"before", "after"} <= set(words):
        return None, "it names two periods", []
    when = "before" if "before" in words else "after"
    return _combine(
        [_check_service(service, silent, when, logs, metrics) for service in services],
        _EPOCH.findall(rest),
    )

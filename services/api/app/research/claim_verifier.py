"""Checks what a claim says against recorded evidence, without a model.

A claim gets one of three verdicts:

  supported            every checkable part matches a record, and nothing in the
                       claim was left unchecked
  contradicted         every part was understood, and a record says otherwise
  not_enough_evidence  no record settles it, or part of the claim could not be
                       understood

The rules read five things from a claim: which service, which metric, which
direction, which numbers, and whether it is negated. Everything else in the
wording counts as unchecked, so a claim is never supported merely because it
names a known service.

A cause ("CPU saturation caused the failure") is never supported, because these
records show what changed and not why. An earlier version supported the resource
that rose most; it accepted 9 of 43 wrong causes and 1 of 13 correct ones. A
cause is still contradicted if the blamed resource did not rise.
"""

import re
from dataclasses import dataclass, field
from typing import Any, Iterable, Optional

from app.research.call_claims import CallFact, callers_measured, check_call, read_call
from app.research.reading_claims import check_readings

SUPPORTED = "supported"
CONTRADICTED = "contradicted"
NOT_ENOUGH = "not_enough_evidence"

# A change below 10% counts as "no real change"; a "spike" or a resource blamed
# for a failure must have risen by at least half. Fixed before any results were
# looked at; not tuned.
FLAT_RATIO = 1.10
CLEAR_RATIO = 1.50

RESOURCES = ("cpu", "mem", "diskio", "socket")

_METRIC_WORDS = {
    "latency-50": r"request_duration_seconds_p50|latency[-_ ]?p?50|p50(?:[ _-]latency)?"
    r"|median latency",
    "latency-90": r"request_duration_seconds_p90|latency[-_ ]?p?90"
    r"|p90(?:[ _-]latency)?",
    "latency": r"latency|latencies|response times?|request duration",
    "cpu": r"container_cpu_usage_seconds_total|cpu",
    "mem": r"container_memory_usage_bytes|memory|mem",
    "diskio": r"container_fs_io_time_seconds_total|container_fs_io_time"
    r"|disk[ _-]?i/?o|disk|i/o|io",
    "socket": r"container_network_tcp_usage_total|sockets?",
    "workload": r"request_rate_per_second|workload|throughput|request rate|traffic",
    "error": r"request_errors_total|error rate|errors?",
}
_METRIC = re.compile(
    r"(?<![a-z])(?:"
    + "|".join(
        f"(?P<m{i}>{pattern})" for i, pattern in enumerate(_METRIC_WORDS.values())
    )
    + r")(?![a-z0-9])"
)
_METRIC_KEYS = tuple(_METRIC_WORDS)

# What a node's Prometheus-style name measures. Other names are ignored on
# purpose: live discovery writes random "pod_cpu_utilization_ratio" values
# (k8s_discovery._simulate_pod_metrics), which are not evidence.
_NODE_METRICS = {
    "container_cpu_usage_seconds_total": "cpu",
    "container_memory_usage_bytes": "mem",
    "container_fs_io_time_seconds_total": "diskio",
    "container_network_tcp_usage_total": "socket",
    "request_errors_total": "error",
    "request_rate_per_second": "workload",
    "request_duration_seconds_p50": "latency-50",
    "request_duration_seconds_p90": "latency-90",
}

_METRIC_LINE = re.compile(
    r"^metric\s+(?P<service>[\w.-]+?)_(?P<metric>cpu|mem|diskio|socket|error"
    r"|workload|latency-50|latency-90):\s*mean\s+(?P<before>[-\d.e+]+)\s+in the "
    r"(?P<window>\d+)min\s+before\s+(?P<time>\d+),\s*(?P<after>[-\d.e+]+)\s+in the",
    re.IGNORECASE,
)
_LOG_LINE = re.compile(r"^log\s+\[(?P<service>[^\]]+)\]\s*(?P<message>.+)$", re.I)

_UP = (
    r"ris(?:e|es|en|ing)|rose|increas(?:e|es|ed|ing)|jump(?:s|ed|ing)?"
    r"|grow(?:s|n|ing|th)?|grew|climb(?:s|ed|ing)?|elevated|higher"
    r"|doubled|tripled"
)
_STRONG_UP = (
    r"spik(?:e|es|ed|ing)|surg(?:e|es|ed|ing)|soar(?:s|ed|ing)?|explod(?:es?|ed|ing)"
    r"|skyrocketed|ballooned|saturat(?:ed|ion|ing)|exhaust(?:ed|ion|ing)|starvation"
    r"|overload(?:ed)?|bottleneck(?:ed)?|contention|pressure"
)
_DOWN = (
    r"drop(?:s|ped|ping)?|fell|fall(?:s|en|ing)?|decreas(?:e|es|ed|ing)"
    r"|declin(?:e|es|ed|ing)|reduc(?:ed|tion|ing)|lower(?:ed)?|halved"
)
_STRONG_DOWN = r"collaps(?:e|es|ed|ing)|plummet(?:s|ed|ing)?|plunged"
_FLAT = (
    r"stable|unchanged|flat|steady|constant|no (?:significant |material )?change"
    r"|normal"
)


def _words(pattern: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![\w-])(?:{pattern})(?![\w-])")


_DIRECTIONS = (
    ("flat", False, _words(_FLAT)),
    ("up", True, _words(_STRONG_UP)),
    ("down", True, _words(_STRONG_DOWN)),
    ("up", False, _words(_UP)),
    ("down", False, _words(_DOWN)),
    ("worse", False, _words(r"degrad(?:ed|ation|es|ing)|worsen(?:s|ed|ing)?")),
    ("better", False, _words(r"improv(?:ed|es|ing|ement)|recovered")),
)
# Which way "worse" is. For resources it is unclear, so they are left out.
_WORSE = {
    "latency": "up",
    "latency-50": "up",
    "latency-90": "up",
    "error": "up",
    "workload": "down",
}

# Words for a resource problem, on its own or as the reason for the incident.
_CAUSE = _words(
    r"root cause|caus(?:e|es|ed|ing)|due to|because(?: of)?|led to|leading to"
    r"|result(?:s|ed|ing)? (?:in|from)|trigger(?:s|ed|ing)?(?: by)?|driven by|driver"
    r"|driving|stems? from|attributable to|reason|saturation|exhaustion|bottleneck"
    r"|starvation|contention|pressure"
)
# Of those, the claims that only describe the resource ("carts experienced CPU
# exhaustion") contain none of these words.
_BLAME = _words(
    r"root cause|caus(?:e|es|ed|ing)|due to|because(?: of)?|led to|leading to"
    r"|result(?:s|ed|ing)? (?:in|from)|trigger(?:s|ed|ing)?(?: by)?|driven by|driver"
    r"|driving|stems? from|attributable to|reason|fail(?:s|ed|ing|ures?)?|issues?"
    r"|problems?|impact|affected|degrad(?:e|ed|ation)|slowdown|incident|primary|main"
    r"|proximate|underlying|likely|probabl[ey]|identified|bottleneck"
)
_NEGATION = _words(
    r"not|no|never|without|neither|nor|cannot|isn't|wasn't|didn't|doesn't|rather than"
    r"|instead of|rul(?:e|es|ed|ing) out|exclud(?:e|es|ed|ing)|absen(?:t|ce)|unrelated"
    r"|refut(?:e|es|ed|ing)"
)
# These change what is being measured or how certain it is, so a mismatch with a
# recorded mean proves nothing.
_OUT_OF_SCOPE = _words(
    r"others?|peers?|neighbou?rs?|co-located|all|any|each|every|both|only|peak|max"
    r"|maximum|min|minimum|limits?|quota|if|would|could|may|might|per|cluster-wide"
    r"|node|nodes|host|total|cumulative|threshold|confidence|expected|versus|relative"
    r"|compared|before the|prior"
)

_STATUS = (
    "failed|running|ready|notready|degraded|pending|crashloopbackoff|succeeded|active"
    "|unknown|oomkilled|terminating|healthy|critical|error"
)
_STATUS_CLAIM = re.compile(
    rf"(?:status|state|phase|is|has|in|remains|=)[\s:='\"]*(?:in |a |now )?['\"]?"
    rf"(?P<status>{_STATUS})(?![\w-])"
)
_LINKS = (
    (
        "RUNS_ON",
        _words(r"(?:runs?|running|located|scheduled|hosted|deployed|placed|is) on"),
    ),
    ("BELONGS_TO", _words(r"belongs? to|part of|backs")),
    ("CALLS", _words(r"calls?|invokes?")),
    ("DEPENDS_ON", _words(r"depends? on|dependency of")),
    ("MANAGES", _words(r"manages?|managed by|owns|owned by")),
)

# Wording that adds no fact of its own. Anything not listed here, and not
# understood by the rules above, leaves the claim unchecked.
_FILLER = frozenset(
    """
a an the of in on at by to from for with and as its it is was were are be been has
have had did do does this that which there while during after before since when
mean means average averaged averages value values usage use used utilization
utilisation consumption level levels count counts metric metrics reading readings
baseline time timestamp around approximately about roughly nearly almost sharply
significantly severely severe massive massively dramatic dramatically sharp large
huge major substantial substantially clearly abruptly suddenly sudden strongly
service services pod pods container containers deployment application workload's
change changes changed changing shows showed shown show exhibited exhibits experienced
experiences saw observed recorded reported went moved high excessive heavy extreme
event incident window post pre seconds second bytes ms min minutes minute then over
more than least fold times percent anomaly anomalous increase itself own
modestly minimally slightly concurrent open
""".split()
)
# Extra wording allowed when a claim blames a resource. The incident itself is
# given, so naming it adds nothing; a crash, a leak or a rollout would.
_CAUSE_FILLER = frozenset(
    """
performance degradation degraded degrade failure failures failing fail failed issue
problem issues problems impact affected resource resources primary main likely
probable probably proximate underlying identified indicates indicating suggests
suggesting consistent evidence confirms confirmed internal internally intrinsic
self-induced self-generated within inside severe sustained condition slowdown
experiencing suffering suffered under type classified ultimately directly direct
""".split()
)

_NUMBER = r"[+-]?\d+(?:,\d{3})*(?:\.\d+)?(?:e[+-]?\d+)?"
_UNIT = r"(?:\s?(?:kb|mb|gb|kib|mib|gib|bytes|ms|seconds|sec|s|cores?)(?![a-z]))?"
_APPROX = r"(?:~|≈|approximately |about |around |roughly |nearly |almost )?"


def _value(name: str) -> str:
    """Pattern for one number and its unit, captured as name and name + "u"."""
    return rf"{_APPROX}(?P<{name}>{_NUMBER})(?P<{name}u>{_UNIT})(?!\s?[%x×\d]|\.\d)"


_PAIR = re.compile(
    rf"(?<![\w.])(?:from\s+)?(?:a\s+)?(?:(?:baseline|mean|average)\s+)*"
    rf"{_value('a')}\s*(?:to|->|→|-->)\s*{_value('b')}"
)
_PAIR_REVERSED = re.compile(
    rf"(?:to|at|reached)\s+{_value('b')}\s+from\s+(?:a\s+)?"
    rf"(?:(?:baseline|mean|average|of)\s+)*{_value('a')}"
)
_FACTOR = re.compile(
    rf"(?P<cmp>>=?|<=?|over |more than |at least |under |less than )?{_APPROX}"
    rf"(?P<low>{_NUMBER})(?:\s?-\s?(?P<high>\d+(?:\.\d+)?))?\s?"
    r"(?P<unit>x|×|%|percent|-?fold|times)(?![a-z0-9])"
)
_SINGLE = re.compile(rf"(?<![\w.-]){_value('v')}")
_ROUGH = re.compile(r"(?:~|≈|approximately|about|around|roughly|nearly|almost)")
_EPOCH = re.compile(r"(?:(?<=post-)|(?<![\w.-]))1[5-9]\d{8}(?![\w.])")
_WINDOW = re.compile(r"(?<![\w.])(\d+)[ -]?min(?:ute)?s?(?![a-z])")
_UNIT_SCALE = {
    "ms": (1e-3,),
    "kb": (1e3, 1024.0),
    "kib": (1024.0,),
    "mb": (1e6, 1024.0**2),
    "mib": (1024.0**2,),
    "gb": (1e9, 1024.0**3),
    "gib": (1024.0**3,),
}
_CLAUSE_BREAK = re.compile(r";|,\s*(?:and|but|while)?\s*|\s(?:and|but|while|whereas)\s")


@dataclass(frozen=True)
class MetricFact:
    """One recorded measurement. before is None for a single reading."""

    service: str
    metric: str
    before: Optional[float]
    after: float
    time: Optional[int]
    window: Optional[int]
    source: int

    @property
    def ratio(self) -> Optional[float]:
        """after / before, or None when there is nothing to compare."""
        if self.before is None:
            return None
        if self.before == 0:
            return 1.0 if self.after == 0 else float("inf")
        return self.after / self.before


@dataclass
class EvidenceIndex:  # pylint: disable=too-many-instance-attributes
    """Evidence records, parsed once and searched for every claim."""

    subject: Optional[str] = None
    records: list[dict[str, Any]] = field(default_factory=list)
    metrics: list[MetricFact] = field(default_factory=list)
    logs: list[tuple[str, str, int]] = field(default_factory=list)
    calls: list[CallFact] = field(default_factory=list)
    statuses: dict[str, tuple[str, int]] = field(default_factory=dict)
    links: dict[tuple[str, str, str], int] = field(default_factory=dict)
    names: set[str] = field(default_factory=set)

    def add_name(self, name: Any) -> None:
        """Register a service, pod or node name."""
        if name and re.fullmatch(r"[\w.-]{2,}", str(name)):
            self.names.add(str(name).lower())

    def add_text(self, text: str, record: dict[str, Any], owner: str = "") -> None:
        """Add a telemetry line such as "metric carts_cpu: mean 1 in the ...".

        owner is the resource that produced a line which does not say so.
        """
        self.records.append(record)
        source = len(self.records) - 1
        line = text.strip()
        match = _METRIC_LINE.match(line)
        if match:
            self.add_name(match["service"])
            self.metrics.append(
                MetricFact(
                    match["service"].lower(),
                    match["metric"].lower(),
                    float(match["before"]),
                    float(match["after"]),
                    int(match["time"]),
                    int(match["window"]),
                    source,
                )
            )
            return
        call = read_call(line, source)
        if call:
            self.add_name(call.caller)
            self.add_name(call.callee)
            self.calls.append(call)
            return
        match = _LOG_LINE.match(line)
        service = match["service"].lower() if match else owner
        self.add_name(service)
        self.logs.append(
            (service, _squash(match["message"] if match else line), source)
        )

    def add_node(self, item: dict[str, Any], record: dict[str, Any]) -> None:
        """Add a graph node returned by GraphTraversalRetriever."""
        properties = item.get("properties") or {}
        kind = str(item.get("type") or "").lower()
        path = item.get("path") or []
        owner = str(path[-2].get("name")).lower() if len(path) > 1 else ""
        self.add_name(owner)
        if kind == "log":
            self.add_text(str(properties.get("message") or ""), record, owner)
        elif kind == "metric":
            metric = _NODE_METRICS.get(str(properties.get("name")))
            value = properties.get("value")
            if metric and isinstance(value, (int, float)) and owner:
                self.records.append(record)
                self.metrics.append(
                    MetricFact(
                        owner,
                        metric,
                        None,
                        float(value),
                        properties.get("timestamp"),
                        None,
                        len(self.records) - 1,
                    )
                )
        else:
            self.records.append(record)
            source = len(self.records) - 1
            self.add_name(item.get("name"))
            if properties.get("status") and item.get("name"):
                self.statuses[str(item["name"]).lower()] = (
                    str(properties["status"]).lower(),
                    source,
                )
        self._add_links(item)

    def _add_links(self, item: dict[str, Any]) -> None:
        path = item.get("path") or []
        for relation, left, right in zip(
            item.get("relationships") or [], path, path[1:]
        ):
            if {"Log", "Metric"} & {*left.get("labels", []), *right.get("labels", [])}:
                continue
            pair = sorted(str(node.get("name")).lower() for node in (left, right))
            for name in pair:
                self.add_name(name)
            self.links.setdefault(
                (str(relation), pair[0], pair[1]), max(0, len(self.records) - 1)
            )


@dataclass
class Verdict:
    """The outcome for one claim."""

    verdict: str
    reason: str
    sources: list[int] = field(default_factory=list)


@dataclass
class _Change:  # pylint: disable=too-many-instance-attributes
    """What one clause says about one or more metrics."""

    names: list[str]
    metrics: list[str]
    direction: Optional[str] = None
    strong: bool = False
    negated: bool = False
    cause: bool = False
    blames: bool = False
    pair: Optional[tuple["_Quantity", "_Quantity"]] = None
    single: Optional["_Quantity"] = None
    single_is_before: bool = False
    factors: list["_Factor"] = field(default_factory=list)
    times: list[int] = field(default_factory=list)
    windows: list[int] = field(default_factory=list)
    out_of_scope: bool = False
    leftover: list[str] = field(default_factory=list)

    @property
    def has_numbers(self) -> bool:
        """Whether the clause states a value, a factor or a percentage."""
        return bool(self.pair or self.single or self.factors)


@dataclass(frozen=True)
class _Quantity:
    """A number as written, with the precision it was written to."""

    text: str
    unit: str
    approximate: bool

    @property
    def value(self) -> float:
        """The number in base units (seconds, bytes)."""
        scale = _UNIT_SCALE.get(self.unit.strip(), (1.0,))[0]
        return float(self.text.replace(",", "")) * scale

    def matches(self, actual: float) -> bool:
        """True if actual rounds to this number at the precision given."""
        digits = self.text.replace(",", "").lstrip("+-")
        value = float(digits)
        mantissa = digits.partition("e")[0].replace(".", "").lstrip("0")
        significant = max(1, len(mantissa))
        for scale in _UNIT_SCALE.get(self.unit.strip(), (1.0,)):
            scaled = abs(actual / scale)
            if value in (scaled, float(f"{scaled:.{significant - 1}e}")):
                return True
            if self.approximate and abs(scaled - value) <= 0.05 * scaled:
                return True
            # Models often cut digits off instead of rounding (0.1495 -> 0.14).
            step = 10.0 ** (len(f"{value:.0f}") - significant)
            if 0 < value < 1 or "e" in digits or "." in digits:
                decimals = len(digits.partition("e")[0].partition(".")[2])
                exponent = int(digits.partition("e")[2] or 0)
                step = 10.0 ** (exponent - decimals)
            if significant >= 2 and value <= scaled < value + step:
                return True
        return False


@dataclass(frozen=True)
class _Factor:
    """A relative change: "7.1x", "+248%", "2.5-3.5x", ">40%"."""

    low: float
    high: float
    percent: bool
    comparison: str = ""
    approximate: bool = False
    rounding: float = 0.0

    def matches(self, ratio: float) -> bool:
        """Compare with after/before."""
        if ratio in (0.0, float("inf")):
            # A fall to zero is a 100% fall; a rise from zero has no factor.
            return ratio == 0.0 and self.percent and self.low == self.high == 100.0
        if self.percent:
            actual = abs(ratio - 1.0) * 100.0
        else:
            actual = max(ratio, 1.0 / ratio)
        if self.comparison == "above":
            return actual >= self.low * 0.97
        if self.comparison == "below":
            return actual <= self.high * 1.03
        slack = 0.10 if self.approximate else 0.03
        return (
            self.low - max(self.rounding, self.low * slack)
            <= actual
            <= self.high + max(self.rounding, self.high * slack)
        )


def _squash(text: str) -> str:
    text = re.sub(r"\bzero\b", "0", text.lower().replace("’", "'"))
    return " ".join(text.split())


def _name_pattern(names: Iterable[str]) -> Optional[re.Pattern[str]]:
    ordered = sorted(names, key=len, reverse=True)
    if not ordered:
        return None
    # A trailing "_" is allowed: "carts_cpu" names the service carts.
    return re.compile(
        r"(?<![\w-])(?:" + "|".join(map(re.escape, ordered)) + r")(?![a-z0-9-])"
    )


def _blank(text: str, start: int, end: int) -> str:
    return text[:start] + " " * (end - start) + text[end:]


def _find_metrics(text: str) -> tuple[list[str], str]:
    found = []
    for match in _METRIC.finditer(text):
        key = _METRIC_KEYS[int((match.lastgroup or "m0")[1:])]
        if key not in found:
            found.append(key)
        text = _blank(text, *match.span())
    if "latency" in found and len({"latency-50", "latency-90"} & set(found)):
        found.remove("latency")
    return found, text


def _take_numbers(change: _Change, text: str) -> str:
    """Move every number in text into change; return what is left."""
    for match in _EPOCH.finditer(text):
        change.times.append(int(match[0]))
        text = _blank(text, *match.span())
    for match in _WINDOW.finditer(text):
        change.windows.append(int(match[1]))
        text = _blank(text, *match.span())

    def quantity(match: re.Match[str], name: str) -> _Quantity:
        before = text[max(0, match.start(name) - 14) : match.start(name)]
        rough = bool(re.search(_ROUGH.pattern + r"\s*$", before))
        return _Quantity(match[name], match[name + "u"] or "", rough)

    match = _PAIR_REVERSED.search(text) or _PAIR.search(text)
    if match:
        change.pair = (quantity(match, "a"), quantity(match, "b"))
        text = _blank(text, *match.span())

    for match in _FACTOR.finditer(text):
        low = abs(float(match["low"].replace(",", "")))
        sign = (match["cmp"] or "").strip()
        comparison = ""
        if sign:
            above = sign in {">", ">=", "over", "more than", "at least"}
            comparison = "above" if above else "below"
        change.factors.append(
            _Factor(
                low,
                float(match["high"] or low),
                match["unit"] in {"%", "percent"},
                comparison,
                bool(_ROUGH.search(match[0])),
                0.5 * 10.0 ** -len(match["low"].partition(".")[2]),
            )
        )
        if match["low"].startswith("+") and change.direction is None:
            change.direction = "up"
        if match["low"].startswith("-") and change.direction is None:
            change.direction = "down"
        text = _blank(text, *match.span())

    singles = list(_SINGLE.finditer(text))
    if len(singles) == 1 and not change.pair:
        change.single = quantity(singles[0], "v")
        change.single_is_before = bool(
            re.search(r"(?:from|baseline)[a-z\s]*$", text[: singles[0].start()])
        )
        text = _blank(text, *singles[0].span())
    return text


def _parse_clause(clause: str, names: Optional[re.Pattern[str]]) -> _Change:
    """Read one lower-case clause."""
    found = list(dict.fromkeys(names.findall(clause))) if names else []
    text = names.sub(lambda m: " " * len(m[0]), clause) if names else clause
    change = _Change(names=found, metrics=[])
    change.cause = bool(_CAUSE.search(text))
    change.blames = bool(_BLAME.search(text))
    change.out_of_scope = "non-" in text  # "non-CPU bottleneck" is not about CPU
    change.metrics, text = _find_metrics(text)
    change.negated = len(_NEGATION.findall(text)) % 2 == 1
    text = _NEGATION.sub(" ", text) if not _words(_FLAT).search(text) else text
    for word, factor in (("doubled", 2.0), ("tripled", 3.0), ("halved", 2.0)):
        if word in text:
            change.factors.append(_Factor(factor, factor, False, approximate=True))
    for direction, strong, pattern in _DIRECTIONS:
        if pattern.search(text):
            if change.direction is None:
                change.direction, change.strong = direction, strong
            elif direction != change.direction:
                change.out_of_scope = True  # two directions in one clause
            text = pattern.sub(" ", text)
    if change.direction == "flat":
        change.negated = False
    text = _take_numbers(change, text)
    change.out_of_scope |= bool(_OUT_OF_SCOPE.search(text))
    text = _CAUSE.sub(" ", text)
    allowed = _FILLER | _CAUSE_FILLER if change.cause else _FILLER
    change.leftover = [
        word
        for word in re.findall(r"[a-z0-9][\w/'-]*", text.replace("_", " "))
        if word not in allowed and word.removesuffix("'s") not in allowed
    ]
    if change.direction is None and change.pair:
        change.direction = "pair"
    return change


def _split_clauses(text: str) -> list[str]:
    """Split where both sides make their own statement about a metric."""

    def complete(part: str) -> bool:
        return bool(_METRIC.search(part)) and bool(
            any(pattern.search(part) for _, _, pattern in _DIRECTIONS)
            or _PAIR.search(part)
            or _FACTOR.search(part)
        )

    for match in _CLAUSE_BREAK.finditer(text):
        if text.count("(", 0, match.start()) > text.count(")", 0, match.start()):
            continue
        left, right = text[: match.start()], text[match.end() :]
        if complete(left) and complete(right):
            return [left, *_split_clauses(right)]
    return [text]


# One return per reason, so each verdict can say why.
# pylint: disable-next=too-many-return-statements,too-many-branches
def _check_fact(change: _Change, fact: MetricFact) -> tuple[str, str]:
    """Compare a clause with one measurement."""
    ratio = fact.ratio
    label = f"{fact.service} {fact.metric}"
    if ratio is None:
        if change.single and not change.factors and change.direction in (None, "up"):
            if change.single.matches(fact.after):
                return SUPPORTED, f"{label} was {fact.after:g}"
        return NOT_ENOUGH, f"only one reading of {label} is recorded"

    recorded = f"{label} went from {fact.before:g} to {fact.after:g}"
    moved = max(ratio, 1.0 / ratio if ratio else float("inf"))
    actual = "up" if ratio > 1.0 else "down"
    problems = []
    direction = change.direction
    if direction in ("worse", "better"):
        direction = _WORSE.get(fact.metric.partition("-")[0])
        if direction is None:
            return NOT_ENOUGH, f"{recorded}, which is not clearly better or worse"
        if change.direction == "better":
            direction = "down" if direction == "up" else "up"
    if direction in ("up", "down"):
        if actual != direction and moved > 1.005:
            problems.append("the direction is opposite")
        elif change.strong and moved < FLAT_RATIO:
            problems.append("the change was under 10%")
    elif direction == "flat":
        if moved >= CLEAR_RATIO:
            problems.append("it changed clearly")
        elif moved >= FLAT_RATIO:
            return NOT_ENOUGH, f"{recorded}, which is neither stable nor a clear change"
    if change.pair and not (
        change.pair[0].matches(fact.before or 0.0)
        and change.pair[1].matches(fact.after)
    ):
        problems.append("the values differ")
    if change.single:
        # "Rose to X" is the later value; a bare "was X" may be either.
        either = (fact.before or 0.0, fact.after)
        if change.single_is_before:
            either = either[:1]
        elif change.direction:
            either = either[1:]
        if not any(change.single.matches(value) for value in either):
            problems.append("the value differs")
    if any(not factor.matches(ratio) for factor in change.factors):
        problems.append(f"the size of the change differs (it was {ratio:.3g}x)")
    if problems:
        return CONTRADICTED, f"{recorded}: {', '.join(problems)}"
    if change.strong and moved < CLEAR_RATIO and not change.has_numbers:
        return NOT_ENOUGH, f"{recorded}, which is not a clear spike"
    if any(time != fact.time for time in change.times):
        return NOT_ENOUGH, f"{recorded}, but not at the time stated"
    if any(window != fact.window for window in change.windows):
        return NOT_ENOUGH, f"{recorded}, but over a different window"
    return SUPPORTED, recorded


def _facts_for(
    change: _Change, metric: str, evidence: EvidenceIndex
) -> list[MetricFact]:
    """The measurements a clause can be about."""
    wanted = ("latency-50", "latency-90") if metric == "latency" else (metric,)
    facts = [fact for fact in evidence.metrics if fact.metric in wanted]
    # A before/after pair says more than a single reading of the same metric.
    paired = [fact for fact in facts if fact.before is not None]
    facts = paired or facts
    if change.names:
        return [fact for fact in facts if fact.service in change.names]
    if evidence.subject and any(f.service == evidence.subject for f in facts):
        own = [fact for fact in facts if fact.service == evidence.subject]
        if not change.has_numbers:
            return own
        # Numbers identify the measurement, so an unnamed service may be any.
        results = [_check_fact(change, fact)[0] for fact in facts]
        if SUPPORTED in results:
            return [facts[results.index(SUPPORTED)]]
        return own
    return facts


def _check_metric(change: _Change, metric: str, evidence: EvidenceIndex) -> Verdict:
    facts = _facts_for(change, metric, evidence)
    if not facts:
        return Verdict(NOT_ENOUGH, f"no {metric} measurement for the service named")
    results = [(*_check_fact(change, fact), fact.source) for fact in facts]
    verdicts = {result[0] for result in results}
    one_service = len({fact.service for fact in facts}) == 1
    if metric.startswith("latency") and change.pair and SUPPORTED not in verdicts:
        if callers_measured(change.pair, change.names, evidence.calls):
            return Verdict(NOT_ENOUGH, "its callers measured this, not the service")
    if metric == "latency" and one_service:
        # "Latency rose" does not say which percentile, so either will do.
        for wanted in (SUPPORTED, NOT_ENOUGH, CONTRADICTED):
            for verdict, reason, source in results:
                if verdict == wanted:
                    return Verdict(verdict, reason, [source])
    if len(verdicts) == 1:
        return Verdict(results[0][0], results[0][1], [r[2] for r in results])
    if change.has_numbers and SUPPORTED in verdicts:
        chosen = next(result for result in results if result[0] == SUPPORTED)
        return Verdict(SUPPORTED, chosen[1], [chosen[2]])
    return Verdict(NOT_ENOUGH, "services differ and the claim does not say which")


def _check_cause(change: _Change, metric: str, evidence: EvidenceIndex) -> Verdict:
    """Rule out a blamed resource that did not rise. Never confirms a cause.

    A claim that only says the resource was under strain is supported if it rose
    clearly and more than the service's other recorded resources.
    """
    services = change.names or ([evidence.subject] if evidence.subject else [])
    ratios = {
        fact.metric: (fact.ratio, fact.source)
        for fact in evidence.metrics
        if fact.service in services
        and fact.metric in RESOURCES
        and fact.ratio is not None
    }
    if len(services) != 1 or metric not in ratios:
        return Verdict(NOT_ENOUGH, f"no {metric} measurement for one named service")
    ratio, source = ratios[metric]
    others = {key: value[0] for key, value in ratios.items() if key != metric}
    top = max(others, key=lambda key: others[key]) if others else None
    summary = f"{services[0]} {metric} changed {ratio:.3g}x"
    if ratio < FLAT_RATIO:
        return Verdict(CONTRADICTED, f"{summary}, so it did not rise", [source])
    largest = top is None or ratio > others[top]
    if change.blames:
        summary += "; the records cannot show that it was the cause"
    elif ratio >= CLEAR_RATIO and largest:
        return Verdict(
            SUPPORTED, f"{summary}, the largest resource rise recorded", [source]
        )
    elif not largest:
        summary += f", but {top} changed {others[top]:.3g}x"
    return Verdict(NOT_ENOUGH, summary, [source])


def _negate(verdict: Verdict) -> Verdict:
    flipped = {SUPPORTED: CONTRADICTED, CONTRADICTED: SUPPORTED}
    return Verdict(
        flipped.get(verdict.verdict, NOT_ENOUGH), verdict.reason, verdict.sources
    )


# pylint: disable-next=too-many-return-statements
def _check_change(change: _Change, evidence: EvidenceIndex) -> Verdict:
    """Check a clause about metrics."""
    if change.out_of_scope:
        return Verdict(NOT_ENOUGH, "it is about something the records do not cover")
    if change.negated and change.has_numbers:
        return Verdict(NOT_ENOUGH, "a negated number cannot be checked")
    if len(change.metrics) > 1 and change.has_numbers:
        return Verdict(NOT_ENOUGH, "it is unclear which metric the numbers describe")
    is_cause = change.cause and not change.has_numbers
    if is_cause and not set(change.metrics) & set(RESOURCES):
        return Verdict(NOT_ENOUGH, "it blames something the records do not measure")
    verdicts = []
    for metric in change.metrics:
        if is_cause and metric in RESOURCES:
            verdict = _check_cause(change, metric, evidence)
        elif is_cause and change.negated:
            continue  # "not caused by CPU" denies the CPU part, not the effect
        elif is_cause:
            effect = _Change(change.names, [metric], direction="worse")
            verdict = _check_metric(effect, metric, evidence)
        elif change.direction or change.has_numbers:
            verdict = _check_metric(change, metric, evidence)
        else:
            return Verdict(NOT_ENOUGH, "it states no change or value to check")
        verdicts.append(_negate(verdict) if change.negated else verdict)
    result = _combine(verdicts)
    if result.verdict != NOT_ENOUGH and change.leftover:
        return Verdict(
            NOT_ENOUGH,
            f"{result.reason}; not checked: {' '.join(change.leftover[:6])}",
            result.sources,
        )
    if result.verdict == SUPPORTED and change.cause and change.has_numbers:
        return Verdict(
            NOT_ENOUGH, f"{result.reason}; the cause was not checked", result.sources
        )
    return result


def _combine(verdicts: list[Verdict]) -> Verdict:
    """All parts must hold; one false part makes the claim false."""
    for wanted in (CONTRADICTED, NOT_ENOUGH):
        for verdict in verdicts:
            if verdict.verdict == wanted:
                return verdict
    return Verdict(
        SUPPORTED,
        "; ".join(dict.fromkeys(verdict.reason for verdict in verdicts)),
        [source for verdict in verdicts for source in verdict.sources],
    )


def _check_link(
    text: str, names: list[str], evidence: EvidenceIndex
) -> Optional[Verdict]:
    """Check "X runs on Y" style claims against graph relationships."""
    if len(names) != 2:
        return None
    pair = tuple(sorted(names))
    for relation, pattern in _LINKS:
        if not pattern.search(text):
            continue
        source = evidence.links.get((relation, *pair))
        if relation == "CALLS" and evidence.calls:
            # check_call has already looked for a claim about one of the calls.
            return Verdict(NOT_ENOUGH, "it is unclear what it says about the call")
        negated = bool(_NEGATION.search(text))
        if source is not None:
            verdict = Verdict(SUPPORTED, f"recorded: {relation} {pair}", [source])
            return _negate(verdict) if negated else verdict
        if relation == "RUNS_ON" and not negated:
            for (kind, *ends), other in evidence.links.items():
                if kind == relation and names[0] in ends:
                    return Verdict(
                        CONTRADICTED, f"recorded: {relation} {tuple(ends)}", [other]
                    )
        return Verdict(NOT_ENOUGH, f"no {relation} link between them is recorded")
    return None


def _check_status(
    text: str, names: list[str], evidence: EvidenceIndex
) -> Optional[Verdict]:
    match = _STATUS_CLAIM.search(text)
    if not match or len(names) != 1:
        return None
    if names[0] not in evidence.statuses:
        return Verdict(NOT_ENOUGH, f"no status is recorded for {names[0]}")
    status, source = evidence.statuses[names[0]]
    verdict = Verdict(
        SUPPORTED if status == match["status"] else CONTRADICTED,
        f"{names[0]} has status {status}",
        [source],
    )
    if _NEGATION.search(text):
        verdict = _negate(verdict)
    # "Failed because ..." says more than the status does.
    if verdict.verdict == SUPPORTED and _CAUSE.search(text):
        return Verdict(NOT_ENOUGH, verdict.reason + "; the cause was not checked")
    return verdict


def _check_quote(text: str, evidence: EvidenceIndex) -> Optional[Verdict]:
    """A claim that repeats a record, or quotes a recorded log message."""
    if len(text.split()) >= 4:
        for source, record in enumerate(evidence.records):
            if text in _squash(str(record.get("text") or "")):
                return Verdict(SUPPORTED, "repeats a recorded line", [source])
    if "log" not in text or _NEGATION.search(text):
        return None
    for quoted in re.findall(r"['\"“]([^'\"”]{8,})['\"”]", text):
        for service, message, source in evidence.logs:
            named = [name for name in evidence.names if name in text]
            if quoted.strip() in message and (not named or service in named):
                return Verdict(SUPPORTED, "quotes a recorded log line", [source])
    return None


_FOUND = {True: SUPPORTED, False: CONTRADICTED, None: NOT_ENOUGH}


def verify_claim(claim: str, evidence: EvidenceIndex) -> Verdict:
    """Decide whether the evidence supports or contradicts a claim."""
    text = _squash(claim).rstrip(".")
    quoted = _check_quote(text, evidence)
    if quoted:
        return quoted
    text = re.sub(r"\s*(?:-->|->|→)\s*", " -> ", text)
    found = check_call(text, evidence.calls, evidence.names) or check_readings(
        text, evidence.names, evidence.logs, evidence.metrics
    )
    if found:
        return Verdict(_FOUND[found[0]], *found[1:])
    pattern = _name_pattern(evidence.names)
    clauses = _split_clauses(text)
    verdicts = []
    inherited: list[str] = []
    for clause in clauses:
        change = _parse_clause(clause, pattern)
        change.names = change.names or inherited
        inherited = change.names
        if change.metrics:
            verdicts.append(_check_change(change, evidence))
            continue
        checked = _check_link(clause, change.names, evidence) or _check_status(
            clause, change.names, evidence
        )
        verdicts.append(
            checked or Verdict(NOT_ENOUGH, "it makes no statement the records cover")
        )
    return _combine(verdicts)


def is_measurement(text: str) -> bool:
    """Whether a line is a metric record this module can read."""
    return bool(_METRIC_LINE.match(text.strip()))


def names_in(texts: Iterable[str]) -> set[str]:
    """Service names mentioned in telemetry lines."""
    index = EvidenceIndex()
    for text in texts:
        index.add_text(text, {})
    return index.names


SAME = "same"
CONFLICT = "conflict"
DIFFERENT = "different"


def _pair_ratio(change: _Change) -> Optional[float]:
    if not change.pair:
        return None
    before, after = (quantity.value for quantity in change.pair)
    if before == 0:
        return 1.0 if after == 0 else float("inf")
    return after / before


def _directions(change: _Change) -> set[str]:
    """Every direction a claim states or implies through its numbers."""
    found = set()
    if change.direction in ("up", "down", "flat"):
        found.add(change.direction)
    elif change.direction in ("worse", "better") and len(change.metrics) == 1:
        worse = _WORSE.get(change.metrics[0])
        if worse:
            better = "down" if worse == "up" else "up"
            found.add(worse if change.direction == "worse" else better)
    ratio = _pair_ratio(change)
    if ratio is not None and ratio != 1.0 and "flat" not in found:
        found.add("up" if ratio > 1.0 else "down")
    return found


# pylint: disable-next=too-many-return-statements
def compare_claims(first: str, second: str, names: Iterable[str] = ()) -> str:
    """Whether two similarly worded claims actually agree.

    Sentence similarity cannot tell "rose" from "dropped" or "caused" from "did
    not cause": both pairs score above 0.8. This looks for what similarity
    misses. It is meant for pairs that are already close in wording.
    """
    pattern = _name_pattern({name.lower() for name in names})
    left, right = (
        _parse_clause(_squash(text).rstrip("."), pattern) for text in (first, second)
    )
    if left.names and right.names and set(left.names).isdisjoint(right.names):
        return DIFFERENT
    if left.metrics and right.metrics and set(left.metrics).isdisjoint(right.metrics):
        return DIFFERENT
    if left.negated != right.negated:
        return CONFLICT
    directions = _directions(left) | _directions(right)
    if len(directions) > 1:
        return CONFLICT
    if left.pair and right.pair:
        for mine, other in zip(left.pair, right.pair):
            if not (mine.matches(other.value) or other.matches(mine.value)):
                return CONFLICT
    for one, other in ((left, right), (right, left)):
        ratio = _pair_ratio(one)
        if ratio is not None and any(not f.matches(ratio) for f in other.factors):
            return CONFLICT
    if len(left.factors) == 1 == len(right.factors):
        first_size, second_size = left.factors[0], right.factors[0]
        if first_size.percent == second_size.percent and not (
            second_size.low * 0.9 <= first_size.high
            and first_size.low <= second_size.high * 1.1
        ):
            return CONFLICT
    return SAME

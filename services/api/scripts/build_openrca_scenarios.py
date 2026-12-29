"""Turns OpenRCA 2.0 incidents into CloudGraph scenarios.

    python build_openrca_scenarios.py <dataset snapshot folder> <output folder>
        [--cases names.txt]

Needs pyarrow (tested with 27.0.0). Everything else is the standard library.

Two outputs are kept apart on purpose:

- scenarios/<id>.json: the symptom and the evidence. It is built from the ten
  telemetry files only. The four answer files are never opened for it, and the
  incident's own name is left out because many names contain the answer.
- answers.json: the known causes, for scoring only.

Evidence covers every service by the same rules, so what is shown does not hint
at the cause. Every retrieval method chooses from this same evidence.
"""

import argparse
import collections
import concurrent.futures
import dataclasses
import hashlib
import json
import math
import re
from pathlib import Path

TELEMETRY = {
    "traces": (
        "time",
        "span_id",
        "parent_span_id",
        "service_name",
        "span_name",
        "attr.span_kind",
        "duration",
        "attr.status_code",
        "attr.http.response.status_code",
    ),
    "logs": ("time", "service_name", "level", "message"),
    "metrics": ("time", "service_name", "metric", "value"),
}
# Dataset metric -> name in the evidence lines, which the claim checker reads.
RESOURCES = {"k8s.pod.cpu.usage": "cpu", "k8s.pod.memory.working_set": "mem"}
HEALTH = {"k8s.container.ready": "ready", "k8s.container.restarts": "restarts"}

SQL = ("SELECT ", "INSERT ", "UPDATE ", "DELETE ", "REPLACE ")
MIN_REQUESTS = 5  # fewer than this before the fault is too few to compare
MOST_CHANGE = 5.0  # for something that stopped or appeared; also the upper limit
# Readings below these are too small for their ratio to mean anything.
FLOORS = {"cpu": 0.01, "mem": 1e7, "workload": 0.1, "ready": 0.1, "restarts": 0.1}
MIN_CHANGE = 0.5  # 1.4 times slower, or 5% more requests failing
SYMPTOM_ENDPOINTS = 3
PROBLEM_LOGS, OTHER_LOGS = 3, 1  # kinds of log line kept per service
LOG_LENGTH = 300

_SECRETS = (
    (re.compile(r"eyJ[\w-]{8,}\.[\w-]{8,}(?:\.[\w-]+)?"), "<TOKEN>"),
    (re.compile(r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b", re.I), "<ID>"),
)
# Parts that differ between lines of the same kind: ids, numbers, quoted text and
# "[name: value]" fields.
_VARIABLE = re.compile(
    r"<ID>|\b[0-9a-f]{8,}\b|\d+|\"[^\"]*\"|'[^']*'|(?<=: )[^\[\]]+(?=\])", re.I
)
_PROBLEM = re.compile(r"warn|error|fatal|critical|severe", re.I)
_PROBLEM_TEXT = re.compile(r"error|exception|fail|timed? ?out|refused", re.I)


class UnusableIncident(ValueError):
    """The telemetry cannot support an investigation. The message says why."""


@dataclasses.dataclass(frozen=True)
class Span:
    """One traced operation. Durations are in seconds."""

    span_id: str
    parent_id: str
    service: str
    name: str
    kind: str
    duration: float
    failed: bool

    @property
    def is_request(self):
        """Whether the service was handling a request, not making one."""
        return self.kind in ("Server", "Consumer")


@dataclasses.dataclass
class Requests:
    """Requests of one kind in one time window."""

    durations: list = dataclasses.field(default_factory=list)
    errors: int = 0

    def add(self, span):
        """Count one request."""
        self.durations.append(span.duration)
        self.errors += span.failed

    def quantile(self, part):
        """Duration that this share of the requests stayed under."""
        return sorted(self.durations)[int(part * (len(self.durations) - 1))]

    @property
    def error_share(self):
        """Share of requests that failed."""
        return self.errors / len(self.durations)


def change(before, after):
    """How much worse requests got: slower, failing or gone. 0 = no change."""
    if len(before.durations) < MIN_REQUESTS:
        return 0.0
    if not after.durations:
        return MOST_CHANGE
    slower = 0.0
    if len(after.durations) >= 3:
        slower = max(
            math.log2((after.quantile(part) + 1e-4) / (before.quantile(part) + 1e-4))
            for part in (0.5, 0.9)
        )
    # An error rate up by 10 points weighs as much as doubling the time.
    return max(slower, 10 * (after.error_share - before.error_share), 0.0)


def moved(before, after, floor):
    """How far a reading moved, up or down. 1 = doubled or halved."""
    return abs(math.log2((after + floor) / (before + floor)))


# --- Reading -----------------------------------------------------------------


def read_rows(path, columns):
    """Read one telemetry file as tuples. Times become whole nanoseconds."""
    # Only this function needs pyarrow, so the rules can be tested without it.
    # pylint: disable-next=import-outside-toplevel,import-error
    import pyarrow

    # pylint: disable-next=import-outside-toplevel,import-error
    from pyarrow import parquet

    table = parquet.read_table(path, columns=list(columns))
    # Files differ in time unit, sometimes within one incident.
    nanoseconds = pyarrow.timestamp("ns", tz="UTC")
    times = table["time"].cast(nanoseconds).cast(pyarrow.int64())
    table = table.set_column(table.schema.get_field_index("time"), "time", times)
    return list(zip(*(table[name].to_pylist() for name in columns)))


def read_window(folder, window, read=read_rows):
    """The telemetry of one window ("normal" or "abnormal")."""
    return {
        kind: read(Path(folder) / f"{window}_{kind}.parquet", columns)
        for kind, columns in TELEMETRY.items()
    }


def to_spans(rows):
    """Turn trace rows into spans."""
    return [
        Span(
            span_id,
            parent_id,
            service,
            name or "",
            kind,
            (duration or 0) / 1e9,
            status == "Error" or (code or 0) >= 500,
        )
        for _, span_id, parent_id, service, name, kind, duration, status, code in rows
        if service
    ]


def time_range(window):
    """First and last second covered by any telemetry in the window."""
    times = [row[0] for rows in window.values() for row in rows]
    return min(times) / 1e9, max(times) / 1e9


# --- Traces ------------------------------------------------------------------


class CallFinder:  # pylint: disable=too-few-public-methods
    """Works out which service each call went to.

    A call that got no answer has no span on the other side, and those are the
    calls that matter most in an incident. They are given to the service that
    usually answers the same call, if it is missing from that request.
    """

    def __init__(self, normal_spans):
        votes = collections.defaultdict(collections.Counter)
        by_id = {span.span_id: span for span in normal_spans}
        for span in normal_spans:
            caller = by_id.get(span.parent_id)
            if caller and caller.service != span.service:
                votes[self._key(caller, by_id)][span.service] += 1
        self.usual = {
            key: [name for name, _ in count.most_common()]
            for key, count in votes.items()
        }

    @staticmethod
    def _request(span, by_id):
        """The request the service was handling when it made this call."""
        above = span
        for _ in range(50):
            above = by_id.get(above.parent_id)
            if above is None or above.service != span.service:
                return None
            if above.is_request:
                return above
        return None

    def _key(self, call, by_id):
        request = self._request(call, by_id)
        return call.service, request and request.name, call.name

    def calls(self, spans):
        """(caller, callee) -> the calls, as the caller experienced them."""
        by_id = {span.span_id: span for span in spans}
        answered = collections.defaultdict(set)  # call -> services that answered
        reached = collections.defaultdict(set)  # request -> services that answered
        for span in spans:
            caller = by_id.get(span.parent_id)
            if caller and caller.service != span.service:
                answered[caller.span_id].add(span.service)
                request = self._request(caller, by_id)
                if request:
                    reached[request.span_id].add(span.service)
        found = collections.defaultdict(Requests)
        for span in spans:
            callees = answered.get(span.span_id)
            if not callees and span.kind == "Client":
                callees = self._missing_callee(span, by_id, reached)
            for callee in callees or ():
                found[span.service, callee].add(span)
        return found

    def _missing_callee(self, call, by_id, reached):
        if call.name.startswith(SQL):
            return ["mysql"]  # it reports no spans, only its callers do
        request = self._request(call, by_id)
        got = reached.get(request.span_id, set()) if request else set()
        expected = self.usual.get(self._key(call, by_id), [])
        return [name for name in expected if name not in got][:1]


def group_requests(spans, key):
    """Group the requests that services handled."""
    groups = collections.defaultdict(Requests)
    for span in spans:
        if span.is_request:
            groups[key(span)].add(span)
    return groups


def is_page(span):
    """Whether this is a request for a page or endpoint, such as "GET /cart"."""
    return span.is_request and " /" in span.name


def find_entry(spans, calls):
    """The service users talk to, and the load generators that act as users.

    The entry is the busiest service that no other service calls. A plain proxy
    names no pages, so the service it calls most is used instead.
    """
    handled = collections.Counter(span.service for span in spans if span.is_request)
    users = {caller for caller, _ in calls} - handled.keys()
    called = {callee for caller, callee in calls if caller not in users}
    top = [name for name in handled if name not in called]
    if not top:
        raise UnusableIncident("no entry service")
    entry = min(top, key=lambda name: (-handled[name], name))
    with_pages = {span.service for span in spans if is_page(span)}
    if entry not in with_pages:
        behind = {
            callee: len(group.durations)
            for (caller, callee), group in calls.items()
            if caller == entry and callee in with_pages
        }
        if not behind:
            raise UnusableIncident("no named page or endpoint")
        entry = min(behind, key=lambda name: (-behind[name], name))
    return entry, users


# --- Evidence text -----------------------------------------------------------


def seconds(value):
    """A duration as text."""
    return f"{value:.3g} s"


def compare_requests(before, after):
    """Before and after, in words, for one kind of request."""
    if not after.durations:
        return f"{len(before.durations)} requests before, none after"
    if not before.durations:
        return (
            f"no requests before, {len(after.durations)} after with "
            f"{after.error_share:.1%} failing"
        )
    return (
        f"{before.error_share:.1%} failing before, {after.error_share:.1%} after; "
        f"90% finished within {seconds(before.quantile(0.9))} before, "
        f"{seconds(after.quantile(0.9))} after"
    )


def describe_symptom(entry, before, after):
    """What users would notice, by a fixed rule that sees only public endpoints.

    Page addresses are left out. Many name the service behind the page, and in 44
    of the 98 tuning incidents that was a faulty one.
    """
    ranked = sorted(
        (
            (-change(group, after.get(key, Requests())), key[1])
            for key, group in before.items()
            if key[0] == entry
        ),
    )
    worst = [name for score, name in ranked if -score >= MIN_CHANGE]
    if not worst:
        raise UnusableIncident("users would notice nothing")
    details = [
        f"Page {number}: "
        + compare_requests(before[entry, name], after.get((entry, name), Requests()))
        for number, name in enumerate(worst[:SYMPTOM_ENDPOINTS], start=1)
    ]
    return f"Users report slow or failing requests on {entry}. " + ". ".join(details)


class Evidence:
    """Collects evidence items for one incident."""

    def __init__(self, start, end, started_before):
        self.start, self.end = int(start), int(end)
        self.minutes = [
            max(1, round((start - started_before) / 60)),
            max(1, round((end - start) / 60)),
        ]
        self.items = []

    def add(self, kind, service, text, size, **more):
        """Add one item. size is how much it changed, on one scale for all kinds.

        Summaries are dated to the end of the window.
        """
        self.items.append(
            {
                "kind": kind,
                "service": service,
                "text": text,
                "timestamp": self.end,
                "change": round(min(size, MOST_CHANGE), 3),
                **more,
            }
        )

    def metric(self, service, name, means, size):
        """Add a line in the wording the claim checker can read."""
        self.add(
            "metric",
            service,
            f"metric {service}_{name}: mean {means[0]:.4g} in the "
            f"{self.minutes[0]}min before {self.start}, {means[1]:.4g} in the "
            f"{self.minutes[1]}min after",
            size,
        )


def _mean_readings(rows, hidden):
    """(service, metric) -> mean over one window."""
    values = collections.defaultdict(list)
    for _, service, metric, value in rows:
        name = RESOURCES.get(metric) or HEALTH.get(metric)
        if name and service and service not in hidden and value is not None:
            values[service, name].append(value)
    return {key: sum(found) / len(found) for key, found in values.items()}


def add_resources(evidence, normal, abnormal, hidden):
    """CPU and memory of every service, and health where it changed."""
    means = [_mean_readings(rows, hidden) for rows in (normal, abnormal)]
    seen = [{service for service, name in mean if name == "cpu"} for mean in means]
    for service in sorted(seen[0] ^ seen[1]):
        when = "after" if service in seen[0] else "before"
        evidence.add(
            "metric",
            service,
            f"service {service}: no CPU or memory readings {when} {evidence.start}",
            MOST_CHANGE,
        )
    for key in sorted(means[0].keys() & means[1].keys()):
        before, after = means[0][key], means[1][key]
        if key[1] in RESOURCES.values() or not math.isclose(before, after):
            size = moved(before, after, FLOORS[key[1]])
            evidence.metric(*key, (before, after), size)


def add_traffic(evidence, before, after, lengths):
    """Requests per second, errors and response times of every service."""
    for service in sorted(before.keys() | after.keys()):
        old, new = before.get(service), after.get(service)
        counts = [len(group.durations) if group else 0 for group in (old, new)]
        rates = [count / length for count, length in zip(counts, lengths)]
        size = moved(*rates, FLOORS["workload"])
        evidence.metric(service, "workload", rates, size)
        if old and new:
            shares = old.error_share, new.error_share
            evidence.metric(service, "error", shares, 10 * abs(shares[1] - shares[0]))
            for part in (0.5, 0.9):
                name = f"latency-{part * 100:.0f}"
                times = old.quantile(part), new.quantile(part)
                evidence.metric(service, name, times, moved(*times, 1e-4))


def add_calls(evidence, before, after):
    """How every call between two services changed."""
    links = []
    for caller, callee in sorted(before.keys() | after.keys()):
        old = before.get((caller, callee), Requests())
        new = after.get((caller, callee), Requests())
        text = f"call [{caller} -> {callee}] {compare_requests(old, new)}"
        evidence.add("call", caller, text, change(old, new), callee=callee)
        links.append(
            {
                "caller": caller,
                "callee": callee,
                "requests_before": len(old.durations),
                "requests_after": len(new.durations),
            }
        )
    return links


def clean(message):
    """One line, without credentials or ids."""
    text = " ".join(message[: 2 * LOG_LENGTH].split())
    for pattern, replacement in _SECRETS:
        text = pattern.sub(replacement, text)
    return text[:LOG_LENGTH]


def _log_kind(message):
    """The message without the parts that vary. Error texts are kept."""
    return _VARIABLE.sub(
        lambda part: part[0] if _PROBLEM_TEXT.search(part[0]) else "#", clean(message)
    )


def _log_kinds(rows, hidden):
    """(service, message without its variable parts) -> count, first line."""
    kinds = {}
    for time, service, level, message in rows:
        if not service or service in hidden or not message:
            continue
        key = service, _log_kind(message)
        known = kinds.get(key)
        if known is None:
            kinds[key] = [1, time, level or "", message]
            continue
        known[0] += 1
        if time < known[1]:
            known[1:] = time, level or "", message
    return kinds


def _rank_logs(normal, abnormal, hidden):
    """service -> (is a problem, time, text, rise), those that rose most first."""
    before = _log_kinds(normal, hidden)
    ranked = collections.defaultdict(list)
    for key, (count, time, level, message) in _log_kinds(abnormal, hidden).items():
        usual = before[key][0] if key in before else 0
        problem = bool(_PROBLEM.search(level) or _PROBLEM_TEXT.search(message))
        line = " ".join(filter(None, (level, clean(message))))
        text = (
            f"log [{key[0]}] {line} (similar lines: "
            f"{usual if normal else 'unknown'} before, {count} after)"
        )
        rise = (count + 1) / (usual + 1)
        ranked[key[0]].append((-rise, time, problem, text))
    return {
        service: [
            # Without logs from before, nothing is known to have risen.
            (problem, time, text, max(0.0, math.log2(-rise)) if normal else 0.0)
            for rise, time, problem, text in sorted(found)
        ]
        for service, found in sorted(ranked.items())
    }


def add_logs(evidence, normal, abnormal, hidden):
    """Real lines from after the fault: per service, the kinds that rose most.

    Some incidents have no logs in one window. That is said, never counted as 0.
    """
    for service, lines in _rank_logs(normal, abnormal, hidden).items():
        room = {True: PROBLEM_LOGS, False: OTHER_LOGS}
        for problem, time, text, size in lines:
            if room[problem]:
                room[problem] -= 1
                evidence.add("log", service, text, size, timestamp=int(time / 1e9))


# --- Scenario ----------------------------------------------------------------


def scenario_id(case):
    """A name that says nothing about the incident."""
    return f"orca-{hashlib.sha256(case.encode()).hexdigest()[:8]}"


def collect_evidence(normal, abnormal, spans, calls, users):
    """All evidence of one incident, and the links between its services."""
    started, _ = time_range(normal)
    start, end = time_range(abnormal)
    evidence = Evidence(start, end, started)
    add_resources(evidence, normal["metrics"], abnormal["metrics"], users)
    add_traffic(
        evidence,
        *(group_requests(window, lambda s: s.service) for window in spans),
        (max(1.0, start - started), max(1.0, end - start)),
    )
    inside = [
        {link: group for link, group in window.items() if link[0] not in users}
        for window in calls
    ]
    links = add_calls(evidence, *inside)
    add_logs(evidence, normal["logs"], abnormal["logs"], users)
    return evidence, links


def build_scenario(identifier, normal, abnormal):
    """Build one scenario from the telemetry of the two windows."""
    windows = {"before": normal, "during": abnormal}
    for name, window in windows.items():
        for kind in ("traces", "metrics"):
            if not window[kind]:
                raise UnusableIncident(f"no {kind} {name} the fault")
    spans = [to_spans(window["traces"]) for window in windows.values()]
    finder = CallFinder(spans[0])
    calls = [finder.calls(window) for window in spans]
    entry, users = find_entry(spans[0], calls[0])
    symptom = describe_symptom(
        entry,
        *(
            group_requests(filter(is_page, window), lambda s: (s.service, s.name))
            for window in spans
        ),
    )
    evidence, links = collect_evidence(normal, abnormal, spans, calls, users)
    return {
        "id": identifier,
        "query": symptom,
        "target_service": entry,
        "target_entity": entry,
        "started_at": evidence.start,
        "investigated_at": evidence.end,
        "missing_logs": [k for k, window in windows.items() if not window["logs"]],
        "services": sorted(
            {item["service"] for item in evidence.items}
            | {link["callee"] for link in links}
        ),
        "calls": links,
        "evidence": evidence.items,
        "observed_symptoms": [item["text"] for item in evidence.items],
    }


def read_answer(folder):
    """The known answer. For scoring only: never pass this to an agent."""
    label = json.loads((Path(folder) / "label.json").read_text(encoding="utf-8"))
    return {
        "case": label["case"],
        "system": label["system"],
        "faults": label["faults"],
        "service_edges": label["service_edges"],
    }


def convert(folder, out):
    """Write one scenario. Returns (id, None) or (id, why it was left out)."""
    folder = Path(folder)
    identifier = scenario_id(folder.name)
    try:
        scenario = build_scenario(
            identifier, read_window(folder, "normal"), read_window(folder, "abnormal")
        )
    except UnusableIncident as exc:
        return identifier, str(exc)
    path = Path(out) / "scenarios" / f"{identifier}.json"
    path.write_text(json.dumps(scenario, indent=1), encoding="utf-8")
    return identifier, None


def main():
    """Convert the chosen incidents and write the answers separately."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--cases", type=Path, help="file with one case name per line")
    args = parser.parse_args()

    folders = sorted((args.snapshot / "cases").iterdir())
    if args.cases:
        wanted = set(args.cases.read_text(encoding="utf-8").split())
        missing = wanted - {folder.name for folder in folders}
        if missing:
            parser.error(f"not in the dataset: {sorted(missing)[:3]}")
        folders = [folder for folder in folders if folder.name in wanted]
    (args.out / "scenarios").mkdir(parents=True, exist_ok=True)

    with concurrent.futures.ProcessPoolExecutor() as pool:
        results = dict(pool.map(convert, folders, [args.out] * len(folders)))
    left_out = {name: why for name, why in results.items() if why}
    answers = {scenario_id(folder.name): read_answer(folder) for folder in folders}
    for name, content in (("answers", answers), ("left_out", left_out)):
        path = args.out / f"{name}.json"
        path.write_text(json.dumps(content, indent=1), encoding="utf-8")
    print(f"{len(results) - len(left_out)} scenarios written to {args.out}")
    for why, count in collections.Counter(left_out.values()).most_common():
        print(f"  left out {count}: {why}")


if __name__ == "__main__":
    main()

"""Pilot: can telemetry tell true failure-spread links from false ones?

See README.md for the design. No LLM is called.

    python pilot.py extract <dataset snapshot folder> features.json
    python pilot.py score features.json --split dev
    python pilot.py score features.json --split test

Needs pyarrow. Everything else is the standard library.
"""

import argparse
import collections
import concurrent.futures
import dataclasses
import json
import math
import pathlib
import random

HERE = pathlib.Path(__file__).resolve().parent
COLUMNS = [
    "span_id",
    "parent_span_id",
    "span_name",
    "service_name",
    "duration",
    "attr.span_kind",
    "attr.status_code",
    "attr.http.response.status_code",
]
SQL = ("SELECT ", "INSERT ", "UPDATE ", "DELETE ", "REPLACE ")


@dataclasses.dataclass
class Group:
    """Requests of one kind in one time window."""

    durations: list = dataclasses.field(default_factory=list)
    errors: int = 0

    def add(self, duration, error):
        """Count one request."""
        self.durations.append(duration)
        self.errors += error


def _read(path):
    # Only extraction needs pyarrow.
    # pylint: disable-next=import-outside-toplevel,import-error
    from pyarrow import parquet

    table = parquet.read_table(path, columns=COLUMNS)
    return list(zip(*(table[name].to_pylist() for name in COLUMNS)))


def _server_span(span, by_id):
    """The request the service was handling when it made this span."""
    service = span[3]
    for _ in range(50):
        span = by_id.get(span[1])
        if span is None or span[3] != service:
            return None
        if span[5] in ("Server", "Consumer"):
            return span
    return None


def _usual_callees(spans, by_id):
    """(caller, endpoint, operation) -> services that answer it, most used first."""
    votes = collections.defaultdict(collections.Counter)
    for span in spans:
        above = by_id.get(span[1])
        if above and above[3] != span[3]:
            request = _server_span(above, by_id)
            votes[above[3], request and request[2], above[2]][span[3]] += 1
    return {key: [n for n, _ in count.most_common()] for key, count in votes.items()}


# pylint: disable-next=too-many-locals
def _window(spans, usual):
    """Group one window's requests by service, by link and by calling endpoint."""
    by_id = {span[0]: span for span in spans}
    services = collections.defaultdict(Group)
    links = collections.defaultdict(Group)
    endpoints = collections.defaultdict(Group)
    link_endpoints = collections.defaultdict(set)
    answered = {}
    reached = collections.defaultdict(set)  # request -> services that answered it
    for span in spans:
        above = by_id.get(span[1])
        if above and above[3] != span[3]:
            answered[above[0]] = span[3]
            request = _server_span(above, by_id)
            if request:
                reached[request[0]].add(span[3])
    for span in spans:
        span_id, _, name, service, duration, kind, status, code = span
        error = status == "Error" or (code or 0) >= 500
        if kind in ("Server", "Consumer"):
            services[service].add(duration, error)
            endpoints[service, name].add(duration, error)
        request = _server_span(span, by_id)
        callee = answered.get(span_id)
        if callee is None and kind == "Client":
            if name.startswith(SQL):
                callee = "mysql"
            else:
                # Nobody answered. Blame the usual callee that is missing here.
                expected = usual.get((service, request and request[2], name), [])
                got = reached[request[0]] if request else set()
                callee = next((n for n in expected if n not in got), None)
        if callee is None:
            continue
        links[callee, service, name].add(duration, error)
        if request:
            link_endpoints[callee, service, name].add(request[2])
    return services, links, endpoints, link_endpoints


def _change(before, after):
    """How much worse a group of requests got: slower or failing. 0 = no change."""
    if len(before.durations) < 5 or not after.durations:
        return 0.0
    slower = 0.0
    if len(after.durations) >= 3:
        for part in (0.5, 0.9):
            first, second = (
                sorted(group.durations)[int(part * (len(group.durations) - 1))]
                for group in (before, after)
            )
            slower = max(slower, math.log2((second + 1e5) / (first + 1e5)))
    failing = after.errors / len(after.durations) - before.errors / len(
        before.durations
    )
    # An error rate up by 10 points weighs as much as doubling the time.
    return max(slower, 10 * failing, 0.0)


# pylint: disable-next=too-many-locals
def extract_case(folder):
    """Features and labels of every "A affected B" claim in one incident."""
    folder = pathlib.Path(folder)
    normal = _read(folder / "normal_traces.parquet")
    abnormal = _read(folder / "abnormal_traces.parquet")
    usual = _usual_callees(normal, {span[0]: span for span in normal})
    before = _window(normal, usual)
    after = _window(abnormal, usual)

    def service_change(name):
        if name == "mysql":  # it has no spans of its own, only its callers do
            merged = [Group(), Group()]
            for group, window in zip(merged, (before, after)):
                for (callee, _, _), calls in window[1].items():
                    if callee == name:
                        group.durations += calls.durations
                        group.errors += calls.errors
            return _change(*merged)
        missing = name in before[0] and name not in after[0]
        return 5.0 if missing else _change(before[0][name], after[0][name])

    label = json.loads((folder / "label.json").read_text(encoding="utf-8"))
    true_links = {tuple(edge) for edge in label["service_edges"]}
    claims = {}
    for key in {**before[1], **after[1]}:
        callee, caller, _ = key
        if caller == "loadgenerator":
            continue
        claim = claims.setdefault(
            (callee, caller),
            {
                "cause": callee,
                "effect": caller,
                "true": (callee, caller) in true_links,
                "calls_before": 0,
                "calls_after": 0,
                "change_cause": service_change(callee),
                "change_effect": service_change(caller),
                "kinds": [],
            },
        )
        claim["calls_before"] += len(before[1][key].durations)
        claim["calls_after"] += len(after[1][key].durations)
        if len(before[1][key].durations) < 5 or not after[1][key].durations:
            continue  # too rare to judge, or gone during the incident
        call = _change(before[1][key], after[1][key])
        requests = [
            _change(before[2][caller, endpoint], after[2][caller, endpoint])
            for endpoint in before[3][key] | after[3][key]
        ]
        # A caller with no server spans (a browser, a job) feels the call itself.
        claim["kinds"].append([call, max(requests, default=call)])
    return {
        "case": folder.name,
        "uncovered": sorted(map(list, true_links - set(claims))),
        "claims": [claims[pair] for pair in sorted(claims)],
    }


def link_change(claim):
    """Did B's own calls to A get worse, and the B requests that make them?"""
    return max((min(call, request) for call, request in claim["kinds"]), default=0.0)


def seen(score):
    """Score 0 unless calls from B to A exist in both windows to compare."""
    return lambda claim: score(claim) if claim["kinds"] else 0.0


# The last one is the new check. The rest are simple checkers to beat.
CHECKERS = {
    "Call graph": lambda claim: 1.0,
    "Traffic": lambda claim: claim["calls_before"],
    "B unhealthy": seen(lambda claim: claim["change_effect"]),
    "A unhealthy": seen(lambda claim: claim["change_cause"]),
    "Both unhealthy": seen(
        lambda claim: min(claim["change_cause"], claim["change_effect"])
    ),
    "A plus B": seen(lambda claim: claim["change_cause"] + claim["change_effect"]),
    "Link check (new)": seen(lambda claim: link_change(claim) + claim["change_cause"]),
}


def auroc(claims, name):
    """Chance that a true claim scores above a false one (ties count half)."""
    checker = CHECKERS[name]
    ranked = sorted((checker(claim), claim["true"]) for claim in claims)
    positives = sum(true for _, true in ranked)
    negatives = len(ranked) - positives
    if not positives or not negatives:
        return float("nan")
    wins = below = index = 0
    while index < len(ranked):
        end = index
        while end < len(ranked) and ranked[end][0] == ranked[index][0]:
            end += 1
        tied = [true for _, true in ranked[index:end]]
        wins += sum(tied) * (below + (len(tied) - sum(tied)) / 2)
        below += len(tied) - sum(tied)
        index = end
    return wins / (positives * negatives)


def average_precision(claims, name):
    """Average share of true claims among the top-ranked ones. Ties: by name."""
    checker = CHECKERS[name]
    ranked = sorted(claims, key=lambda c: (-checker(c), c["cause"], c["effect"]))
    found = total = 0
    for rank, claim in enumerate(ranked, 1):
        if claim["true"]:
            found += 1
            total += found / rank
    return total / found if found else float("nan")


def report(title, cases, rounds=1000):
    """Print each checker's scores, and the new check's AUROC lead over it."""
    claims = [claim for case in cases for claim in case["claims"]]
    true = sum(claim["true"] for claim in claims)
    missed = sum(len(case["uncovered"]) for case in cases)
    print(f"\n=== {title}: {len(cases)} incidents, {len(claims)} claims, {true} true")
    print(f"true links with no such call in the traces (left out): {missed}")
    rng = random.Random(0)
    samples = collections.defaultdict(list)
    for _ in range(rounds):
        drawn = [c for case in rng.choices(cases, k=len(cases)) for c in case["claims"]]
        for name in CHECKERS:
            samples[name].append(auroc(drawn, name))
    new = list(CHECKERS)[-1]
    print(f"  {'':18}AUROC (95% interval)     average precision   new check leads by")
    for name in CHECKERS:
        low, high = _interval(samples[name])
        line = f"  {name:18}{auroc(claims, name):.3f} ({low:.3f} to {high:.3f})"
        line += f"   {average_precision(claims, name):.3f}"
        if name != new:
            low, high = _interval([a - b for a, b in zip(samples[new], samples[name])])
            lead = auroc(claims, new) - auroc(claims, name)
            line += f"               {lead:+.3f} ({low:+.3f} to {high:+.3f})"
        print(line)


def _interval(values):
    ordered = sorted(value for value in values if not math.isnan(value))
    return ordered[int(0.025 * len(ordered))], ordered[int(0.975 * len(ordered)) - 1]


def main():
    """Command line."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    extract = commands.add_parser("extract")
    extract.add_argument("dataset", type=pathlib.Path)
    extract.add_argument("output", type=pathlib.Path)
    extract.add_argument("--split", default="all")
    extract.add_argument("--workers", type=int, default=4)
    score = commands.add_parser("score")
    score.add_argument("features", type=pathlib.Path)
    score.add_argument("--split", choices=("dev", "test"), required=True)
    args = parser.parse_args()

    split = json.loads((HERE / "split.json").read_text(encoding="utf-8"))
    if args.command == "extract":
        chosen = [
            str(args.dataset / "cases" / name)
            for name, part in split.items()
            if args.split == "all" or part.startswith(args.split)
        ]
        folders = [f for f in chosen if len(list(pathlib.Path(f).glob("*"))) == 14]
        print(f"{len(folders)} of {len(chosen)} incidents are complete")
        with concurrent.futures.ProcessPoolExecutor(args.workers) as pool:
            cases = list(pool.map(extract_case, folders))
        args.output.write_text(json.dumps(cases), encoding="utf-8")
        return
    cases = json.loads(args.features.read_text(encoding="utf-8"))
    groups = collections.defaultdict(list)
    for case in cases:
        groups[split[case["case"]]].append(case)
    for part in sorted(groups):
        if part.startswith(args.split):
            report(part, groups[part])


if __name__ == "__main__":
    main()

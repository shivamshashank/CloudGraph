"""Write one readable page per incident, with every LLM call of every method.

    write_traces.py --data D --out R

Reads what run_experiment.py saved in R and writes R/traces: what each method was
shown, every request and answer in full, the diagnoses, and whether they were right.
It calls no model and changes no result.

Text that several requests share, such as the evidence, is written once and linked.
Nothing is left out: every page is read back, and the requests and answers in it must
equal the logged ones.
"""

import argparse
import collections
import itertools
import json
import re
from pathlib import Path
from typing import Iterator

import _bootstrap  # noqa: F401  pylint: disable=unused-import

from app.research.llm_gateway import read_lines
from app.research.scoring import score_diagnosis, true_faults

METHODS = {
    "none": "Five agents and a main agent. They see only what users noticed.",
    "raw": "Five agents and a main agent. They see everything recorded, not ranked.",
    "search": "Five agents and a main agent. They see the lines that best match what "
    "users noticed and changed most.",
    "hybrid": "Five agents and a main agent. Ranked like search, and the service graph "
    "also counts.",
    "single": "One LLM. It sees the same lines as hybrid.",
}
# Shorter repeated text is easier to read in place than behind a link.
_WORTH_SHARING = 150
_FENCE = re.compile(r"(`{3,})\w*")
_LINK = re.compile(r"\[(T\d+)\]\(#t\d+\).*")
_CALL = re.compile(r"#### Call \d+: .+")


def role_of(call: dict) -> str:
    """Which part of the system made a call."""
    system, prompt = (m["content"] for m in call["request"]["messages"])
    if "atomic factual claims" in prompt:
        return "claim extractor"
    if "specialist" in system:
        return system.split("You are a ")[1].split(" specialist")[0] + " agent"
    return "single LLM" if call["condition"] == "single" else "main agent"


def _answer_of(call: dict) -> str:
    return (call["answer"] or {}).get("content") or ""


def _settings_of(call: dict) -> str:
    settings = {k: v for k, v in call["request"].items() if k != "messages"}
    return json.dumps(settings, indent=2, sort_keys=True)


def _fenced(text: str, kind: str = "text") -> list[str]:
    """Text in a code block, whatever backticks it has itself."""
    longest = max(map(len, re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return [fence + kind, text, fence, ""]


def _cell(value: object) -> str:
    return " ".join(str(value).replace("|", "/").split())


def _table(head: list[str], rows: list[list[object]]) -> list[str]:
    lines = [head, ["---"] * len(head), *rows]
    return ["| " + " | ".join(map(_cell, line)) + " |" for line in lines] + [""]


def shared_texts(calls: list[dict]) -> dict[str, str]:
    """The long parts that more than one request has: text -> its name."""
    seen = collections.Counter(
        part
        for call in calls
        for message in call["request"]["messages"]
        for part in message["content"].split("\n\n")
    )
    long = [t for t, times in seen.items() if times > 1 and len(t) > _WORTH_SHARING]
    return {text: f"T{number}" for number, text in enumerate(long, start=1)}


# --- One call ------------------------------------------------------------------


def _message(text: str, shared: dict[str, str]) -> list[str]:
    """A message, with a link in place of each shared part."""
    lines: list[str] = []
    own: list[str] = []

    def write_own() -> None:
        if own:
            lines.extend(_fenced("\n\n".join(own)))
            own.clear()

    for part in text.split("\n\n"):
        if part in shared:
            write_own()
            name, first = shared[part], part.split("\n")[0][:60]
            first = re.sub(r"[`\[\]<>*_]", " ", first)
            lines += [f"[{name}](#{name.lower()}): {first} ...", ""]
        else:
            own.append(part)
    write_own()
    return lines


def _call_lines(
    number: int, call: dict, shared: dict[str, str], settings: dict[str, str]
) -> list[str]:
    usage = call["usage"] or {}
    lines = [
        f"#### Call {number}: {role_of(call)}",
        "",
        f"{call['time']}, {call['seconds']} s, "
        f"{usage.get('prompt_tokens', 0)} tokens in "
        f"({usage.get('prompt_cache_hit_tokens') or 0} cached), "
        f"{usage.get('completion_tokens', 0)} out, ${call['cost']:.5f}, "
        f"status {call['status']}, finish reason {call['finish_reason']}, "
        f"settings {settings[_settings_of(call)]}",
        "",
    ]
    for message in call["request"]["messages"]:
        lines += [f"**Request, {message['role']} message**", ""]
        lines += _message(message["content"], shared)
    lines += ["**Answer**", ""]
    if _answer_of(call):
        return lines + _fenced(_answer_of(call), "json")
    return lines + [f"No answer: {_cell(call['error'])}", ""]


def _pieces(page_text: str) -> Iterator[tuple[str, str]]:
    """The lines and code blocks of a page: ("line" or "block", text)."""
    lines, place = page_text.split("\n"), 0
    while place < len(lines):
        fence = _FENCE.fullmatch(lines[place])
        if fence:
            end = lines.index(fence[1], place + 1)
            yield "block", "\n".join(lines[place + 1 : end])
            place = end
        else:
            yield "line", lines[place]
        place += 1


def _request(call: dict, named: dict[str, str]) -> dict:
    messages = []
    for message in call["messages"]:
        parts = [named[name] if name else own for name, own in message["parts"]]
        messages.append({"role": message["role"], "content": "\n\n".join(parts)})
    return {**json.loads(named[call["settings"]]), "messages": messages}


def read_calls(page_text: str) -> list[tuple[dict, str]]:
    """Every request and answer, read back from a page."""
    named: dict[str, str] = {}  # the shared texts and the settings
    calls: list[dict] = []
    part = ""

    def read_block(text: str) -> None:
        if part == "request":
            calls[-1]["messages"][-1]["parts"].append((None, text))
        elif part == "answer":
            calls[-1]["answer"] = text
        elif part:
            named[part] = text

    for kind, text in _pieces(page_text):
        if kind == "block":
            read_block(text)
        elif _CALL.fullmatch(text):
            calls.append({"messages": [], "answer": "", "settings": ""})
        elif re.fullmatch(r"#### [ST]\d+", text):
            part = text[5:]
        elif text.startswith("**Request, "):
            part = "request"
            calls[-1]["messages"].append({"role": text.split()[1], "parts": []})
        elif text == "**Answer**":
            part = "answer"
        elif part == "request" and _LINK.fullmatch(text):
            name = text[1 : text.index("]")]
            calls[-1]["messages"][-1]["parts"].append((name, None))
        elif calls and ", settings S" in text:
            calls[-1]["settings"] = text.rsplit(" ", 1)[1]
    return [(_request(call, named), call["answer"]) for call in calls]


# --- One method ----------------------------------------------------------------


def _said(diagnosis: dict) -> str:
    return ", ".join(
        f"{cause['service']} ({cause['fault_type']})"
        for cause in diagnosis["root_causes"]
    )


def _truth(answer: dict) -> str:
    return ", ".join(f"{s} ({k})" for s, k in sorted(true_faults(answer)))


def _is_final(call: dict) -> bool:
    return role_of(call) in ("main agent", "single LLM")


def _is_used(call: dict, tried: dict) -> bool:
    """Whether this answer became the diagnosis of a try."""
    try:
        return json.loads(_answer_of(call))["cause"] == tried["cause"]
    except (ValueError, KeyError, TypeError):
        return False


# pylint: disable-next=too-many-locals
def in_order(
    calls: list[dict], run: dict, failures: list[dict]
) -> list[tuple[str, list[dict]]]:
    """The calls of one run under a heading each: failed attempts, tries, claims."""
    parts, start = [], ""
    for failure in failures:
        failed = [c for c in calls if start <= c["time"] <= failure["time"]]
        parts.append(("Failed attempt, done again", failed))
        start = failure["time"]
    left = [call for call in calls if call["time"] > start]
    tries: list[list[dict]] = [[]]
    for call in left:
        if role_of(call) == "claim extractor":
            continue
        tries[-1].append(call)
        waiting = run["diagnoses"][len(tries) - 1 :]
        if _is_final(call) and waiting and _is_used(call, waiting[0]):
            tries.append([])
    for number, tried in enumerate(tries, start=1):
        again = " (the first answer could not be used, so it was asked again)"
        if tried:
            repeated = sum(map(_is_final, tried)) > 1
            parts.append((f"Try {number}{again if repeated else ''}", tried))
    claims = [call for call in left if role_of(call) == "claim extractor"]
    if claims:
        parts.append(("Claims taken from the diagnoses, one call per try", claims))
    return parts


def _checks(run: dict, answer: dict) -> list[str]:
    rows: list[list[object]] = []
    for number, tried in enumerate(run["diagnoses"], start=1):
        scores = score_diagnosis(tried["diagnosis"], answer)
        right = ("right_service", "right_fault_type")
        yes = ["yes" if scores[name] else "no" for name in right]
        path = ", ".join(
            f"{step['from']} to {step['to']}"
            for step in tried["diagnosis"]["propagation"]
        )
        rows.append(
            [number, _said(tried["diagnosis"]), _truth(answer), *yes, path or "none"]
        )
    head = ["Try", "Said", "True", "Right service", "Right fault type", "Path it gave"]
    name = run["condition"]
    lines = [f"### {name}: scores", "", *_table(head, rows)]
    lines += [f"### {name}: claims of the first try, checked", ""]
    if not run["claims"]:
        return lines + ["No claims were found in it.", ""]
    return lines + _table(
        ["Verdict", "Claim", "Why", "In how many of the other tries"],
        [
            [c["verdict"], c["text"], c["reason"], f"{c['recurrence_rate']:.0%}"]
            for c in run["claims"]
        ],
    )


# --- One incident --------------------------------------------------------------


def _summary(
    runs: list[dict], calls: list[dict], scenario: dict, answer: dict
) -> list[str]:
    rows: list[list[object]] = []
    for run in runs:
        mine = [call for call in calls if call["condition"] == run["condition"]]
        usage = [call["usage"] or {} for call in mine]
        scores = [score_diagnosis(d["diagnosis"], answer) for d in run["diagnoses"]]
        rows.append(
            [
                f"[{run['condition']}](#{run['condition']})",
                "; ".join(_said(d["diagnosis"]) for d in run["diagnoses"]),
                f"{sum(s['right_service'] for s in scores):.0f} of {len(scores)}",
                f"{sum(s['right_fault_type'] for s in scores):.0f} of {len(scores)}",
                len(mine),
                sum(u.get("prompt_tokens") or 0 for u in usage),
                sum(u.get("completion_tokens") or 0 for u in usage),
                f"${sum(call['cost'] for call in mine):.4f}",
            ]
        )
    head = ["Method", "Said (one answer per try)", "Right service"]
    head += ["Right service and fault", "Calls", "Tokens in", "Tokens out", "Cost"]
    total = sum(call["cost"] for call in calls)
    return [
        f"- System: {answer['system']}",
        f"- What users noticed: {_cell(scenario['query'])}",
        f"- True cause: {_truth(answer)}",
        f"- {len(calls)} LLM calls for ${total:.4f}",
        "",
        *_table(head, rows),
    ]


def _evidence(
    runs: list[dict], shared: dict[str, str], scenario: dict, answer: dict
) -> list[str]:
    guilty = {service for service, _ in true_faults(answer)}
    about = [
        item["text"]
        for item in scenario["evidence"]
        if {item["service"], item.get("callee")} & guilty
    ]
    rows: list[list[object]] = []
    extra: list[str] = []
    for run in runs:
        name = shared.get("Evidence:\n" + "\n".join(run["evidence"]))
        link = f"[{name}](#{name.lower()})" if name else "none"
        if run["evidence"] and not name:
            link = "below"
            extra += [f"Lines of {run['condition']}:", ""]
            extra += _fenced("\n".join(run["evidence"]))
        hits = sum(line.startswith(tuple(about)) for line in run["evidence"])
        rows.append(
            [
                run["condition"],
                METHODS[run["condition"]],
                len(run["evidence"]),
                hits,
                link,
            ]
        )
    head = ["Method", "What it is", "Lines shown", "Lines about the true cause"]
    lines = ["## What each method was shown", ""]
    lines += [f"{len(scenario['evidence'])} lines were recorded.", ""]
    return lines + _table([*head, "The lines"], rows) + extra


def _graph(scenario: dict, answer: dict) -> list[str]:
    lines = ["## The service graph", ""]
    lines += ["Search ignores these calls between services. Hybrid uses them.", ""]
    lines += ["<details>"]
    lines += [f"<summary>All {len(scenario['calls'])} calls</summary>", ""]
    lines += _table(
        ["Caller", "Called", "Requests before", "Requests after"],
        [
            [c["caller"], c["callee"], c["requests_before"], c["requests_after"]]
            for c in scenario["calls"]
        ],
    )
    lines += ["</details>", ""]
    if answer["service_edges"]:
        lines += ["How the fault really spread, from the dataset:", ""]
        lines += ["```mermaid", "graph LR"]
        names = sorted({name for edge in answer["service_edges"] for name in edge})
        lines += [f'  n{number}["{name}"]' for number, name in enumerate(names)]
        lines += [
            f"  n{names.index(first)} --> n{names.index(second)}"
            for first, second in answer["service_edges"]
        ]
        lines += ["```", ""]
    return lines


# pylint: disable-next=too-many-locals
def page(
    runs: list[dict],
    calls: list[dict],
    failures: list[dict],
    scenario: dict,
    answer: dict,
) -> str:
    """The trace of one incident, all methods."""
    shared = shared_texts(calls)
    settings = {
        text: f"S{number}"
        for number, text in enumerate(dict.fromkeys(map(_settings_of, calls)), start=1)
    }
    lines = [f"# {scenario['id']}", ""]
    lines += _summary(runs, calls, scenario, answer)
    lines += ["Every request and answer is below, in order. Text that several requests"]
    lines += ["share is written once, under [Shared texts](#shared-texts).", ""]
    lines += _evidence(runs, shared, scenario, answer) + _graph(scenario, answer)
    numbers = itertools.count(1)
    for run in runs:
        name = run["condition"]
        lines += [f"## {name}", "", METHODS[name], "", *_checks(run, answer)]
        failed = [failure for failure in failures if failure["condition"] == name]
        for failure in failed:
            lines += [f"An attempt failed: {_cell(failure['problem'])}", ""]
        mine = [call for call in calls if call["condition"] == name]
        for heading, group in in_order(mine, run, failed):
            lines += [f"### {name}: {heading}", ""]
            for call in group:
                lines += _call_lines(next(numbers), call, shared, settings)
    lines += ["## Shared texts", ""]
    for text, name in shared.items():
        lines += [f"#### {name}", "", *_fenced(text)]
    lines += ["## Settings of the calls", ""]
    for text, name in settings.items():
        lines += [f"#### {name}", "", *_fenced(text, "json")]
    seen = sorted({f"{call['model']} ({call['fingerprint']})" for call in calls})
    lines += ["The provider said it answered with: " + ", ".join(seen) + "."]
    return "\n".join(lines) + "\n"


def check_page(text: str, calls: list[dict]) -> None:
    """Refuse a page that does not hold every request and answer in full."""

    def key(request: dict, answer: str) -> str:
        return json.dumps([request, answer], sort_keys=True)

    logged = sorted(key(call["request"], _answer_of(call)) for call in calls)
    if sorted(key(*call) for call in read_calls(text)) != logged:
        raise ValueError(f"the trace {text.splitlines()[0]} differs from the log")


def index_page(rows: list[tuple[str, list[dict], dict]]) -> str:
    """One row per incident."""
    present = {run["condition"] for _, runs, _ in rows for run in runs}
    methods = [name for name in METHODS if name in present]
    lines = ["# Traces", "", "How many tries named the right service, per method.", ""]
    table: list[list[object]] = []
    for name, runs, answer in rows:
        right = dict.fromkeys(methods, "")
        for run in runs:
            scores = [score_diagnosis(d["diagnosis"], answer) for d in run["diagnoses"]]
            hits = sum(score["right_service"] for score in scores)
            right[run["condition"]] = f"{hits:.0f} of {len(scores)}"
        truth = sorted(true_faults(answer))
        table.append(
            [
                f"[{name}]({name}.md)",
                answer["system"],
                ", ".join(service for service, _ in truth),
                ", ".join(kind for _, kind in truth),
                *right.values(),
            ]
        )
    head = ["Incident", "System", "True cause", "Fault type", *methods]
    return "\n".join(lines + _table(head, table))


def _by_incident(path: Path) -> dict[str, list[dict]]:
    records = collections.defaultdict(list)
    for record in read_lines(path):
        records[record["incident"]].append(record)
    return records


def main() -> None:
    """Write a page per incident and an index."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    answers = json.loads((args.data / "answers.json").read_text(encoding="utf-8"))
    saved = {
        name: _by_incident(args.out / f"{name}.jsonl")
        for name in ("runs", "calls", "failures")
    }
    folder = args.out / "traces"
    folder.mkdir(exist_ok=True)
    rows = []
    for name, runs in saved["runs"].items():
        runs.sort(key=lambda run: list(METHODS).index(run["condition"]))
        scenario = json.loads((args.data / "scenarios" / f"{name}.json").read_text())
        # Calls of a method that has no result yet are left for the next time.
        finished = {run["condition"] for run in runs}
        calls = [c for c in saved["calls"][name] if c["condition"] in finished]
        text = page(runs, calls, saved["failures"][name], scenario, answers[name])
        check_page(text, calls)
        (folder / f"{name}.md").write_text(text, encoding="utf-8", newline="\n")
        rows.append((name, runs, answers[name]))
    (folder / "README.md").write_text(index_page(rows), encoding="utf-8")
    print(f"{len(rows)} traces in {folder}")


if __name__ == "__main__":
    main()

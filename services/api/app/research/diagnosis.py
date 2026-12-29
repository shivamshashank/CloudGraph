"""The diagnosis task for whole-system incidents: what is asked, and the answer.

The five agents and the single-LLM baseline get their task from here, so they
are asked exactly the same thing. Nothing here can see the known answer.
"""

import re
from typing import Any, Iterable

# What the agents may answer. The list is the same for every incident and covers
# every kind of fault in the dataset, so it says nothing about any one of them.
FAULT_TYPES = {
    "service_down": "the service stopped, crashed or was restarted",
    "cpu_stress": "the service ran short of CPU",
    "memory_stress": "the service ran short of memory",
    "network_delay": "network traffic of the service was slow or limited",
    "network_loss": "network packets of the service were lost or damaged",
    "network_cut": "the service could not reach, or be reached by, others",
    "request_abort": "requests to or from the service were cut off",
    "request_delay": "requests to or from the service were held back",
    "request_altered": "requests or replies had a wrong path, method, body or status",
    "code_error": "the service's own code threw errors or returned wrong values",
    "code_slow": "the service's own code was slow",
}
# The dataset's name for a fault -> the answer that counts as right. For scoring.
FAULT_KINDS = {
    "PodFailure": "service_down",
    "PodKill": "service_down",
    "ContainerKill": "service_down",
    "CPUStress": "cpu_stress",
    "MemoryStress": "memory_stress",
    "JVMMemoryStress": "memory_stress",
    "NetworkDelay": "network_delay",
    "NetworkBandwidth": "network_delay",
    "NetworkLoss": "network_loss",
    "NetworkCorrupt": "network_loss",
    "NetworkPartition": "network_cut",
    "DNSError": "network_cut",
    "HTTPRequestAbort": "request_abort",
    "HTTPResponseAbort": "request_abort",
    "HTTPRequestDelay": "request_delay",
    "HTTPResponseDelay": "request_delay",
    "HTTPRequestReplaceMethod": "request_altered",
    "HTTPRequestReplacePath": "request_altered",
    "HTTPResponseReplaceBody": "request_altered",
    "HTTPResponseReplaceCode": "request_altered",
    "JVMException": "code_error",
    "JVMReturn": "code_error",
    "JVMLatency": "code_slow",
}

ANSWER_FIELDS = ("title", "summary", "cause", "root_causes", "propagation")

_CALL = re.compile(r"^call \[(?P<caller>[^\]]+?) -> (?P<callee>[^\]]+?)\]")


class InvalidDiagnosis(ValueError):
    """The answer does not have the form that was asked for."""


def briefing(scenario: dict[str, Any]) -> str:
    """What every condition is told: the symptom, the time and the services."""
    return (
        f"What users noticed: {scenario['query']}\n"
        f"It started at about {scenario['started_at']} and the investigation began "
        f"at {scenario['investigated_at']} (Unix seconds).\n"
        "The service users complained about shows the symptom. The cause may be "
        "there or in any other service.\n"
        "How to read the evidence: a 'call [A -> B]' line was measured by A, the "
        "caller. A 'metric B_...' line was measured in B itself. If A's calls to B "
        "got slow or failed while B's own readings, or B's calls from other "
        "services, stayed normal, the fault may be at A or between the two, and "
        "not at B. 'No CPU or memory readings after' a time means that the service was "
        "gone from then on. A service that still has such readings was running, though "
        "it may have restarted.\n"
        f"Services in the system: {', '.join(scenario['services'])}."
    )


def answer_format() -> str:
    """The answer that is asked for."""
    kinds = "\n".join(f"  - {name}: {text}" for name, text in FAULT_TYPES.items())
    return (
        "Work out which service caused the incident, what kind of fault it had, "
        "and how the problem spread from there to the users.\n"
        "Your response MUST be a JSON object with fields:\n"
        "- 'title': a short title.\n"
        "- 'summary': what happened, in two or three sentences.\n"
        "- 'cause': the root cause and the evidence for it. Copy service names and "
        "numbers exactly.\n"
        "- 'root_causes': a list, most likely first, of objects with 'service' (a "
        "name from the list of services) and 'fault_type' (one of the types "
        "below). Give more than one only if separate faults happened.\n"
        "- 'propagation': a list of objects with 'from' and 'to', one for each "
        "step in which a problem in one service affected the next. Empty if it "
        "did not spread.\n"
        f"Fault types:\n{kinds}\n"
    )


def evidence_lines(results: Iterable[dict[str, Any]] | None) -> list[str]:
    """Retrieved items as plain lines, without repeats.

    Scores, node labels and paths are left out: they would show the model which
    retrieval method was used, and only some methods have them.
    """
    lines: dict[str, None] = {}
    for item in results or []:
        properties = item.get("properties") or {}
        text = item.get("text") or properties.get("message")
        if not text:
            continue
        time = (item.get("metadata") or {}).get("timestamp")
        time = time or properties.get("timestamp")
        if text.startswith("log ") and time:
            text = f"{text} (at {int(time)})"
        lines[text] = None
    return list(lines)


def service_links(lines: Iterable[str]) -> list[str]:
    """The service links named in the evidence, for the topology agent.

    Taken from this condition's own evidence. Handing over the whole map would
    give every condition the graph and hide what the graph is worth.
    """
    links = [_CALL.match(line) for line in lines]
    return sorted(
        {f"{link['caller']} calls {link['callee']}" for link in links if link}
    )


def build_incident(
    scenario: dict[str, Any], results: Iterable[dict[str, Any]] | None
) -> dict[str, Any]:
    """The task as sent to the agents."""
    lines = evidence_lines(results)
    return {
        "briefing": briefing(scenario),
        "evidence": lines,
        "service_links": service_links(lines),
        "answer_format": answer_format(),
        "answer_fields": list(ANSWER_FIELDS),
    }


def _entries(answer: dict[str, Any], field: str, keys: tuple[str, str]) -> list[dict]:
    """A list of objects with these two text values, or InvalidDiagnosis."""
    entries = answer.get(field)
    if not isinstance(entries, list):
        raise InvalidDiagnosis(f"'{field}' is not a list")
    found = []
    for entry in entries:
        values = [entry.get(key) for key in keys] if isinstance(entry, dict) else []
        if not values or not all(isinstance(v, str) and v.strip() for v in values):
            raise InvalidDiagnosis(
                f"'{field}' has an entry without {' and '.join(keys)}"
            )
        found.append({key: value.strip() for key, value in zip(keys, values)})
    return found


def read_diagnosis(answer: dict[str, Any], services: Iterable[str]) -> dict[str, Any]:
    """The diagnosis in a form that can be scored.

    An answer of the wrong form raises, so the call can be repeated. A name that
    is not a service, or an unknown fault type, is a wrong answer and not a
    technical failure: it is kept as written and listed in "unknown_names".
    """
    causes = _entries(answer, "root_causes", ("service", "fault_type"))
    if not causes:
        raise InvalidDiagnosis("'root_causes' is empty")
    steps = _entries(answer, "propagation", ("from", "to"))
    names = {cause["service"] for cause in causes}
    names |= {name for step in steps for name in step.values()}
    unknown = names - set(services)
    unknown |= {cause["fault_type"] for cause in causes} - FAULT_TYPES.keys()
    return {
        "root_causes": causes,
        "propagation": steps,
        "unknown_names": sorted(unknown),
    }

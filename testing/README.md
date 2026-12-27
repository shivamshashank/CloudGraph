# Testing

| Folder | Question it answers | Needs |
|---|---|---|
| `intensive/` | Does the live app find real, broken pods? | A cluster and an LLM key |
| `verify/` | Do the saved results follow from the saved LLM calls? | Docker and `experiment/data` |

The unit tests are in `services/api/tests` and next to the Go code. The experiment has its own
runner, see [experiment/README.md](../experiment/README.md).

## On a cluster

The full walk from an empty server to a diagnosis is in the
[runbook](END_TO_END_RUNBOOK.md). In short, with the app running:

```bash
testing/intensive/00_check_prereqs.sh       # cluster, API and LLM provider reachable?
testing/intensive/01_apply_incidents.sh     # start five broken pods (--list shows them)
testing/intensive/02_verify_incidents.sh    # does CloudGraph see them?
testing/intensive/03_teardown_incidents.sh  # remove them
```

## The saved results

```bash
testing/verify/run_verification.sh
```

It takes the raw log of every results folder, calculates all scores and writes all traces again,
and compares them with the files in the repository. It calls no LLM and takes about two minutes.
A difference means that a published number no longer follows from the logs.

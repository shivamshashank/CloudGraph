<div align="center">

# 🚀 CloudGraph

### Do service graphs help LLM agents find the root cause of a cloud failure?

CloudGraph collects the metrics, logs, calls and deployments of a Kubernetes system in a
graph. Five specialist LLM agents and one main agent use it to diagnose an incident. Every
claim they make is then checked against the recorded evidence.

<br />

[![CI](https://img.shields.io/github/actions/workflow/status/shivamshashank/CloudGraph/ci.yml?branch=main&label=CI&logo=githubactions&style=flat-square)](https://github.com/shivamshashank/CloudGraph/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/actions/workflow/status/shivamshashank/CloudGraph/release.yml?branch=main&label=Release&logo=githubactions&style=flat-square)](https://github.com/shivamshashank/CloudGraph/actions/workflows/release.yml)
[![Codecov](https://img.shields.io/codecov/c/github/shivamshashank/CloudGraph?logo=codecov&style=flat-square)](https://codecov.io/gh/shivamshashank/CloudGraph)
[![GitHub release](https://img.shields.io/github/v/release/shivamshashank/CloudGraph?style=flat-square)](https://github.com/shivamshashank/CloudGraph/releases)
[![GitHub stars](https://img.shields.io/github/stars/shivamshashank/CloudGraph?style=flat-square)](https://github.com/shivamshashank/CloudGraph/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/shivamshashank/CloudGraph?style=flat-square)](https://github.com/shivamshashank/CloudGraph/network/members)
[![License](https://img.shields.io/github/license/shivamshashank/CloudGraph?style=flat-square)](LICENSE)

<br />

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Go](https://img.shields.io/badge/Go-00ADD8?style=for-the-badge&logo=go&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)
![Helm](https://img.shields.io/badge/Helm-0F1689?style=for-the-badge&logo=helm&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Neo4j](https://img.shields.io/badge/Neo4j-4581C3?style=for-the-badge&logo=neo4j&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-DC244C?style=for-the-badge)
![Prometheus](https://img.shields.io/badge/Prometheus-E6522C?style=for-the-badge&logo=prometheus&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-F46800?style=for-the-badge&logo=grafana&logoColor=white)
![OpenTelemetry](https://img.shields.io/badge/OpenTelemetry-000000?style=for-the-badge&logo=opentelemetry&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)

<br />

</div>

---

## The question

LLMs write convincing explanations of failures, and some of them are wrong. This project
asks two things:

1. Does evidence found through the service graph help the agents name the right root cause?
2. Can their claims be checked automatically, and does that tell right diagnoses from wrong ones?

## The experiment

There is one experiment, on public incidents with known causes from
[OpenRCA 2.0](https://huggingface.co/datasets/anon-ops/ops-lite). The agents are told what
users noticed, never which service is at fault. Every incident is diagnosed with all five
methods, three times each.

| Method | What the LLM gets | LLM calls per incident |
|---|---|---|
| None | Only the symptom | 6 |
| Raw | All recorded evidence | 21 |
| Search | 40 lines, picked by meaning and size of change | 21 |
| Hybrid | 40 lines picked in the same way, joined to the symptom through the graph | 21 |
| One LLM | The hybrid evidence, with one LLM instead of six agents | 6 |

A script compares each answer with the dataset's answer key. No LLM does the scoring.

```mermaid
flowchart LR
    A["Public incident<br/>metrics, logs, calls"] --> B[("Neo4j graph<br/>Qdrant vectors")]
    B --> C["Evidence<br/>one of five methods"]
    C --> D["Five specialist agents"]
    D --> E["Main agent<br/>one diagnosis"]
    E --> F["Compared with<br/>the known cause"]
    E --> G["Claims checked<br/>against the records"]
```

### Status and results

**The study of 120 incidents is running, so there is no final result yet.** It grows in six
phases, from 3 incidents to 120. [The result so far](experiment/results/README.md) is a preview.
The final table will be here, whichever way it goes.

Practice on 27 other incidents is finished. It was used to find and fix problems, and the
code changed along the way, so its numbers are not a result. They are described in
[experiment/README.md](experiment/README.md#what-happened-before-the-study).

| Read | For |
|---|---|
| [experiment/README.md](experiment/README.md) | Data, methods, scores and how to run it |
| [experiment/checklist.md](experiment/checklist.md) | What is done and what comes next |
| [Full traces from practice](https://github.com/shivamshashank/CloudGraph/tree/practice-rounds/experiment/practice/round-08-flash/traces/README.md) | Every LLM request and answer of an incident |

### Earlier versions

Versions before December 2026 used RCAEval, with 18 and in a second study 36 incidents,
and found no benefit from the graph. That setup had errors: the faulty service was given away, the graph held almost no
links, and the claim check did not read the claim. The old code and results are under the Git
tag `before-single-experiment` and on Zenodo
([10.5281/zenodo.22142635](https://doi.org/10.5281/zenodo.22142635)).

---

## Repeat it

You need Docker, and the dataset converted as described in
[experiment/README.md](experiment/README.md). A free rehearsal with a stand-in LLM:

```bash
experiment/run.sh rehearsal incidents.txt 1 --first 3 --stand-in
```

Check that all saved scores and traces follow from the saved LLM calls, without calling an LLM:

```bash
testing/verify/run_verification.sh
```

An LLM gives different answers each time, so a new run will not match word for word.

---

## Use it on a cluster

```bash
git clone https://github.com/shivamshashank/CloudGraph.git
cd CloudGraph
go build -o cloudgraph ./cmd/cloudgraph
sudo ./cloudgraph deploy
```

Then open the UI, choose an LLM provider under LLM Settings, and run a diagnosis.

**The API has no login.** Anyone who can reach it can read the cluster data, start paid LLM
calls and reset the graph. Keep it on a private network, or behind something that asks for a
login. Browsers are only allowed in from the UI itself. To allow another website, set
`CLOUDGRAPH_ALLOWED_ORIGINS` on the API.

- [Quickstart](docs/guides/QUICKSTART.md)
- [Installation](docs/guides/INSTALLATION.md)
- [Tour of the UI](docs/guides/UI_WALKTHROUGH.md)

## How it works

| Part | Job |
|---|---|
| **Neo4j** | Services, the calls between them, pods, logs, metrics and incidents |
| **Qdrant** | Finds evidence with a similar meaning (`all-MiniLM-L6-v2`, 384 numbers per text) |
| **Investigation engine** | Five specialists: monitoring, log, deployment, topology and security |
| **Agent orchestrator** | The main agent, which joins the findings into one diagnosis |
| **Claim check (GPCS)** | Compares each claim with the records: supported, contradicted or not enough evidence |
| **Self-consistency** | Asks three times and checks whether the claim comes back |

The specialists work side by side and do not talk to each other. More in
[Project explained](docs/PROJECT_EXPLAINED.md), [Mechanisms](docs/MECHANISMS.md) and the
[documentation index](docs/README.md).

## Repository

```text
experiment/              The experiment: the 120 incidents, runner and results
services/api/            FastAPI: ingestion, retrieval, claim checks, experiment code
services/investigation-engine/   The five specialist agents
services/agent-orchestrator/     The main agent
services/ui/             Web pages, plain HTML and JavaScript
cmd/cloudgraph/          Go command line tool
deployments/helm/        Helm chart
docs/  research/         Explanations, design and place in the literature
testing/                 Cluster runbook and the verification script
```

## Tests

```bash
cd services/api && .venv/bin/python -m pytest tests/ -q -n auto
```

```bash
go build ./... && go test ./...
```

CI runs both, with linters and a search for secrets.

## Known limits

- **Of the experiment:** one LLM, three demo systems, and an answer key partly built from the
  same call data the agents see. The incidents have more rare faults than real life.
- **Of the claim check:** it never confirms a root cause, because records show what changed and
  not why. In practice about 3 in 4 claims could not be checked.
- **Of the live app:** the confidence shown for a diagnosis comes from hand-set weights and is
  not a probability. The app has not been measured on real clusters.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) and
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## License and citation

MIT, see [LICENSE](LICENSE). The Zenodo record holds the **earlier** version's data. The new
study will be added as a new version of it.

```bibtex
@misc{cloudgraphdata,
  author    = {Shashank, Shivam},
  title     = {CloudGraph: Evaluation Dataset for Graph-Grounded Verification
               of LLM-Generated Root Cause Analysis in Kubernetes},
  year      = {2026},
  publisher = {Zenodo},
  version   = {v1},
  doi       = {10.5281/zenodo.22142635}
}
```

## 👤 Author

**Shivam Shashank** — MSc dissertation, University of Birmingham.
Supervisor: Dr Vincent Rahli.

- 🌐 Portfolio: [shivam-shashank.me](https://www.shivam-shashank.me/)
- 💼 LinkedIn:
  [shivam-shashank-2b5766217](https://www.linkedin.com/in/shivam-shashank-2b5766217/)
- 📧 Email: [shivamkumar872000@gmail.com](mailto:shivamkumar872000@gmail.com)
- 🐙 GitHub: [shivamshashank](https://github.com/shivamshashank)

---

<div align="center">

### ⭐ If CloudGraph helps you, please star the repository

</div>

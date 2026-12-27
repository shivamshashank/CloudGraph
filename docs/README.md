# Documentation

Start with [Project explained](PROJECT_EXPLAINED.md). The experiment, its data and its results
are described where they are kept, in [`experiment/`](../experiment/README.md).

## How it works

| Page | Describes |
|---|---|
| [Project explained](PROJECT_EXPLAINED.md) | The problem, the idea and the test, in plain words |
| [Mechanisms](MECHANISMS.md) | How evidence is picked, how the agents answer, how claims are checked |
| [Formulas](FORMULAS.md) | Every formula, with an example |
| [GPCS design](design/GPCS_DESIGN.md) | The rules of the claim check, and how well it does on known claims |
| [GCP design](design/GCP_DESIGN.md) | The confidence shown in the live app. Not part of the experiment |

## The live app

| Page | Describes |
|---|---|
| [Quickstart](guides/QUICKSTART.md) | Deploy in a few minutes |
| [Installation](guides/INSTALLATION.md) | Requirements, configuration and problems |
| [Tour of the UI](guides/UI_WALKTHROUGH.md) | Every page, with screenshots |
| [System overview](architecture/system-overview.md) | From installation to diagnosis |
| [Cluster discovery](CLUSTER_DISCOVERY_ARCHITECTURE.md) | What goes into Neo4j and what into Qdrant |

## The app and the experiment are not the same

The app reads a real Kubernetes cluster. The experiment loads recorded public incidents, so that
the true cause is known. They share the agents, both databases and the claim check. They differ
in how evidence is picked, and only the experiment is measured.

## Figures

All are in `architecture/figures/`.

| Figure | Shows |
|---|---|
| [current-architecture.svg](architecture/figures/current-architecture.svg) | The experiment, step by step |
| [01-overall-architecture.svg](architecture/figures/01-overall-architecture.svg) | The live app and its data sources |
| [02-service-dependency-graph.svg](architecture/figures/02-service-dependency-graph.svg) | An example of a service graph |
| [03-knowledge-graph-pipeline.svg](architecture/figures/03-knowledge-graph-pipeline.svg) | From telemetry to the graph |
| [04-multi-agent-workflow.svg](architecture/figures/04-multi-agent-workflow.svg) | Five specialists and the main agent |
| [05-graphrag-pipeline.svg](architecture/figures/05-graphrag-pipeline.svg) | Search through the graph in the live app |
| [knowledge-graph-schema.png](architecture/figures/knowledge-graph-schema.png) | Kinds of nodes and links |

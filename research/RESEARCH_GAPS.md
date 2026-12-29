# Where this work sits in the literature

Written from the project's reading so far. Check every reference again before it goes into the paper.

| Area | What exists | What is open | What this project does |
|---|---|---|---|
| **Root cause analysis with LLMs** | Public sets of incidents such as RCAEval and OpenRCA. Agents that walk a service graph (Cui et al., 2025) or use graph knowledge (MetaRCA, Liang et al., 2026) | Whether the graph or just better selection of evidence helps | Compares two methods that differ only in the graph |
| **Search through graphs** | GraphRAG (Edge et al., 2024) and its successors, mostly on fixed documents | How it works on running systems, where time and change matter | Ranks by change and follows the calls that got worse |
| **Long input or search** | Models that can read everything at once | When a short selection is as good | Compares 40 lines with all lines, with cost |
| **Teams of agents** | Many designs (survey: Guo et al., 2024) | Few compare with a single LLM on the same evidence | Compares six agents with one LLM |
| **Finding invented claims** | Asking again (Wang et al., 2022; SelfCheckGPT, Manakul et al., 2023), or using an LLM as judge | Checking against measurements, without an LLM | GPCS, tested on claims whose truth is known |

## What reviewers may miss

- **A comparison with other systems on the same incidents.** This study compares methods inside one
  system. The paper must say so, and quote published numbers only where the task is the same.
- **More than one LLM.** Only DeepSeek Flash is tested.
- **Calibration.** The live app shows a confidence that was never checked.

# CloudGraph, explained

What the project is, how it works and what is being tested. For the exact rules see
[Mechanisms](MECHANISMS.md), and for the experiment see [experiment/README.md](../experiment/README.md).

## The problem

When a service in the cloud fails, the evidence is spread over many places: metrics, logs,
calls between services and the history of deployments. The service that users complain about is
often not the one that broke. An engineer has to join this up by hand, under time pressure.

An LLM can read such evidence and write an explanation in seconds. The explanation always
sounds right, and that is the danger. Someone who trusts a wrong one repairs the wrong service.

## The idea

CloudGraph stores the system as a graph: which service calls which, and what was measured and
logged where. That could help in two ways:

1. **Finding evidence.** Starting at the symptom, follow the calls that got worse, and collect
   what was recorded along the way.
2. **Checking claims.** Compare each sentence of the explanation with the records.

Both ideas sound plausible. Whether they work is what the experiment tests.

## How one diagnosis works

1. **Collect.** Services, calls, metrics and logs go into Neo4j. Their text also goes into
   Qdrant, which finds lines with a similar meaning.
2. **Pick evidence.** The method under test decides which lines the agents get.
3. **Five specialists** each read the same lines with their own focus: monitoring, logs,
   deployments, topology and security. Each writes a finding. They do not talk to each other.
4. **The main agent** reads the five findings and names a service, a kind of fault and the path
   by which it spread.
5. **Repeat.** Steps 3 and 4 are done three times, because an LLM does not always give the same
   answer.
6. **Check.** The explanation is split into single claims. One check compares each with the
   records (GPCS). The other looks whether the claim comes back in the other two tries
   (self-consistency).

## What is compared

| Comparison | What it tells us |
|---|---|
| Hybrid against raw | Is a short, joined-up selection as good as everything at once? |
| Hybrid against search | Does the graph itself add anything? The two differ in nothing else |
| Six agents against one LLM | Is the team worth its cost? |
| Everything against a simple rule | Does an LLM beat "blame the service that got worst"? |

The main score is the share of diagnoses that name a true root cause from the dataset's answer
key. The comparison of hybrid against raw was chosen as the main one before the final study.

## What keeps the test fair

- The agents get the symptom and a list of all services, never the faulty one. A test checks
  that no prompt contains the answer.
- All methods draw on the same stored evidence.
- The 120 incidents of the final study are picked by a fixed script and have never been shown to
  an LLM. Improvements are made on other incidents only.
- Code, prompts and the list are frozen before the first phase. The runner refuses to continue if
  they change.
- Every request and answer is saved, and the scores can be calculated again from them.
- The study grows in six phases, and the result is shown after each. Its size was fixed
  beforehand, and it is reported whichever way it goes.

## Where it stands

Practice on 27 incidents is done, and the final study is running. Its
[result so far](../experiment/results/README.md) is only a preview. In practice, hybrid came
close to raw at about half the cost. The graph showed no clear benefit over plain search, and
the claim checks did not tell right from wrong diagnoses. The code was still changing, so these
are hints and not results. The
[experiment page](../experiment/README.md#what-happened-before-the-study) has the numbers.

## What it cannot show

- One LLM was tested. Another may behave differently.
- The three systems are demos, not production systems.
- Part of the answer key was built from the same call data the agents can see.
- With 120 incidents, a difference of a few points can stay hidden.

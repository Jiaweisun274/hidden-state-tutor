# Moving on too soon: frontier LLM agents in a hidden-state tutoring environment

Code, raw results and analysis for the technical report [*Moving On Too Soon: Frontier LLM Agents in a Hidden-State
Tutoring Environment*](REPORT.pdf) (Jiawei Sun, Aalto University, 2026). The report's source is `report/report.html`.

**Question.** When an LLM agent acts in a partially observable environment whose observation model it has been told,
does it act on the posterior that model implies?

**Setting.** An agent tutors six simulated children in six prerequisite-linked fraction concepts over three sessions.
Each child's knowledge is hidden: the agent sees only quiz answers (right 9 times in 10 if mastered, 1 time in 4 by
guessing). The reward is the children's exam gain a week later, normalised so that no teaching scores 0 and a
full-information planner about 1.

**Finding.** Across 43 runs of five frontier agents, an observation-only PPO policy scores higher on the same children
in 39 (mean gap 0.133, 95% CI 0.093 to 0.173). The agents' main error is to move on after a single correct answer,
although the stated guess rate implies that about 30% of those answers are lucky. Giving the agents every simulator
parameter, adding tutoring advice, or removing the teaching story does not close the gap.

## Layout

| folder | contents |
|---|---|
| `src/` | the simulator (`tutor2.py`), reward normalisation, PPO policy and weights, literature policy |
| `teachers/` | PPO training (`rl_ref.py`) and the hand-written five-rule teacher (`planned_ref.py`) |
| `tasks/main/`, `variants/` | the Harbor task, and the files that differ in the *disclosed*, *hint* and *abstract* variants |
| `harness/` | scripts that run Harbor trials and collect rewards |
| `results/` | raw per-run rewards (one TSV per experiment) and `traces.json`, the replayed hidden state of every agent run |
| `analysis/` | one script per table or figure in the report |

`build_tasks.py` assembles the four self-contained Harbor task folders from one copy of the simulator.
With `--check <hackathon repo>` it confirms that every file except the READMEs is byte-identical to the code the runs used.

## Reproduce

Every number in the report that does not need new agent runs (Python 3.12+, numpy; about seven minutes):

```sh
./make_tables.sh
```

New agent runs (Docker, Harbor, a model provider key in `.env`):

```sh
python3 -m venv .venv && .venv/bin/pip install "harbor==0.25.0" numpy
cp .env.example .env
./eval.sh gemini/gemini-3.1-pro-preview 3001 3002 3003
```

The PPO reference reproduces exactly: 0.675, 0.776 and 0.848 on batches 3001 to 3003 (tested on Linux x86 and Apple
Silicon; see `results/reproducibility/`). Variants run with `TASK=disclosed harness/run_seeds.sh ...`.
Where every number comes from: [`EXPERIMENTS.md`](EXPERIMENTS.md). Where every simulator parameter comes from:
[`REFERENCES.md`](REFERENCES.md).

## Origin

The environment was built during Junction 2026 (Helsinki, 13 to 15 November 2026) for the AfterQuery "Break the
Agent" challenge and analysed afterwards. The original repository, with its full development history, is
[Jiaweisun274/junction-2026](https://github.com/Jiaweisun274/junction-2026).

## AI use

Claude (Anthropic) was used to assist with code development; without it, designing and building the environment in
48 hours would not have been possible. Claude was also used afterwards to restructure this repository, to refine the
report's text for readability, and to format it. The author directed the work and takes full responsibility for its
content.

## Limitations

The simulator is stylised: its mechanisms follow published effects, but most numbers are our own settings and it is
not fitted to real student data. Some models have few runs (3 and 5). The diagnosis of the agents is correlational;
the ablation is causal only for the rule-based teacher. See Section 5 of the report.

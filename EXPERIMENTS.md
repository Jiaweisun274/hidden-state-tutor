# Experiments

Every number in the report, the script that computes it, and the raw data it reads. Agent runs: Harbor + OpenCode,
one run per batch of six children, salt `eval1`. In each results TSV, `reward` is the agent's normalised reward and
`reference_reward` the PPO reference on the same children.

| report | what | script | data | result |
|---|---|---|---|---|
| Table 1 | main gap, five models | `analysis/tables.py` | `results/main/` | PPO higher in 39/43; mean gap 0.133 (SE 0.020) |
| §4.1 | baselines | `analysis/tables.py` | `results/baselines/` | do nothing 0.00, stop early 0.00, Monday only 0.07 (batch 3001) |
| §4.1 | PPO vs five rules, 1,200 fresh children | `analysis/compare_refs.py fresh` | simulator | 0.725 vs 0.671 |
| §4.2 | evidence from one vs two correct answers | `analysis/evidence_check.py` | simulator | learned 70% after one, 90% after two |
| Table 2 | decision-level mistakes per child | `analysis/failure_analysis.py` | `results/traces.json` | moved on after a guess: agents 1.4 to 2.0, PPO 0.5 |
| §4.2 | five-rule quiz share | `analysis/evidence_check.py` | simulator | 65% |
| §4.2 | agent-reference gap in raw exam score | `analysis/tables.py` | `results/main/` | 0.069 per child (23 runs) |
| §4.2 | five-rule ablation | `analysis/compare_refs.py ablation` | simulator | one correct answer instead of two: −0.078 per child |
| §4.2 | hand-over to PPO after Monday / Wednesday | `analysis/failure_analysis.py` | `results/traces.json` | +0.05 to +0.11 / −0.01 to +0.02 |
| §4.2 | logged quote | `analysis/find_quotes.py` | raw agent logs (not included) | |
| Table 3 | disclosed, hint and abstract variants | `analysis/tables.py` | `results/{disclosed,hint,abstract}/` | +0.026, −0.011, −0.057; PPO higher in 127/142 overall |
| §4.4 | 27 parameter settings | `analysis/sensitivity.py` | simulator | agent-like teacher loses in all 27 |
| Reproducibility | fresh clone, batch 3001 | `eval.sh` | `results/reproducibility/` | reference 0.675 on Linux x86 and Apple Silicon |

`make_tables.sh` runs every script above except `find_quotes.py` and `replay_traces.py`, which read the raw OpenCode
logs. `results/traces.json` was produced by `replay_traces.py`, which replays each agent's tool calls through the
simulator and keeps a run only if the replayed reward matches the logged one exactly.

Notes
- Two gpt-6.1-sol runs (batches 3002 and 3003) crashed on rate limits and are excluded. A later retry on 3002
  (0.72 vs reference 0.78) is kept in `results/main/excluded/` and not counted.
- The pooled standard errors treat runs as independent, although several models share batches.
- Course corrections during development (recorded in the original repository's history): the first simulator forgot
  far too fast and was recalibrated to FSRS half-lives; "testing instead of teaching" was the first explanation of the
  gap and turned out to be wrong; the five-rule teacher is hand-written, not extracted from PPO.

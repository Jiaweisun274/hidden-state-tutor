#!/bin/bash
# Regenerate every number in the report that does not need new agent runs. Python 3.12+ with numpy; no Docker,
# no API key. About seven minutes (most of it the 1,200-child comparison).
set -eu
cd "$(dirname "$0")"
export PYTHONPATH=src:teachers:analysis
echo "== Tables 1 and 3, baselines (from results/)";            python3 analysis/tables.py
echo "== Table 2 and hand-over (from results/traces.json)";      python3 analysis/failure_analysis.py > /dev/null
                                                                  sed -n '/Decision-level/,$p' analysis/failure_analysis_output.md
echo; echo "== Evidence from one vs two correct answers; five-rule quiz share"; python3 analysis/evidence_check.py
echo; echo "== Five-rule ablation (400 children)";               python3 analysis/compare_refs.py ablation
echo; echo "== PPO vs five rules on 1,200 fresh children";       python3 analysis/compare_refs.py fresh
echo; echo "== Sensitivity, 27 settings";                        python3 analysis/sensitivity.py
echo; echo "== Task folders identical to the code the runs used"
if [ -n "${OLD_REPO:-}" ]; then python3 build_tasks.py --check "$OLD_REPO"; else python3 build_tasks.py; echo "(set OLD_REPO=<clone of junction-2026> to compare byte for byte)"; fi

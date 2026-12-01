#!/bin/bash
# Launch one Harbor trial per (agent, seed) in parallel and merge the results.
# Usage: harness/run_parallel.sh <agent> <model-or-dash> <tag> <seed> [<seed> ...]
cd "$(dirname "$0")/.."
agent=$1; model=$2; tag=$3; shift 3
for seed in "$@"; do harness/run_seeds.sh "$agent" "$model" "${tag}_$seed" "$seed" > /dev/null 2>&1 & done
wait
head -1 results/runs/${tag}_$1.tsv > results/runs/$tag.tsv
for seed in "$@"; do tail -n +2 results/runs/${tag}_$seed.tsv; done >> results/runs/$tag.tsv
rm -f results/runs/${tag}_*.tsv
cat results/runs/$tag.tsv

"""Tables 1 and 3 of the report, the raw exam gap in Section 4.2, and the baselines, from the raw run results in results/.

    python analysis/tables.py

Each row of a results TSV is one agent run on one batch of six children: `reward` is the agent's normalised reward,
`reference_reward` the PPO reference on the same children. Runs that crashed (reward NA or ERROR, or no reference
score) are left out; the excluded GPT runs are kept in results/main/excluded/ for transparency.
"""
import csv, glob, math, os, statistics as st

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
MODELS = {  # file suffix -> model name in the report
    "gpt61sol": "gpt-6.1-sol",
    "opus55": "claude-opus-5-5",
    "gemini": "gemini-pro-latest",
    "gemini31pro": "gemini-3.1-pro-preview",
    "gemini35flash": "gemini-3.5-flash",
}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def runs(folder):
    """{(model, seed): (agent reward, reference reward)} for every completed run in results/<folder>/."""
    out = {}
    for path in sorted(glob.glob(os.path.join(ROOT, folder, "*.tsv"))):
        suffix = os.path.basename(path)[:-4].split("_", 1)[1]
        if suffix not in MODELS:
            continue
        for row in csv.DictReader(open(path), delimiter="\t"):
            a, r = num(row["reward"]), num(row["reference_reward"])
            if a is not None and r is not None:
                out[(MODELS[suffix], int(row["seed"]))] = (a, r)
    return out


def summary(diffs):
    m = st.mean(diffs)
    se = st.stdev(diffs) / math.sqrt(len(diffs)) if len(diffs) > 1 else float("nan")
    return m, se, (m - 1.96 * se, m + 1.96 * se)


def table1():
    main = runs("main")
    print("Table 1. Agent vs PPO reference on the same batch (main condition)\n")
    print(f"{'agent':24s} {'runs':>4s} {'agent R':>8s} {'PPO R':>7s} {'agent-PPO (SE)':>17s} {'PPO higher':>11s}")
    for name in MODELS.values():
        rows = [v for (m, _), v in main.items() if m == name]
        d = [a - r for a, r in rows]
        mean, se, _ = summary(d)
        print(f"{name:24s} {len(rows):4d} {st.mean(a for a, _ in rows):8.3f} {st.mean(r for _, r in rows):7.3f} "
              f"{mean:+8.3f} ({se:.3f}) {sum(x < 0 for x in d):6d}/{len(d)}")
    d = [a - r for a, r in main.values()]
    mean, se, (lo, hi) = summary(d)
    print(f"{'All runs':24s} {len(d):4d} {'':8s} {'':7s} {mean:+8.3f} ({se:.3f}) {sum(x < 0 for x in d):6d}/{len(d)}")
    print(f"95% CI {lo:.3f} to {hi:.3f}  (runs treated as independent; several models share batches)\n")
    return main


def table3(main):
    print("Table 3. Each variant paired with the same model's main-condition run on the same batch\n")
    print(f"{'variant':10s} {'paired':>6s} {'change vs main (SE)':>20s} {'95% CI':>18s} {'PPO higher':>11s}")
    total, wins = len(main), sum(a < r for a, r in main.values())
    for v in ("disclosed", "hint", "abstract"):
        var = runs(v)
        keys = sorted(k for k in var if k in main)
        d = [var[k][0] - main[k][0] for k in keys]
        mean, se, (lo, hi) = summary(d)
        w = sum(var[k][0] < var[k][1] for k in keys)
        print(f"{v:10s} {len(keys):6d} {mean:+11.3f} ({se:.3f}) {lo:+8.3f} to {hi:+.3f} {w:6d}/{len(keys)}")
        total += len(var); wins += sum(a < r for a, r in var.values())
    print(f"\nAll agent runs in all conditions: PPO higher in {wins} of {total}\n")


def raw_gap():
    """Section 4.2: the agent-reference gap in raw exam score per child, batches 3001-3005 (exam = mean over children)."""
    ref = {r["seed"]: num(r["exam"]) for r in csv.DictReader(open(os.path.join(ROOT, "main", "v4_reference.tsv")), delimiter="\t")}
    d = []
    for path in sorted(glob.glob(os.path.join(ROOT, "main", "v4_*.tsv"))):
        if path.endswith("v4_reference.tsv"):
            continue
        for row in csv.DictReader(open(path), delimiter="\t"):
            if num(row["exam"]) is not None and ref.get(row["seed"]) is not None:
                d.append(ref[row["seed"]] - num(row["exam"]))
    print(f"Raw exam gap per child, PPO minus agent, batches 3001-3005: {st.mean(d):.3f} ({len(d)} runs)\n")


def baselines():
    print("Baselines (pooled reward)")
    for name, f in (("do nothing", "base_nop"), ("stop immediately", "base_stop"), ("teach only on Monday", "base_monday")):
        rows = list(csv.DictReader(open(os.path.join(ROOT, "baselines", f + ".tsv")), delimiter="\t"))
        print(f"  {name:22s} " + ", ".join(f"batch {r['seed']}: {num(r['reward']):.2f}" for r in rows))


if __name__ == "__main__":
    table3(table1())
    raw_gap()
    baselines()

"""Assemble the four Harbor task folders from one copy of the simulator.

Harbor needs each task as a self-contained folder, so the simulator files are copied into every task at build time
instead of being kept in eight copies in the repository. A built task is

    tasks/main  +  variants/<name> (files that replace or add to main)  +  src/ (shared simulator files)

    python build_tasks.py                      # writes build/tasks/{main,disclosed,hint,abstract}
    python build_tasks.py --check <old repo>   # compares the built folders (except README files) byte for byte with the original repo's
                                               # harbor/tutor2{,_disclosed,_hint,_abstract}, the code the runs used
"""
import filecmp, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VARIANTS = ["main", "disclosed", "hint", "abstract"]
SHARED = {  # shared simulator file -> task subfolders that contain it
    "tutor2.py": ["environment/mcp-server", "solution"],
    "lit_ref.py": ["environment/mcp-server", "solution"],
    "ppo_policy.py": ["environment/mcp-server", "solution"],
    "ppo_ref.npz": ["environment/mcp-server", "solution"],
    "sweep_tutor2.py": ["environment/mcp-server"],
}


def build(out=os.path.join(HERE, "build", "tasks")):
    for v in VARIANTS:
        dst = os.path.join(out, v)
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(os.path.join(HERE, "tasks", "main"), dst, dirs_exist_ok=True)
        if v != "main":
            shutil.copytree(os.path.join(HERE, "variants", v), dst, dirs_exist_ok=True)
        for f, subdirs in SHARED.items():
            for sub in subdirs:
                shutil.copy2(os.path.join(HERE, "src", f), os.path.join(dst, sub, f))
    return out


def files(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs)


def check(old_repo, out):
    ok = True
    for v in VARIANTS:
        a = os.path.join(out, v)
        b = os.path.join(old_repo, "harbor", "tutor2" if v == "main" else f"tutor2_{v}")
        fa = [f for f in files(a) if not f.endswith("README.md")]   # docs were rewritten; code must be identical
        fb = [f for f in files(b) if not f.endswith("README.md")]
        same = fa == fb and all(filecmp.cmp(os.path.join(a, f), os.path.join(b, f), shallow=False) for f in fa)
        print(f"{v:10s} {len(fa):3d} files  {'identical' if same else 'DIFFERENT'}")
        ok &= same
    return ok


if __name__ == "__main__":
    out = build()
    print("built", out)
    if len(sys.argv) > 2 and sys.argv[1] == "--check":
        sys.exit(0 if check(sys.argv[2], out) else 1)

"""Convert every part with both tools, timed one process at a time.

    python scripts/cad/bench.py --out out/cad-bench --rounds 3

ldraw2solid is GPL and is not vendored: it is cloned at a pinned commit into
its own venv under `--l2s`. `manifold3d` is held below 4, which dropped the
`Manifold.set_tolerance` it calls; its requirements.txt allows the break.
Rounds interleave the tools, so a busy machine loads both alike. Time is the
whole process, imports included, as a person running it would see.
"""
from __future__ import annotations

import argparse
import json
import resource
import subprocess
import sys
import time
from pathlib import Path

PARTS = {"32523": "mating", "32316": "mating", "2780": "mating", "3705": "mating",
         "3713": "mating", "3647": "mating", "3001": "mating", "3020": "mating",
         "4589": "curved", "4740": "curved", "5848": "curved", "85543": "curved",
         "2583": "curved"}
URL = "https://github.com/Qbort/ldraw2solid.git"
COMMIT = "ac8ec5c"


def setup(where: Path) -> tuple[Path, Path]:
    src, py = where / "src", where / "venv/bin/python"
    if not src.exists():
        subprocess.run(["git", "clone", "-q", URL, str(src)], check=True)
        subprocess.run(["git", "-C", str(src), "checkout", "-q", COMMIT], check=True)
    if not py.exists():
        subprocess.run(["uv", "venv", "-q", "--python", "3.12", str(where / "venv")], check=True)
        subprocess.run(["uv", "pip", "install", "-q", "--python", str(py), "-r",
                        str(src / "requirements.txt"), "manifold3d<4"], check=True)
    return src, py


def timed(cmd, cwd, cap, log: Path) -> dict:
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.perf_counter()
    with log.open("w") as fh:
        try:
            code = subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT,
                                  timeout=cap).returncode
        except subprocess.TimeoutExpired:
            code = f"stopped at {cap} s"
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return {"exit": code, "wall_s": round(time.perf_counter() - t0, 3),
            "cpu_s": round(after.ru_utime + after.ru_stime - before.ru_utime
                           - before.ru_stime, 3)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--l2s", type=Path, default=Path("out/ldraw2solid"))
    ap.add_argument("--ldraw", type=Path, default=Path("vendor/ldraw"))
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--cap", type=float, default=60)
    ap.add_argument("--long-cap", type=float, default=0,
                    help="seconds for one more try at what hit --cap. 3647 in "
                         "ldraw2solid took 145 GB in 7 minutes: watch it")
    a = ap.parse_args()
    src, py = setup(a.l2s.resolve())
    out, lib = a.out.resolve(), a.ldraw.resolve()
    here = Path(__file__).resolve().parents[2]

    def command(tool, part):
        if tool == "ldraw2solid":
            return ([str(py), "make_solid.py", str(lib), f"{part}.dat", "--step",
                     "--out", str(out / tool)], src)
        return ([sys.executable, "scripts/cad/ours.py", part, "--ldraw", str(lib),
                 "--out", str(out / tool), *(["--strict"] if tool == "strict" else [])],
                here)

    runs, stuck = [], set()
    total = a.rounds * len(PARTS)
    for r in range(a.rounds):
        for n, part in enumerate(PARTS):
            for tool in ("ldraw2solid", "ours", "strict"):
                if (tool, part) in stuck:
                    continue
                (out / tool).mkdir(parents=True, exist_ok=True)
                got = timed(*command(tool, part), a.cap, out / tool / f"{part}.log")
                if isinstance(got["exit"], str):
                    stuck.add((tool, part))
                runs.append({"round": r, "tool": tool, "part": part, **got})
                print(runs[-1], flush=True)
            print(f"onto: progress {r * len(PARTS) + n + 1}/{total}", flush=True)
    (out / "runs.json").write_text(json.dumps(runs, indent=1))
    for tool, part in sorted(stuck) if a.long_cap else ():
        got = timed(*command(tool, part), a.long_cap, out / tool / f"{part}.log")
        runs.append({"round": "long", "tool": tool, "part": part, **got})
        print(runs[-1], flush=True)
    (out / "runs.json").write_text(json.dumps(runs, indent=1))

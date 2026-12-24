"""Measure every STEP file bench.py left and write the comparison.

    python scripts/cad/compare.py out/cad-bench --out DIR

Both tools' files are re-imported and judged by the same code. `probes` is the
one test that can catch a closed, valid solid of the wrong shape: random points
the authored mesh is sure about, asked of the solid.
"""
from __future__ import annotations

import argparse
import json
import shutil
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import diffsheet  # noqa: E402
import ours  # noqa: E402
from bench import PARTS  # noqa: E402
from connectors import TO_MM, read  # noqa: E402
from brick_icons import hlr  # noqa: E402

#: How far a solid's surface may lie from the nearest triangle LDraw wrote.
#: A true circle leaves its 16-gon by 0.0192 r, 0.154 mm at the largest radius
#: here; a wall nobody drew (3713's bush, 1.3 mm) is thin enough for every
#: probe to miss.
SURFACE_MM = 0.16

TOOLS = ("ldraw2solid", "ours", "strict")


def judge(path, pts, inside, box, mesh):
    if not path.exists():
        return {"made": False, "pass": False}
    r = {"made": True, **check.measure(path)}
    r.pop("file")
    r["bbox_off_mm"] = round(float(np.abs(np.array(r["bbox_mm"]) - box).max()), 5)
    r["probes_wrong"] = (ours.disagreements(read(path), pts, inside)
                         if r["solids"] else None)
    grain = np.linalg.norm(box[1] - box[0]) / 40
    skin = diffsheet.split(diffsheet.triangles(read(path)), grain)
    r["surface_off_mm"] = round(float(diffsheet.distances(
        skin, diffsheet.split(mesh, grain)).max()), 4)
    r["pass"] = bool(r["surface_off_mm"] < SURFACE_MM and r["closed"] and r["valid"] and r["solids"] == 1
                     and r["probes_wrong"] == 0)
    return r


def reason(folder, part, tool):
    log = folder / tool / f"{part}.log"
    lines = [x.strip() for x in log.read_text().splitlines() if x.strip()] if log.exists() else []
    if tool == "ldraw2solid":
        return next((x for x in lines if "FAILED" in x or "NOT VALID" in x), lines[-1] if lines else "")
    f = folder / tool / f"{part}.json"
    return json.loads(f.read_text()).get("error", "") if f.exists() else (lines[-1] if lines else "")


def table(res):
    """results.json as markdown, one row a part and tool."""
    out = ["| part | tool | result | solids | closed | BRepCheck | free edges | volume mm³ "
           "| off LDraw's box mm | off LDraw's surface mm | probes wrong "
           "| plane | cylinder | cone | sphere | torus | other | seconds |",
           "|" + "---|" * 18]
    kinds = ("plane", "cylinder", "cone", "sphere", "torus")
    for part, row in res.items():
        for tool in TOOLS:
            r = row[tool]
            cells = [part, tool, "pass" if r["pass"] else "**fail**"]
            if r["made"]:
                f = dict(r["faces"])
                n = [f.pop(k, 0) for k in kinds]
                cells += [r["solids"], "yes" if r["closed"] else "no",
                          "valid" if r["valid"] else "invalid", r["free_edges"],
                          f"{r['volume_mm3']:.3f}", r["bbox_off_mm"], r["surface_off_mm"],
                          r["probes_wrong"], *n, sum(f.values())]
            else:
                cells += ["no file"] + [""] * 13
            out.append("| " + " | ".join(map(str, [*cells, f"{r['wall_s']:.2f}"])) + " |")
    return "\n".join(out) + "\n"


def compare(part, a, runs):
    group = PARTS[part]
    mesh = ours.authored_mesh(part, a.ldraw)
    pts, inside = ours.probes(mesh)
    P = pts @ TO_MM.T
    M = mesh @ TO_MM.T
    V = M.reshape(-1, 3)
    M = M[np.linalg.norm(np.cross(M[:, 1] - M[:, 0], M[:, 2] - M[:, 0]), axis=1) > 1e-9]
    box = np.array([V.min(0), V.max(0)])
    row = {"group": group, "title": " ".join(
               hlr._lines(hlr._resolve_input(part, ours.authored_roots(a.ldraw)))[0][2:].split()),
           "probe_points": len(P)}
    for tool in TOOLS:
        r = judge(a.bench / tool / f"{part}.step", P, inside, box, M)
        mine = [x for x in runs if x["part"] == part and x["tool"] == tool]
        r["exit"] = mine[-1]["exit"]
        r["wall_s"] = statistics.median(x["wall_s"] for x in mine)
        r["cpu_s"] = statistics.median(x["cpu_s"] for x in mine)
        r["said"] = reason(a.bench, part, tool)
        info = a.bench / tool / f"{part}.json"
        if info.exists():
            got = json.loads(info.read_text())
            r["info"] = {k: got.get(k) for k in ("walls", "walls_faceted", "rounds",
                                                 "snap_moved_ldu", "sweeps")}
        row[tool] = r
    print(part, {t: (row[t]["pass"], row[t].get("probes_wrong"), row[t].get("surface_off_mm"),
                     row[t].get("volume_mm3"),
                     row[t]["wall_s"], row[t].get("faces")) for t in TOOLS}, flush=True)
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("bench", type=Path)
    ap.add_argument("--ldraw", default="vendor/ldraw")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    runs = json.loads((a.bench / "runs.json").read_text())
    with ProcessPoolExecutor(a.jobs) as pool:
        rows = pool.map(compare, PARTS, [a] * len(PARTS), [runs] * len(PARTS))
        res = dict(zip(PARTS, rows))
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "results.json").write_text(json.dumps(res, indent=1) + "\n")
    (a.out / "table.md").write_text(table(res))

#!/usr/bin/env python3
"""Delete renders under out/ that corpus.db no longer points to.

    .venv/bin/python scripts/prune-superseded.py            # report only
    .venv/bin/python scripts/prune-superseded.py --apply

A re-render repoints `renders.path` at the new slot and leaves the old file
behind, so every refresh round leaves a full slot's worth of dead drawings in
out/. This removes an `.svg` (and its `.fit.json`) when its directory holds
some indexed render but this file is not one. Directories with no indexed
render at all are listed, never deleted: census output, thumbs and lab scratch
live there too. A file younger than --min-age days is kept, since a job's
returns land before the watcher indexes them.
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_PREFIXES = ("census",)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--apply", action="store_true", help="delete; default only reports")
    ap.add_argument("--min-age", type=float, default=3, help="days; younger files are kept")
    args = ap.parse_args()

    os.chdir(ROOT)
    db = sqlite3.connect(f"file:{ROOT / 'corpus.db'}?mode=ro", uri=True)
    keep = {p for (p,) in db.execute("select path from renders where path like 'out/%'")}
    stems = {p.split(".")[0] for p in keep}
    live = {p.split("/")[1] for p in keep}
    cutoff = time.time() - args.min_age * 86400

    dead: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for d in sorted(live):
        if d.startswith(SKIP_PREFIXES):
            continue
        for dirpath, _, files in os.walk(f"out/{d}"):
            for f in files:
                if not (f.endswith(".svg") or f.endswith(".fit.json")):
                    continue
                p = f"{dirpath}/{f}"
                if p in keep or f"{dirpath}/{f.split('.')[0]}" in stems:
                    continue
                st = os.lstat(p)
                if st.st_mtime < cutoff:
                    dead[d].append((p, st.st_blocks * 512))

    total = 0
    for d, items in sorted(dead.items(), key=lambda kv: -sum(s for _, s in kv[1])):
        size = sum(s for _, s in items)
        total += size
        print(f"{size / 2**30:7.2f} GB  {len(items):7d} files  out/{d}")
        if args.apply:
            for p, _ in items:
                os.unlink(p)
    verb = "deleted" if args.apply else "would delete"
    print(f"{verb} {total / 2**30:.2f} GB of superseded renders")

    unindexed = sorted(
        e.name for e in os.scandir("out")
        if e.is_dir() and e.name not in live
    )
    if unindexed:
        print("\nno indexed renders (left alone):", " ".join(unindexed))


if __name__ == "__main__":
    main()

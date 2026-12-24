"""Connectors of the mating parts, from the LDCad shadow library, checked
against the faces of the solid each is delivered with.

    python scripts/cad/connectors.py --shadow DIR --solids solids.json --out DIR

The shadow library (github.com/RolandMelkert/LDCadShadowLibrary, CC BY-SA 4.0)
is read, not vendored. A shadow file is metas appended to the LDraw file of the
same name, so a part's snaps are its references' snaps, placed, then its own.

Frame and units are the STEP file's: mm, Z up, (x, z, -y) * 0.4 of LDraw's.
`axis` points out of the part: up from a stud, out of the mouth of a socket.
Something open at both ends has no outward end; `through` is true, `position`
is its middle and the sign of `axis` means nothing.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from brick_icons import hlr, occt  # noqa: E402
from ours import LDU_MM, authored_roots, to_mm_zup  # noqa: E402

TO_MM = LDU_MM * np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])
MATING = ("32523", "32316", "2780", "3705", "3713", "3647", "3001", "3020")
OPEN = "build_shape's open faces, no closed solid"
_PARAM = re.compile(r"\[\s*([A-Za-z]+)\s*=\s*([^\]]*)\]")


class Shadow:
    def __init__(self, shadow: Path, ldraw: Path):
        self.roots = authored_roots(ldraw)
        self.dirs = {"p": shadow / "p", "parts": shadow / "parts", "s": shadow / "parts/s"}

    def file(self, path: Path) -> Path | None:
        d = self.dirs.get(path.parent.name)
        f = d / path.name if d else None
        return f if f is not None and f.exists() else None

    def metas(self, path: Path):
        f = self.file(path)
        for ln in (f.read_text(errors="replace").splitlines() if f else ()):
            tok = ln.split(None, 3)
            if len(tok) >= 3 and tok[0] == "0" and tok[1] == "!LDCAD" and tok[2].startswith("SNAP_"):
                yield tok[2], {k.lower(): v.strip() for k, v in _PARAM.findall(ln)}

    def snaps(self, path: Path, depth=0) -> list[dict]:
        """[{params, R, t}] in the file's own frame."""
        got = []
        for ln in hlr._lines(path):
            tok = ln.split()
            if len(tok) < 15 or tok[0] != "1" or depth > 20:
                continue
            sub = hlr.resolve(" ".join(tok[14:]), self.roots)
            if sub is None:
                continue
            v = np.array(tok[2:14], float)
            t, M = v[:3], v[3:].reshape(3, 3)
            got += [{**s, "R": M @ s["R"], "t": M @ s["t"] + t}
                    for s in self.snaps(sub, depth + 1) if inherits(s, M)]
        return self.apply(path, got)

    def apply(self, path, got):
        for kind, q in self.metas(path):
            if kind == "SNAP_CLEAR":
                got = [s for s in got if q.get("id") and
                       s["q"].get("id", "").lower() != q["id"].lower()]
            elif kind == "SNAP_INCL":
                ref = hlr.resolve(q["ref"], self.roots)
                inner = self.apply_own(ref)             # not recursive, by its spec
                for R, t in places(q):
                    got += [{**s, "R": R @ s["R"], "t": R @ s["t"] + t} for s in inner]
            elif kind == "SNAP_CYL":
                got += [{"q": q, "R": R, "t": t, "from": path.name} for R, t in places(q)]
        return got

    def apply_own(self, path):
        return [{"q": q, "R": R, "t": t, "from": path.name}
                for kind, q in self.metas(path) if kind == "SNAP_CYL"
                for R, t in places(q)]


def places(q):
    R = np.array(q.get("ori", "1 0 0 0 1 0 0 0 1").split(), float).reshape(3, 3)
    t = np.array(q.get("pos", "0 0 0").split(), float)
    tok = q.get("grid", "").split()
    if not tok:
        return [(R, t)]
    counts, centered = [], []
    while len(counts) < 2:
        c = tok[0].upper() == "C"
        tok = tok[1:] if c else tok
        counts.append(int(tok.pop(0)))
        centered.append(c)
    if len(tok) != 2:
        raise ValueError(f"grid with a Y count is not handled: {q['grid']}")
    step = [float(x) for x in tok]
    out = []
    for i in range(counts[0]):
        for j in range(counts[1]):
            at = [(k - (n - 1) / 2 if c else k) * s for k, n, c, s in
                  zip((i, j), counts, centered, step)]
            out.append((R, t + R @ np.array([at[0], 0.0, at[1]])))
    return out


def inherits(s, M) -> bool:
    """The shadow library's own rule for a scaled reference."""
    k = np.linalg.norm(M @ s["R"], axis=0)
    y, r = abs(k[1] - 1) < 1e-3, abs(k[0] - 1) < 1e-3 and abs(k[2] - 1) < 1e-3
    return {"yonly": r, "ronly": y, "yandr": r or y}.get(
        s["q"].get("scale", "none").lower(), y and r)


def kind_of(q, secs):
    male = q.get("gender", "M").upper().startswith("M")
    shapes = {s for s, _, _ in secs}
    radii = {r for _, r, _ in secs}
    if q.get("group"):
        return None                         # matches only its own named group
    if "A" in shapes:
        return "axle" if male else "axle_hole"
    if male:
        return ("pin" if shapes & {"L_", "_L"} else
                "stud" if secs == [("R", 6.0, 4.0)] else None)
    if radii == {6.0} and q.get("caps", "one") == "one":
        return "stud_socket"
    if 6.0 in radii and 8.0 in radii:
        return "pin_hole"
    return "bar_hole" if radii == {4.0} else None


def record(s):
    tok = s["q"]["secs"].split()
    secs = [(tok[i], float(tok[i + 1]), float(tok[i + 2])) for i in range(0, len(tok), 3)]
    kind = kind_of(s["q"], secs)
    if kind is None:
        return None
    along = s["R"] @ np.array([0.0, -1.0, 0.0])         # sections run along -Y
    k = np.linalg.norm(along)
    along /= k
    length = sum(x for _, _, x in secs) * k
    start = s["t"] - (along * length / 2 if s["q"].get("center", "").lower() == "true" else 0)
    through = s["q"].get("caps", "one") == "none"
    male = kind in ("stud", "axle", "pin")
    at = start + along * length / 2 if through else start
    out = along if male or through else -along
    mm = lambda p: (np.round(TO_MM @ p, 5) + 0.0).tolist()
    return {"kind": kind, "gender": "male" if male else "female",
            "position_mm": mm(at),
            "axis": (np.round(TO_MM @ out / LDU_MM, 6) + 0.0).tolist(),
            "through": through, "length_mm": round(length * LDU_MM, 5),
            "ends_mm": [mm(start), mm(start + along * length)],
            "profile_mm": [{"shape": {"R": "round", "A": "axle", "S": "square"}.get(a, "flexible"),
                            "radius": round(r * LDU_MM, 5), "length": round(x * k * LDU_MM, 5)}
                           for a, r, x in secs],
            "source": s["from"]}


def merge(recs):
    """Stacked pieces of one hole (an axle hole drawn as several) are one."""
    out = []
    for r in recs:
        a, e = np.array(r["axis"]), np.array(r["ends_mm"])
        for o in out:
            oa, oe = np.array(o["axis"]), np.array(o["ends_mm"])
            if (o["kind"] != r["kind"] or not (r["through"] and o["through"]) or abs(abs(a @ oa) - 1) > 1e-6
                    or np.linalg.norm(np.cross(e[0] - oe[0], oa)) > 1e-3):
                continue
            s = sorted([(x - oe[0]) @ oa for x in oe]), sorted([(x - oe[0]) @ oa for x in e])
            if s[1][0] > s[0][1] + 1e-3 or s[0][0] > s[1][1] + 1e-3:
                continue
            lo, hi = min(s[0][0], s[1][0]), max(s[0][1], s[1][1])
            o["ends_mm"] = [np.round(oe[0] + k * oa, 5).tolist() for k in (lo, hi)]
            o["position_mm"] = np.round(oe[0] + (lo + hi) / 2 * oa, 5).tolist()
            o["length_mm"] = round(hi - lo, 5)
            if len(o["profile_mm"]) == 1:
                o["profile_mm"][0]["length"] = o["length_mm"]
            break
        else:
            out.append(r)
    # LDCad gives a pin both ways: whole, to slide, and as the two ends it was
    # drawn with. The ends say which way each one points, so they stay.
    ends = [o for o in out if o["kind"] == "pin" and not o["through"]]
    return [o for o in out if not (o["kind"] == "pin" and o["through"] and ends)]


# --- the check against the solid ------------------------------------------

def surfaces(shape):
    """Every cylinder and plane: (kind, face box corners, geometry)."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.BRepBndLib import BRepBndLib
    from OCP.TopAbs import TopAbs_Orientation
    out = []
    for f in occt._faces_of(shape):
        s, name = BRepAdaptor_Surface(f), None
        name = s.GetType().name.removeprefix("GeomAbs_")
        box = Bnd_Box()
        BRepBndLib.AddOptimal_s(f, box, False, False)
        lo, hi = box.CornerMin(), box.CornerMax()
        corners = np.array([[x, y, z] for x in (lo.X(), hi.X()) for y in (lo.Y(), hi.Y())
                            for z in (lo.Z(), hi.Z())])
        if name == "Cylinder":
            c = s.Cylinder()
            p, d = c.Location(), c.Axis().Direction()
            # the outward normal points at the axis on a hole's wall
            hole = (f.Orientation() == TopAbs_Orientation.TopAbs_REVERSED) == c.Direct()
            out.append(("cylinder", corners, np.array([p.X(), p.Y(), p.Z()]),
                        np.array([d.X(), d.Y(), d.Z()]), (c.Radius(), hole)))
        elif name == "Plane":
            c = s.Plane()
            p, d = c.Location(), c.Axis().Direction()
            out.append(("plane", corners, np.array([p.X(), p.Y(), p.Z()]),
                        np.array([d.X(), d.Y(), d.Z()]), None))
    return out


def check_round(rec, surf, radius, closed, tol=0.004):
    """Cylinder faces of this radius on this axis along the connector's length,
    against how much of that length its profile says has that radius. Only a
    closed solid knows a hole's wall from a boss's. `tol` mm is 0.01 LDU."""
    ends = np.array(rec["ends_mm"])
    a, p, half = np.array(rec["axis"]), ends.mean(axis=0), rec["length_mm"] / 2
    spans, off = [], 0.0
    for kind, box, q, d, more in surf:
        if kind != "cylinder" or abs(more[0] - radius) > tol or abs(abs(a @ d) - 1) > 1e-6:
            continue
        miss = np.linalg.norm(np.cross(q - p, a))
        if miss > tol or (closed and more[1] != (rec["gender"] == "female")):
            continue
        h = np.clip((box - p) @ a, -half, half)
        if np.ptp(h) > tol:
            spans.append((h.min(), h.max()))
            off = max(off, miss)
    reach, covers = -np.inf, 0.0
    for lo, hi in sorted(spans):
        covers += max(0.0, hi - max(lo, reach))
        reach = max(reach, hi)
    want = sum(x["length"] for x in rec["profile_mm"]
               if x["shape"] == "round" and abs(x["radius"] - radius) < tol)
    return {"cylinder_faces": len(spans), "axis_off_mm": round(float(off), 6),
            "covers_mm": round(float(covers), 4), "expected_mm": round(want, 4),
            "ok": bool(spans and abs(covers - want) < 10 * tol)}


def check_cross(rec, surf, tol=0.004):
    """An axle's cross: flanks 2 LDU (0.8 mm) either side of the axis, in two
    perpendicular directions."""
    a, p = np.array(rec["axis"]), np.array(rec["ends_mm"]).mean(axis=0)
    half, dirs = rec["length_mm"] / 2, {}
    for kind, box, q, d, _ in surf:
        if kind != "plane" or abs(a @ d) > 1e-6:
            continue
        off = (q - p) @ d
        h = (box - p) @ a
        c = box.mean(axis=0) - p
        reach = np.linalg.norm(c - (c @ a) * a)
        if (abs(abs(off) - 0.8) > tol or reach > 2.4 + tol
                or h.min() > half - tol or h.max() < -half + tol):
            continue
        key = tuple(np.round(d if d[np.argmax(np.abs(d))] > 0 else -d, 3) + 0.0)
        dirs.setdefault(key, set()).add(1 if off * np.sign(d[np.argmax(np.abs(d))]) > 0 else -1)
    both = [k for k, s in dirs.items() if len(s) == 2]
    square = any(abs(np.dot(x, y)) < 1e-3 for x in both for y in both)
    return {"flank_directions": len(both), "cross": bool(square)}


def verify(rec, surf, closed):
    if rec["kind"] in ("pin_hole", "stud", "pin"):
        return check_round(rec, surf, 2.4, closed)
    if rec["kind"] in ("axle", "axle_hole"):
        got = check_cross(rec, surf)
        return {**got, "ok": got["cross"]}
    return None


def read(path):
    from OCP.STEPControl import STEPControl_Reader
    r = STEPControl_Reader()
    r.ReadFile(str(path))
    r.TransferRoots()
    return r.OneShape()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow", type=Path, required=True)
    ap.add_argument("--ldraw", type=Path, default=Path("vendor/ldraw"))
    ap.add_argument("--solids", type=Path, help="{part: [STEP paths, relative to this file]} to check against")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    hlr.default_roots = authored_roots
    lib = Shadow(a.shadow, a.ldraw)
    solids = json.loads(a.solids.read_text()) if a.solids else {}
    doc = {"units": "mm", "frame": "the STEP files': Z up, (x, z, -y) * 0.4 of LDraw's LDU",
           "source": "LDCad shadow library, CC BY-SA 4.0, Roland Melkert and contributors",
           "parts": {}}
    for part in MATING:
        path = hlr._resolve_input(part, lib.roots)
        recs = merge([r for r in map(record, lib.snaps(path)) if r])
        against = solids.get(part) or [OPEN]
        faces = {f: surfaces(to_mm_zup(occt.build_shape(occt.flatten_part(part, a.ldraw)))
                             if f == OPEN else read(a.solids.parent / f)) for f in against}
        for r in recs:
            got = {f: verify(r, s, f != OPEN) for f, s in faces.items()}
            r["check"] = got if all(got.values()) else None
        doc["parts"][part] = {"title": hlr._lines(path)[0][2:].strip(),
                              "checked_against": against, "connectors": recs}
        tally = {}
        for r in recs:
            t = tally.setdefault(r["kind"], [0, 0, 0])
            t[0] += 1
            t[1] += bool(r["check"])
            t[2] += bool(r["check"] and all(c["ok"] for c in r["check"].values()))
        print(part, {k: f"{n}, {ok}/{c} checked ok" for k, (n, c, ok) in tally.items()},
              "|", against)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "connectors.json").write_text(json.dumps(doc, indent=1) + "\n")

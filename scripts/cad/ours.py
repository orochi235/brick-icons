"""One LDraw part to a closed STEP solid, from `occt.build_shape`.

    python scripts/cad/ours.py 3001 --out DIR

`build_shape` returns sewn skins, not a solid: a stud is a wall and a lid
standing on a top face nobody cut, and a tube is a wall ending in midair
against a ceiling. The closing step here invents no surface and asks for no
tolerance (fuzzy value 0):

1. take build_shape's faces, plus `chord_crescents` -- the slivers between a
   true circle and the 16-gon chords the hand mesh meets it with, which the
   engine already computes for its occluders;
2. intersect all of them and collect every closed cell they bound
   (BOPAlgo_MakerVolume). Faces that bound nothing drop out;
3. keep a cell when the authored mesh's winding number at a point deep inside
   it is over 1/2, so the decision is LDraw's, not a guess about nesting;
4. merge the kept cells, dropping the walls between them.

Output is mm with Z up, (x, z, -y) * 0.4 -- ldraw2solid's frame, so the two
tools' files overlay.
"""
from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from brick_icons import hlr, occt, repair  # noqa: E402

from OCP.BOPAlgo import BOPAlgo_CellsBuilder, BOPAlgo_MakerVolume  # noqa: E402
from OCP.BRepAdaptor import BRepAdaptor_Surface  # noqa: E402
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform  # noqa: E402
from OCP.BRepGProp import BRepGProp  # noqa: E402
from OCP.BRepTools import BRepTools  # noqa: E402
from OCP.BRepTopAdaptor import BRepTopAdaptor_FClass2d  # noqa: E402
from OCP.GProp import GProp_GProps  # noqa: E402
from OCP.gp import gp_Dir, gp_Lin, gp_Pnt, gp_Pnt2d, gp_Trsf, gp_Vec  # noqa: E402
from OCP.IFSelect import IFSelect_ReturnStatus  # noqa: E402
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector  # noqa: E402
from OCP.Interface import Interface_Static  # noqa: E402
from OCP.Message import Message, Message_Gravity  # noqa: E402
from OCP.STEPControl import STEPControl_StepModelType, STEPControl_Writer  # noqa: E402
from OCP.TopAbs import TopAbs_Orientation, TopAbs_ShapeEnum, TopAbs_State  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.TopoDS import TopoDS  # noqa: E402
from OCP.TopTools import TopTools_ListOfShape  # noqa: E402

LDU_MM = 0.4
#: A winding number this near 1/2 is a cell the mesh does not clearly own.
UNSURE = 0.15
#: How far `snap` may move an authored vertex: ldraw2solid's own bound.
SNAP_LDU = 1e-3

for _p in Message.DefaultMessenger_s().Printers():
    _p.SetTraceLevel(Message_Gravity.Message_Fail)


def authored_roots(ldraw_dir):
    """`hlr.default_roots` without `p/48` ahead of `p`.

    The engine looks there first, so a file asking for `4-4ndis.dat` gets the
    48-gon one. That is a smoother drawing and an open solid: the neighbors
    were written to meet the 16-gon. A file that wants the 48-gon says
    `48\\4-4ndis.dat`, which still resolves through `p`."""
    d = Path(ldraw_dir)
    names = ["p", "parts", "parts/s", "models"]
    return [d / n for n in names] + [d / "Unofficial" / n for n in names]


def subshapes(shape, kind):
    ex = TopExp_Explorer(shape, kind)
    while ex.More():
        yield ex.Current()
        ex.Next()


def volume(shape) -> float:
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, p)
    return p.Mass()


def authored_mesh(part, ldraw_dir):
    """The part's triangles with nothing substituted, wound outward."""
    roots = authored_roots(ldraw_dir)
    out = {"2": [], "5": [], "tri": [], "tri_meta": []}
    hlr.flatten(hlr._resolve_input(part, roots), np.eye(3), np.zeros(3), out, roots)
    return np.asarray(repair.repaired_tris(np.array(out["tri"]), out["tri_meta"],
                                           hlr.MESH_CACHE_DIR), float)


def winding(p, tris) -> float:
    """Generalized winding number: 1 inside a closed outward mesh, 0 outside,
    and in between where the mesh is open."""
    a, b, c = (tris[:, i] - p for i in range(3))
    la, lb, lc = (np.linalg.norm(x, axis=1) for x in (a, b, c))
    num = np.einsum("ij,ij->i", a, np.cross(b, c))
    den = (la * lb * lc + np.einsum("ij,ij->i", a, b) * lc
           + np.einsum("ij,ij->i", b, c) * la + np.einsum("ij,ij->i", c, a) * lb)
    return float(np.arctan2(num, den).sum() / (2 * np.pi))


def deep_point(solid, rng, per_face=3):
    """(point, chord): the middle of the longest inward chord sampled. A point
    near a wall may lie between the true circle and the authored 16-gon, where
    the mesh gives the wrong answer."""
    hit = IntCurvesFace_ShapeIntersector()
    hit.Load(solid, 1e-7)
    best, length = None, 0.0
    for f in subshapes(solid, TopAbs_ShapeEnum.TopAbs_FACE):
        f = TopoDS.Face_s(f)
        s = BRepAdaptor_Surface(f)
        u0, u1, v0, v1 = BRepTools.UVBounds_s(f)
        inside = BRepTopAdaptor_FClass2d(f, 1e-7)
        got = 0
        for _ in range(60):
            if got >= per_face:
                break
            u, v = rng.uniform(u0, u1), rng.uniform(v0, v1)
            if inside.Perform(gp_Pnt2d(u, v)) != TopAbs_State.TopAbs_IN:
                continue
            p, du, dv = gp_Pnt(), gp_Vec(), gp_Vec()
            s.D1(u, v, p, du, dv)
            n = du.Crossed(dv)
            if n.Magnitude() < 1e-12:
                continue
            got += 1
            if f.Orientation() != TopAbs_Orientation.TopAbs_REVERSED:
                n.Reverse()                      # into the cell
            hit.Perform(gp_Lin(p, gp_Dir(n)), 1e-5, 1e6)
            if hit.NbPnt() == 0:
                continue
            w = min(hit.WParameter(i) for i in range(1, hit.NbPnt() + 1))
            if w > length:
                n.Normalize()
                length = w
                best = np.array([p.X(), p.Y(), p.Z()]) + w / 2 * np.array(
                    [n.X(), n.Y(), n.Z()])
    return best, length


def rim_vertices(analytic):
    """Where LDraw's 16-gons put their corners on each primitive's rims."""
    pts = []
    a = np.radians(np.arange(16) * 22.5)
    ring = np.column_stack([np.cos(a), np.zeros(16), np.sin(a)])
    for q in analytic:
        if getattr(q, "sweep", False):
            continue                    # rebuilt from rings, not a unit circle
        if q.kind == "con":
            sections = [(q.top + 1.0, 0.0), (q.top, 1.0)]
        elif q.kind == "ring":
            sections = [(q.inner, 0.0), (q.inner + 1.0, 0.0)]
        elif q.kind == "cyli":
            sections = [(1.0, 0.0), (1.0, 1.0)]
        else:
            sections = [(1.0, 0.0)]
        for r, y in sections:
            pts.append((ring * r + [0.0, y, 0.0]) @ np.asarray(q.R).T + q.t)
    return np.vstack(pts) if pts else np.zeros((0, 3))


def onto_rims(pts, analytic, limit):
    """Each point within `limit` of a circular rim, moved onto that rim. A
    hand-written vertex at radius 9.0005 on a circle of 9 makes its chord
    cross its own arc just inside both ends, which is a slit."""
    out, best = pts.copy(), np.full(len(pts), limit)
    for q in analytic:
        if getattr(q, "sweep", False):
            continue
        u, v, a = (np.asarray(q.R)[:, i] for i in (0, 2, 1))
        r = np.linalg.norm(u)
        n = np.cross(u, v)
        if (r < 1e-9 or abs(np.linalg.norm(v) - r) > 1e-3 or abs(u @ v) > 1e-3 * r * r):
            continue                    # an ellipse has no one radius
        n /= np.linalg.norm(n)
        top, inner = getattr(q, "top", None), getattr(q, "inner", None)
        sections = ([(top + 1.0, 0.0), (top, 1.0)] if q.kind == "con" else
                    [(inner, 0.0), (inner + 1.0, 0.0)] if q.kind == "ring" else
                    [(1.0, 0.0), (1.0, 1.0)] if q.kind == "cyli" else [(1.0, 0.0)])
        for k, y in sections:
            if k * r < 1e-6:
                continue
            c = q.t + y * a
            d = pts - c
            h = d @ n
            flat = d - np.outer(h, n)
            rad = np.linalg.norm(flat, axis=1)
            near = np.flatnonzero((np.abs(h) < limit) & (np.abs(rad - k * r) < limit))
            if not len(near):
                continue
            to = c + flat[near] * (k * r / rad[near])[:, None]
            far = np.linalg.norm(to - pts[near], axis=1)
            win = far < best[near]
            out[near[win]], best[near[win]] = to[win], far[win]
    return out


def onto_edges(tri, fixed, limit):
    """Vertices that sit beside the middle of another triangle's edge, moved
    onto it (a T-junction the authors rounded). Vertices in `fixed` stay."""
    keys = {}
    ids = np.array([[keys.setdefault(tuple(p), len(keys)) for p in t]
                    for t in tri.tolist()])
    V = np.array(list(keys))
    E = np.unique(np.sort(ids[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1), axis=0)
    E = E[E[:, 0] != E[:, 1]]
    a, d = V[E[:, 0]], V[E[:, 1]] - V[E[:, 0]]
    L = np.linalg.norm(d, axis=1)
    new = V.copy()
    for i, p in enumerate(V):
        if tuple(p) in fixed:
            continue
        t = np.einsum("ij,ij->i", p - a, d) / (L * L)
        off = np.linalg.norm(a + t[:, None] * d - p, axis=1)
        ok = ((off < limit) & (t * L > limit) & ((1 - t) * L > limit)
              & (E != i).all(axis=1))
        if ok.any():
            k = np.flatnonzero(ok)[np.argmin(off[ok])]
            new[i] = a[k] + t[k] * d[k]
    return new[ids]


def snap(flat, limit, prims):
    """Give one authored point one position: a mesh vertex within `limit` LDU
    of a primitive's own corner takes the corner's position, one that near a
    rim circle goes onto it, the rest are welded to each other, and one left
    beside the middle of an edge goes onto the edge. LDraw files are written to three or four decimals,
    so the same point arrives as 5.176 and 5.1762 and the exact surfaces
    leave a slit there. This moves input points; it loosens nothing that
    judges the output. Returns the largest move."""
    if not flat["tri"] or limit <= 0:
        return 0.0
    from scipy.spatial import cKDTree
    V = np.asarray(flat["tri"], float).reshape(-1, 3)
    pts = np.vstack([rim_vertices(prims), V])
    first = len(pts) - len(V)           # rim corners outrank mesh vertices
    tree, home = cKDTree(pts), np.full(len(pts), -1)
    for i, near in enumerate(tree.query_ball_point(pts, limit)):
        if home[i] < 0:
            near = np.array(near)
            home[near[home[near] < 0]] = i
    placed = pts.copy()
    placed[first:] = onto_rims(pts[first:], flat["analytic"], limit)
    new = placed[home[first:]]
    tri = new.reshape(-1, 3, 3)
    fixed = {tuple(x) for x in pts[:first].tolist()}
    for _ in range(3):
        moved = onto_edges(tri, fixed, limit)
        step, tri = np.abs(moved - tri).max(), moved
        if step < 1e-9:
            break
    new = tri.reshape(-1, 3)
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    flat["tri"] = [t for t, x in zip(tri, area) if x > 1e-9]
    flat["tri_meta"] = [m for m, x in zip(flat["tri_meta"], area) if x > 1e-9]
    return float(np.linalg.norm(new - V, axis=1).max())


def close(shape, crescents, mesh, info):
    faces = [*occt._faces_of(shape), *crescents]
    args = TopTools_ListOfShape()
    for f in faces:
        args.Append(f)
    mv = BOPAlgo_MakerVolume()
    mv.SetArguments(args)
    mv.SetIntersect(True)
    mv.SetAvoidInternalShapes(True)
    mv.Perform()
    if mv.HasErrors():
        raise RuntimeError("MakerVolume reported errors")
    rng = np.random.default_rng(0)
    keep, unsure = [], []
    cells = list(subshapes(mv.Shape(), TopAbs_ShapeEnum.TopAbs_SOLID))
    for cell in cells:
        p, depth = deep_point(cell, rng)
        if p is None:
            unsure.append({"volume_ldu3": volume(cell), "winding": None})
            continue
        w = winding(p, mesh)
        if abs(w - 0.5) < UNSURE:
            unsure.append({"volume_ldu3": volume(cell), "winding": w,
                           "at": p.tolist(), "chord": depth})
        if w > 0.5:
            keep.append(cell)
    info.update(cells=len(cells), material_cells=len(keep), unsure_cells=unsure)
    if not keep:
        raise RuntimeError(f"no closed material cell among {len(cells)}")
    if len(keep) == 1:
        return keep[0]
    cb = BOPAlgo_CellsBuilder()
    for c in keep:
        cb.AddArgument(c)
    cb.Perform()
    cb.AddAllToResult(1, False)
    cb.RemoveInternalBoundaries()
    if cb.HasErrors():
        raise RuntimeError("CellsBuilder reported errors")
    solids = list(subshapes(cb.Shape(), TopAbs_ShapeEnum.TopAbs_SOLID))
    return solids[0] if len(solids) == 1 else cb.Shape()


def to_mm_zup(shape):
    t = gp_Trsf()
    k = LDU_MM
    t.SetValues(k, 0, 0, 0, 0, 0, k, 0, 0, -k, 0, 0)
    return BRepBuilderAPI_Transform(shape, t, True).Shape()


def write_step(shape, path, name):
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    Interface_Static.SetCVal_s("write.step.product.name", name)
    w = STEPControl_Writer()
    ok = IFSelect_ReturnStatus.IFSelect_RetDone
    if (w.Transfer(shape, STEPControl_StepModelType.STEPControl_AsIs) != ok
            or w.Write(str(path)) != ok):
        raise RuntimeError(f"STEP export failed: {path}")


def read_part(part, ldraw_dir, sweeps=True):
    """`occt.flatten_part`, with each primitive carrying the reference it came
    from so it can be put back to facets."""
    from brick_icons import primitives, sweep
    real, was = primitives.from_ref, sweep.SUBSTITUTE

    def tagged(name, R, t):
        prim = real(name, R, t)
        if prim is not None:
            prim.ref = (name, np.array(R, float), np.array(t, float))
        return prim
    primitives.from_ref, sweep.SUBSTITUTE = tagged, sweeps
    try:
        return occt.flatten_part(part, ldraw_dir)
    finally:
        primitives.from_ref, sweep.SUBSTITUTE = real, was


def facets(prim, roots):
    """The triangles LDraw authored for one primitive."""
    name, R, t = prim.ref
    out = {"2": [], "5": [], "tri": [], "tri_meta": []}
    hlr.flatten(hlr.resolve(name, roots), R, t, out, roots)
    return out["tri"], out["tri_meta"]


def free_edges(faces, crescents):
    """Sample points on every edge the exact intersection leaves on one face
    only. A crescent, or an arc on a flat face, that overhangs a faceted
    neighbor bounds nothing and is dropped by MakerVolume, so it is no leak."""
    from OCP.BOPAlgo import BOPAlgo_Builder
    from OCP.BRep import BRep_Tool
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GeomAbs import GeomAbs_CurveType, GeomAbs_SurfaceType
    from OCP.TopExp import TopExp
    from OCP.TopTools import (TopTools_IndexedDataMapOfShapeListOfShape,
                              TopTools_IndexedMapOfShape)
    gf = BOPAlgo_Builder()
    for f in [*faces, *crescents]:
        gf.AddArgument(f)
    gf.Perform()
    extra = TopTools_IndexedMapOfShape()
    for c in crescents:
        extra.Add(c)
        for m in gf.Modified(c):
            extra.Add(m)
    uses = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(gf.Shape(), TopAbs_ShapeEnum.TopAbs_EDGE,
                                   TopAbs_ShapeEnum.TopAbs_FACE, uses)
    out = []
    for i in range(1, uses.Extent() + 1):
        e = TopoDS.Edge_s(uses.FindKey(i))
        if BRep_Tool.Degenerated_s(e) or uses.FindFromIndex(i).Size() != 1:
            continue
        f = TopoDS.Face_s(uses.FindFromIndex(i).First())
        if BRep_Tool.IsClosed_s(e, f) or extra.Contains(f):
            continue
        c = BRepAdaptor_Curve(e)
        flat = BRepAdaptor_Surface(f).GetType() == GeomAbs_SurfaceType.GeomAbs_Plane
        if flat and c.GetType() == GeomAbs_CurveType.GeomAbs_Circle:
            continue
        lo, hi = c.FirstParameter(), c.LastParameter()
        out.append([[q.X(), q.Y(), q.Z()] for q in
                    (c.Value(lo + (hi - lo) * k) for k in (0.0, 0.5, 1.0))])
    return np.array(out).reshape(-1, 3, 3)


def touching(prim, edges):
    """Does any free edge lie on this primitive's wall, or on a facet's chord
    of it?"""
    if prim.kind not in ("cyli", "con") or not len(edges):
        return False
    try:
        q = (edges.reshape(-1, 3) - prim.t) @ np.linalg.inv(prim.R).T
    except np.linalg.LinAlgError:
        return False
    r = np.hypot(q[:, 0], q[:, 2])
    want = prim.top + 1.0 - q[:, 1] if prim.kind == "con" else 1.0
    size = np.linalg.norm(prim.R[:, 0])
    length = np.linalg.norm(prim.R[:, 1])
    pad = 2e-3 / max(size, 1e-9)
    on = ((r < want + pad) & (r > want * (1 - 0.0193) - pad)     # 16-gon sagitta
          & (q[:, 1] > -2e-3 / length) & (q[:, 1] < 1 + 2e-3 / length))
    return bool(on.reshape(-1, 3).all(axis=1).any())


def probes(mesh, n=1500, margin=0.4, seed=1):
    """(points, inside): random points the authored mesh is sure about, none
    within `margin` LDU of its surface, where a true circle and a 16-gon may
    honestly differ (0.38 LDU at r=20)."""
    rng = np.random.default_rng(seed)
    lo, hi = mesh.reshape(-1, 3).min(0), mesh.reshape(-1, 3).max(0)
    P = rng.uniform(lo, hi, (n, 3))
    keep, inside = [], []
    a, b, c = mesh[:, 0], mesh[:, 1], mesh[:, 2]
    for p in P:
        if _nearest(p, a, b, c) < margin:
            continue
        w = winding(p, mesh)
        keep.append(p)
        inside.append(w > 0.5)
    return np.array(keep), np.array(inside, bool)


def _nearest(p, a, b, c):
    """Distance from p to the nearest triangle."""
    n = np.cross(b - a, c - a)
    nn = np.einsum("ij,ij->i", n, n) + 1e-30
    h = np.einsum("ij,ij->i", p - a, n) / nn
    q = p - h[:, None] * n
    inside = np.ones(len(a), bool)
    best = np.inf
    for s, e in ((a, b), (b, c), (c, a)):
        inside &= np.einsum("ij,ij->i", np.cross(e - s, q - s), n) >= 0
        d = e - s
        k = np.clip(np.einsum("ij,ij->i", p - s, d)
                    / (np.einsum("ij,ij->i", d, d) + 1e-30), 0, 1)
        best = min(best, np.linalg.norm(s + k[:, None] * d - p, axis=1).min())
    if inside.any():
        best = min(best, (np.abs(h) * np.sqrt(nn))[inside].min())
    return best


def disagreements(solid, pts, inside) -> int:
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    bad = 0
    sc = [BRepClass3d_SolidClassifier(s) for s in
          subshapes(solid, TopAbs_ShapeEnum.TopAbs_SOLID)]
    for p, want in zip(pts, inside):
        got = False
        for c in sc:
            c.Perform(gp_Pnt(*map(float, p)), 1e-6)
            got |= c.State() == TopAbs_State.TopAbs_IN
        bad += got != want
    return int(bad)


def convert(part, ldraw_dir, out_dir, limit=SNAP_LDU, hires=False,
            fallback=True, rounds=5):
    if not hires:
        hlr.default_roots = authored_roots      # this process only
    roots = authored_roots(ldraw_dir)
    info = {"part": part, "snap_limit_ldu": limit}
    t0 = time.perf_counter()
    mesh = authored_mesh(part, ldraw_dir)
    pts, inside = probes(mesh)
    info["probe_points"] = len(pts)
    back, sweeps, solid = set(), True, None
    for turn in range(rounds + 1):
        flat = read_part(part, ldraw_dir, sweeps)
        prims = flat["analytic"]
        if turn == rounds:                      # last resort: LDraw's facets
            back = {i for i, q in enumerate(prims) if q.kind in ("cyli", "con")}
        flat["analytic"] = [q for i, q in enumerate(prims) if i not in back]
        for i in sorted(back):
            tri, meta = facets(prims[i], roots)
            flat["tri"] = [*flat["tri"], *tri]
            flat["tri_meta"] = [*flat["tri_meta"], *meta]
        info["snap_moved_ldu"] = snap(flat, limit, prims)
        shape = occt.build_shape(flat)
        crescents = occt.chord_crescents(shape, flat["tri"])
        walls = [q for q in prims if q.kind in ("cyli", "con")]
        info.update(rounds=turn + 1, walls=len(walls), walls_faceted=len(back),
                    sweeps=flat.get("sweeps", 0))
        info.pop("error", None)
        try:
            solid = close(shape, crescents, mesh, info)
            info["probes_wrong"] = disagreements(solid, pts, inside)
            if not info["probes_wrong"]:
                break
            info["error"] = f"{info['probes_wrong']} of {len(pts)} probes wrong"
        except Exception as e:
            info["error"] = f"{type(e).__name__}: {e}"
        solid = None
        if not fallback or turn == rounds:
            break
        edges = free_edges(list(occt._faces_of(shape)), crescents)
        info.setdefault("free_edges_by_round", []).append(len(edges))
        more = {i for i, q in enumerate(prims) if i not in back
                and hasattr(q, "ref") and touching(q, edges)}
        if any(not hasattr(q, "ref") and touching(q, edges) for q in prims):
            sweeps, back, more = False, set(), set()    # indexes shift: restart
        elif not more:
            more = {i for i, q in enumerate(prims) if q.kind in ("cyli", "con")
                    and hasattr(q, "ref")} - back
        back |= more
    if solid is not None:
        write_step(to_mm_zup(solid), out_dir / f"{part}.step", part)
    info["wall_s"] = time.perf_counter() - t0
    u = resource.getrusage(resource.RUSAGE_SELF)
    info["cpu_s"] = u.ru_utime + u.ru_stime
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("part")
    ap.add_argument("--ldraw", default="vendor/ldraw")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--snap", type=float, default=SNAP_LDU)
    ap.add_argument("--hires", action="store_true",
                    help="keep the engine's own p/48-first lookup")
    ap.add_argument("--strict", action="store_true",
                    help="build_shape as the engine has it: no snapping, no "
                         "fallback to facets, p/48 first")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    got = convert(a.part, a.ldraw, a.out, 
                  **({"limit": 0.0, "hires": True, "fallback": False} if a.strict
                     else {"limit": a.snap, "hires": a.hires}))
    (a.out / f"{a.part}.json").write_text(json.dumps(got, indent=1))
    print(json.dumps({k: v for k, v in got.items() if k != "unsure_cells"}),
          "unsure", len(got.get("unsure_cells", [])))
    sys.exit("error" in got)

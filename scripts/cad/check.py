"""Re-import STEP files and measure them, the same way whoever wrote them.

    python scripts/cad/check.py FILE.step ... > rows.json
"""
from __future__ import annotations

import json
import sys
from collections import Counter

from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_ShapeEnum as T
from OCP.TopExp import TopExp, TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape

KINDS = ("plane", "cylinder", "cone", "sphere", "torus")


def _each(shape, kind):
    ex = TopExp_Explorer(shape, kind)
    while ex.More():
        yield ex.Current()
        ex.Next()


def surface_kind(face) -> str:
    k = BRepAdaptor_Surface(TopoDS.Face_s(face)).GetType().name
    k = k.removeprefix("GeomAbs_").lower()
    return k if k in KINDS else "other"


def edge_uses(shape):
    """(free, over): edges on one face only, and on three or more. A seam is
    used twice by its one face, and a degenerate edge (a cone's apex) bounds
    nothing, so neither is free."""
    m = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(shape, T.TopAbs_EDGE, T.TopAbs_FACE, m)
    free = over = 0
    for i in range(1, m.Extent() + 1):
        e = TopoDS.Edge_s(m.FindKey(i))
        if BRep_Tool.Degenerated_s(e):
            continue
        n = m.FindFromIndex(i).Size()
        if n == 1:
            f = TopoDS.Face_s(m.FindFromIndex(i).First())
            free += not BRep_Tool.IsClosed_s(e, f)
        over += n > 2
    return free, over


def measure(path) -> dict:
    r = STEPControl_Reader()
    r.ReadFile(str(path))
    r.TransferRoots()
    shape = r.OneShape()
    solids = [TopoDS.Solid_s(s) for s in _each(shape, T.TopAbs_SOLID)]
    shells = list(_each(shape, T.TopAbs_SHELL))
    free, over = edge_uses(shape)
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, p)
    a = GProp_GProps()
    BRepGProp.SurfaceProperties_s(shape, a)
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box, False, False)
    lo, hi = box.CornerMin(), box.CornerMax()
    faces = Counter(surface_kind(f) for f in _each(shape, T.TopAbs_FACE))
    closed = bool(shells) and all(BRep_Tool.IsClosed_s(s) for s in shells)
    return {"file": str(path), "solids": len(solids), "shells": len(shells),
            "closed": bool(solids) and closed and free == 0,
            "valid": BRepCheck_Analyzer(shape).IsValid(),
            "free_edges": free, "edges_3plus": over,
            "volume_mm3": p.Mass() if solids else None,
            "area_mm2": a.Mass(),
            "bbox_mm": [[round(c, 5) for c in (q.X(), q.Y(), q.Z())] for q in (lo, hi)],
            "faces": dict(faces), "n_faces": sum(faces.values())}


if __name__ == "__main__":
    rows = []
    for f in sys.argv[1:]:
        try:
            rows.append(measure(f))
        except Exception as e:
            rows.append({"file": f, "error": f"{type(e).__name__}: {e}"})
    json.dump(rows, sys.stdout, indent=1)

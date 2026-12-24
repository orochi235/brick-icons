"""Where two STEP solids of one part differ, drawn.

    python scripts/cad/diffsheet.py OUT.png PART=theirs.step,ours.step ...

One row a part: ldraw2solid, ours, and ours colored by how far its surface
is from ldraw2solid's -- white under NEAR, full red at FAR. A boolean cut would
say it in mm3, but OpenCASCADE's returns whole solids for two that nearly
coincide (85543: 97.7 mm3 each way for equal volumes).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from connectors import read  # noqa: E402
from ours import volume  # noqa: E402

SIZE = 420
NEAR, FAR = 0.005, 0.1      # mm
EYE = np.array([0.55, -0.72, 0.42]) / np.linalg.norm([0.55, -0.72, 0.42])


def triangles(shape):
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopLoc import TopLoc_Location
    from brick_icons.occt import _faces_of
    BRepMesh_IncrementalMesh(shape, 0.02, False, 0.2, True)
    out = []
    for f in _faces_of(shape):
        t = BRep_Tool.Triangulation_s(f, TopLoc_Location())
        if t is None:
            continue
        p = np.array([[q.X(), q.Y(), q.Z()] for q in
                      (t.Node(i) for i in range(1, t.NbNodes() + 1))])
        i = np.array([t.Triangle(k).Get() for k in range(1, t.NbTriangles() + 1)]) - 1
        out.append(p[i])
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


def draw(layers, center, scale, eye):
    """[(triangles, rgb)] drawn in order; each layer has its own depth unless
    it is hidden by nothing, so a difference inside the part still shows."""
    right = np.cross([0, 0, 1.0], eye)
    right /= np.linalg.norm(right)
    up = np.cross(eye, right)
    img = np.full((SIZE, SIZE, 3), 255.0)
    for tris, rgb in layers:
        z = np.full((SIZE, SIZE), -np.inf)
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        lit = 0.45 + 0.55 * np.abs(n @ (eye + 0.6 * up - 0.3 * right) / 1.2)
        q = tris - center
        x = SIZE / 2 + scale * (q @ right)
        y = SIZE / 2 - scale * (q @ up)
        d = q @ eye
        for k in range(len(tris)):
            x0, x1 = int(max(0, x[k].min())), int(min(SIZE - 1, x[k].max() + 1))
            y0, y1 = int(max(0, y[k].min())), int(min(SIZE - 1, y[k].max() + 1))
            if x0 > x1 or y0 > y1:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            (ax, bx, cx), (ay, by, cy) = x[k], y[k]
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            u = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
            v = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
            depth = u * d[k][0] + v * d[k][1] + (1 - u - v) * d[k][2]
            box = z[y0:y1 + 1, x0:x1 + 1]
            on = (u >= -0.002) & (v >= -0.002) & (u + v <= 1.002) & (depth > box)
            box[on] = depth[on]
            tone = rgb[k] if np.ndim(rgb) == 2 else np.array(rgb)
            img[y0:y1 + 1, x0:x1 + 1][on] = tone * min(1.0, lit[k])
    return Image.fromarray(img.astype(np.uint8))


def split(tris, size):
    """Long triangles halved until none is over `size`, so a big flat face
    is measured in more than one place."""
    done = []
    while len(tris):
        e = np.linalg.norm(tris - np.roll(tris, -1, axis=1), axis=2)
        big = e.max(axis=1) > size
        done.append(tris[~big])
        tris, k = tris[big], e[big].argmax(axis=1)
        if not len(tris):
            break
        i = np.arange(len(tris))
        a, b, c = tris[i, k], tris[i, (k + 1) % 3], tris[i, (k + 2) % 3]
        m = (a + b) / 2
        tris = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
    return np.concatenate(done)


def distances(tris, other):
    """From each triangle's middle to the other surface, exactly: a point
    whose nearest triangle might lie outside the ones tried is tried again
    with more."""
    from scipy.spatial import cKDTree
    mid = other.mean(axis=1)
    reach = np.linalg.norm(other - mid[:, None], axis=2).max()
    tree, P = cKDTree(mid), tris.mean(axis=1)
    out, todo, k = np.full(len(P), np.inf), np.arange(len(P)), 24
    while len(todo):
        k = min(k, len(other))
        step = max(1, 96000 // k)
        for at in range(0, len(todo), step):
            i = todo[at:at + step]
            r, near = tree.query(P[i], k=k)
            r, near = r.reshape(len(i), k), near.reshape(len(i), k)
            out[i] = _to_triangles(P[i], other[near])
            todo[at:at + step] = np.where(out[i] > r[:, -1] - reach, i, -1)
        todo = todo[todo >= 0] if k < len(other) else todo[:0]
        k *= 4
    return out


def _to_triangles(P, near):
    """From each point to the nearest of its own row of triangles."""
    p, a, b, c = P[:, None], near[:, :, 0], near[:, :, 1], near[:, :, 2]
    n = np.cross(b - a, c - a)
    nn = (n * n).sum(-1) + 1e-30
    h = ((p - a) * n).sum(-1) / nn
    q = p - h[..., None] * n                    # the point on the plane
    inside, best = np.ones(h.shape, bool), np.full(len(P), np.inf)
    for s, e in ((a, b), (b, c), (c, a)):
        d = e - s
        inside &= (np.cross(d, q - s) * n).sum(-1) >= 0
        k = np.clip(((p - s) * d).sum(-1) / ((d * d).sum(-1) + 1e-30), 0, 1)
        best = np.minimum(best, np.linalg.norm(s + k[..., None] * d - p, axis=-1).min(1))
    return np.minimum(best, np.where(inside, np.abs(h) * np.sqrt(nn), np.inf).min(1))


def row(name, theirs, ours, eye=EYE):
    if not (theirs and ours):                   # only one tool made a solid
        who, path = ("ldraw2solid", theirs) if theirs else ("ours", ours)
        shape = read(path)
        t = triangles(shape)
        P = t.reshape(-1, 3)
        return [(f"{name}  {who} only  {volume(shape):.2f} mm3",
                 draw([(t, (215, 200, 150))], (P.min(0) + P.max(0)) / 2,
                      0.86 * SIZE / np.linalg.norm(np.ptp(P, axis=0)), eye))]
    a, b = read(theirs), read(ours)
    ta = triangles(a)
    tb = triangles(b)
    box = ta.reshape(-1, 3)
    center = (box.min(0) + box.max(0)) / 2
    scale = 0.86 * SIZE / np.linalg.norm(np.ptp(box, axis=0))
    panels = [(f"{name}  ldraw2solid  {volume(a):.2f} mm3",
               draw([(ta, (215, 200, 150))], center, scale, eye))]
    grain = np.linalg.norm(np.ptp(box, axis=0)) / 25
    fine, other = split(tb, grain), split(ta, grain)
    far, back = distances(fine, other), distances(other, fine)
    k = np.clip((far - NEAR) / (FAR - NEAR), 0, 1)[:, None] ** 0.5
    tone = (1 - k) * np.array([245, 245, 245]) + k * np.array([215, 25, 25])
    worst = max(far.max(), back.max())
    panels += [(f"{name}  ours  {volume(b):.2f} mm3",
                draw([(tb, (215, 200, 150))], center, scale, eye)),
               (f"{name}  ours, red where they differ (max {worst:.3f} mm)",
                draw([(fine, tone)], center, scale, eye))]
    print(f"{name}: surfaces at most {worst:.4f} mm apart; "
          f"{(far > NEAR).mean():.0%} of ours is over {NEAR} mm off")
    return panels


def sheet(title, rows, path):
    font = ImageFont.load_default(15)
    w = max(SIZE * max(map(len, rows)), int(font.getlength(title)) + 16)
    im = Image.new("RGB", (w, 34 + len(rows) * (SIZE + 24)), "white")
    d = ImageDraw.Draw(im)
    d.text((8, 8), title, fill="black", font=font)
    for r, panels in enumerate(rows):
        for c, (label, p) in enumerate(panels):
            y = 34 + r * (SIZE + 24)
            im.paste(p, (c * SIZE, y + 24))
            d.text((c * SIZE + 8, y + 4), label, fill="black", font=font)
    im.save(path)


if __name__ == "__main__":
    rows = []
    for spec in sys.argv[2:]:
        part, files = spec.split("=")
        rows.append(row(part, *files.split(",")))
    sheet("STEP solids, ldraw2solid against brick-icons; each re-imported and meshed",
          rows, sys.argv[1])

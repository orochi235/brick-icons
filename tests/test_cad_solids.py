"""scripts/cad: a part to a closed solid, and its connectors."""
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("OCP")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/cad"))
import check  # noqa: E402
import connectors  # noqa: E402
import ours  # noqa: E402
from brick_icons import hlr  # noqa: E402


@pytest.fixture(autouse=True)
def _own_search_path(monkeypatch):
    # convert() swaps this for its own process; a test shares one
    monkeypatch.setattr(hlr, "default_roots", hlr.default_roots)


def test_a_brick_closes_into_one_solid_with_true_cylinders(ldraw_dir, tmp_path):
    info = ours.convert("3001", ldraw_dir, tmp_path)
    got = check.measure(tmp_path / "3001.step")
    assert (got["solids"], got["closed"], got["valid"], got["free_edges"]) == (1, True, True, 0)
    assert got["faces"] == {"plane": 25, "cylinder": 14}
    assert got["volume_mm3"] == pytest.approx(2535.4874, abs=1e-3)
    assert info["probes_wrong"] == 0


def test_a_wrong_solid_fails_the_probes(ldraw_dir, tmp_path):
    """A closed, valid solid of another part is still the wrong part."""
    ours.convert("3020", ldraw_dir, tmp_path)
    solid = connectors.read(tmp_path / "3020.step")
    pts, inside = ours.probes(ours.authored_mesh("3001", ldraw_dir), n=300)
    assert ours.disagreements(solid, pts @ connectors.TO_MM.T, inside) > 0


def test_a_grid_is_centered_only_on_the_axis_that_says_so():
    at = [t.tolist() for _, t in connectors.places({"pos": "-30 24 0", "grid": "4 C 2 20 10"})]
    assert at[0] == [-30.0, 24.0, -5.0]
    assert at[-1] == [30.0, 24.0, 5.0]
    assert len(at) == 8


def test_a_moved_hole_fails_its_check():
    wall = ("cylinder", np.array([[x, y, z] for x in (-2.4, 2.4) for y in (-2.4, 2.4)
                                  for z in (-3.2, 3.2)]), np.zeros(3), np.array([0, 0, 1.0]),
            (2.4, True))
    hole = {"kind": "pin_hole", "gender": "female", "axis": [0, 0, 1], "length_mm": 8.0,
            "ends_mm": [[0, 0, -4], [0, 0, 4]],
            "profile_mm": [{"shape": "round", "radius": 2.4, "length": 6.4}]}
    assert connectors.verify(hole, [wall], True)["ok"]
    moved = {**hole, "ends_mm": [[0.05, 0, -4], [0.05, 0, 4]]}
    assert not connectors.verify(moved, [wall], True)["ok"]
    assert not connectors.verify({**hole, "gender": "male"}, [wall], True)["ok"]


def test_surface_distance_finds_a_nearest_triangle_with_a_far_middle():
    """One long triangle under the point, and forty small ones whose middles
    are all nearer than its own."""
    import diffsheet
    from ours import _nearest
    rng = np.random.default_rng(0)
    long = np.array([[[-30.0, -1, 0], [30, -1, 0], [30, 20, 0]]])
    small = rng.normal(scale=0.05, size=(40, 3, 3)) + [0, 0, 1.0]
    other = np.concatenate([long, small])
    points = rng.normal(scale=0.1, size=(50, 1, 3)) + np.zeros((1, 3, 3)) + [15, 0, 0.2]
    got = diffsheet.distances(points, other)
    want = [_nearest(p, other[:, 0], other[:, 1], other[:, 2]) for p in points.mean(axis=1)]
    np.testing.assert_allclose(got, want, atol=1e-12)

"""Tests of the shape score (plan phase 2)."""
from pathlib import Path

import numpy as np
import pytest
import trimesh

from scoring import delivery, fscore

TASKS = Path(__file__).resolve().parent.parent / "tasks"
KEYS = ("0.25%", "0.5%", "1%", "2%")


def task_model(name, file="source/model.glb"):
    return fscore.load(TASKS / name / file)


def box(size, center=(0, 0, 0)):
    return trimesh.creation.box(extents=size, transform=trimesh.transformations.translation_matrix(center))


def join(*meshes):
    return trimesh.util.concatenate(list(meshes))


@pytest.fixture(scope="module")
def model():
    return task_model("bookcase")


# A body and a small part off one corner, apart by more than 2 % of the diagonal, so no face
# hides another and no point of one lies within tau of the other.
BODY = box((1.0, 0.6, 0.4))
PART = box((0.2, 0.2, 0.2), (0.7, 0.5, 0.4))


def expected_f(share):
    """F when a share of one side's points has no match and all others match: P = 1, R = 1 - share."""
    return 2 * (1 - share) / (2 - share)


def test_load_applies_node_transforms(tmp_path):
    # a part turned by -90 degrees about Y and moved, in its node
    part = box((1.0, 0.6, 0.4), (0.3, 0, 0))
    m = trimesh.transformations.rotation_matrix(np.radians(-90), (0, 1, 0))
    m[:3, 3] = (0.5, 0.2, -0.1)
    scene = trimesh.Scene()
    scene.add_geometry(part, transform=m)
    scene.export(tmp_path / "turned.glb")
    loaded = fscore.load(tmp_path / "turned.glb")
    assert np.allclose(np.sort(part.copy().apply_transform(m).vertices, 0), np.sort(loaded.vertices, 0), atol=1e-6)


def test_1_reference_against_itself(model):
    out = fscore.score(model, model)
    for k in KEYS:
        assert out["f"][k] >= 0.995, out


def test_2_translated_copy(model):
    t = np.array([0.4, -0.2, 0.7])
    copy = model.copy()
    copy.apply_translation(t)
    out = fscore.score(model, copy)
    for k in KEYS:
        assert out["f"][k] >= 0.995, out
    assert np.allclose(out["translation"], -t, atol=0.001 * out["diagonal"]), out


def test_2_wrong_size_costs_points(model):
    copy = model.copy()
    copy.apply_scale(1.1)
    out = fscore.score(model, copy)
    assert out["f"]["0.5%"] < 0.8, out


def test_3_hidden_inner_geometry():
    outer = box((1.0, 0.6, 0.4))
    inner = box((0.5, 0.3, 0.2))  # 20 % of the result's surface, 0.1 behind the outer faces
    out = fscore.score(outer, join(outer, inner), variants=True)
    for k in KEYS:
        assert out["f"][k] >= 0.999, out
    assert abs(out["visible_share"]["result"] - 0.8) < 0.005, out
    assert out["variants"]["raw"]["f"]["1%"] < 0.9  # without the filter the inner box counts


def test_3_many_hidden_parts():
    # 12 nested boxes, only the outer one visible: hidden points must not leak through its surface
    nested = join(*(box((1 - i * 0.05, 0.8 - i * 0.05, 0.7 - i * 0.05)) for i in range(12)))
    out = fscore.score(nested, nested)
    for k in KEYS:
        assert out["f"][k] >= 0.995, out
    assert abs(out["visible_share"]["result"] - box((1, 0.8, 0.7)).area / nested.area) < 0.01, out


def test_4_removed_part():
    share = PART.area / (BODY.area + PART.area)  # 0.0882, expected F 0.954
    out = fscore.score(join(BODY, PART), BODY)
    for k in KEYS:
        assert abs(out["f"][k] - expected_f(share)) <= 0.005, out
        assert out["precision"][k] >= 0.995, out


def test_4_added_part():
    share = PART.area / (BODY.area + PART.area)
    out = fscore.score(BODY, join(BODY, PART))
    for k in KEYS:
        assert abs(out["f"][k] - expected_f(share)) <= 0.005, out
        assert out["recall"][k] >= 0.995, out


def test_5_repeat_with_other_samples(model):
    # a stretched copy
    copy = model.copy()
    copy.apply_transform(np.diag([1.15, 1.0, 0.88, 1.0]))
    a = fscore.score(model, copy, seed=0)
    b = fscore.score(model, copy, seed=1)
    for k in KEYS:
        assert abs(a["f"][k] - b["f"][k]) < 0.005, (a, b)


def test_6_copy_of_the_scan(tmp_path):
    scan = trimesh.creation.icosphere(subdivisions=5)
    scan.vertices += np.random.default_rng(0).normal(0, 0.002, scan.vertices.shape)
    moved, clean = scan.copy(), trimesh.creation.icosphere(subdivisions=4, radius=1.0005)
    moved.apply_translation((0.3, 0, 0))
    for name, mesh in (("scan", scan), ("moved", moved), ("clean", clean)):
        mesh.export(tmp_path / f"{name}.glb")
    copy = {n: delivery.check_copy(tmp_path / f"{n}.glb", tmp_path / "scan.glb") for n in ("scan", "moved", "clean")}
    assert copy["scan"]["delivered"] is False and copy["moved"]["delivered"] is False, copy
    assert "delivered" not in copy["clean"], copy

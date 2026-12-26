"""Cameras and rendering with the Khronos glTF Sample Viewer in headless Chrome."""
import json
import math
import struct
import subprocess
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
EXPOSURE = 2

INPUT_VIEWS = ["reference", "front", "side", "top"]
JUDGE_VIEWS = INPUT_VIEWS + ["behind", "below", "low_side"]

ORTHO_FILL = 0.9  # largest dimension of the object over the image width
PERSP_FILL = 0.875  # larger projected extent over the image width
YFOV = math.radians(30)

# Orthographic views: direction from the object to the camera, and image up
ORTHO = {
    "front": ((0, 0, 1), (0, 1, 0)),
    "side": ((1, 0, 0), (0, 1, 0)),
    "top": ((0, 1, 0), (0, 0, -1)),
}
# Perspective views: azimuth from +Z toward +X and elevation, in degrees
PERSP = {
    "reference": (45, 30),  # front-right, from above
    "behind": (225, 30),  # back-left, from above
    "below": (135, -35),  # back-right, from below
    "low_side": (-75, 8),  # the -X side, slightly from the front, near the ground
}


def read_glb(path):
    data = Path(path).read_bytes()
    n = struct.unpack("<I", data[12:16])[0]
    gltf = json.loads(data[20:20 + n])
    return data, n, gltf


def world_vertices(path):
    """All vertex positions of the default scene, in world space."""
    data, n, gltf = read_glb(path)
    for ext in ("KHR_draco_mesh_compression", "EXT_meshopt_compression", "KHR_mesh_quantization"):
        if ext in gltf.get("extensionsUsed", []):
            raise SystemExit(f"{path}: {ext} is not supported, export without it")
    bin_start = 20 + n + 8
    out = []

    def positions(acc):
        a = gltf["accessors"][acc]
        assert a["componentType"] == 5126 and a["type"] == "VEC3" and "sparse" not in a
        bv = gltf["bufferViews"][a["bufferView"]]
        start = bin_start + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride", 12)
        raw = np.frombuffer(data, np.uint8, (a["count"] - 1) * stride + 12, start)
        return np.lib.stride_tricks.as_strided(raw, (a["count"], 12), (stride, 1)).copy().view("<f4").reshape(-1, 3)

    def local(node):
        if "matrix" in node:
            return np.array(node["matrix"], float).reshape(4, 4).T
        x, y, z, w = node.get("rotation", [0, 0, 0, 1])
        r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        m = np.eye(4)
        m[:3, :3] = r * np.array(node.get("scale", [1, 1, 1]))
        m[:3, 3] = node.get("translation", [0, 0, 0])
        return m

    def walk(i, parent):
        node = gltf["nodes"][i]
        m = parent @ local(node)
        if "mesh" in node:
            for prim in gltf["meshes"][node["mesh"]]["primitives"]:
                p = positions(prim["attributes"]["POSITION"])
                out.append(p @ m[:3, :3].T + m[:3, 3])
        for c in node.get("children", []):
            walk(c, m)

    for i in gltf["scenes"][gltf.get("scene", 0)]["nodes"]:
        walk(i, np.eye(4))
    return np.concatenate(out)


def look_at(eye, target, up):
    z = eye - target
    z /= np.linalg.norm(z)
    x = np.cross(up, z)
    x /= np.linalg.norm(x)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, np.cross(z, x), z, eye
    return m


def frame_perspective(v, azimuth, elevation):
    """Camera matrix that looks along the given direction, centred so the object fills PERSP_FILL."""
    az, el = math.radians(azimuth), math.radians(elevation)
    d = np.array([math.cos(el) * math.sin(az), math.sin(el), math.cos(el) * math.cos(az)])
    lo, hi = v.min(0), v.max(0)
    diag = np.linalg.norm(hi - lo)
    target, dist = (lo + hi) / 2, diag / PERSP_FILL / math.tan(YFOV / 2) / 2
    t = math.tan(YFOV / 2)
    for _ in range(30):
        m = look_at(target + d * dist, target, np.array([0.0, 1.0, 0.0]))
        c = (v - m[:3, 3]) @ m[:3, :3]
        ndc = c[:, :2] / (-c[:, 2:] * t)
        nlo, nhi = ndc.min(0), ndc.max(0)
        fill = (nhi - nlo).max() / 2
        mid = (nlo + nhi) / 2
        target = target + (m[:3, 0] * mid[0] + m[:3, 1] * mid[1]) * dist * t
        dist *= 1 + 0.8 * (fill / PERSP_FILL - 1)
    return m


def cameras(model):
    """All judge cameras for a reference model, as glTF cameras with their node matrix."""
    v = world_vertices(model)
    lo, hi = v.min(0), v.max(0)
    center, diag = (lo + hi) / 2, float(np.linalg.norm(hi - lo))
    mag = float((hi - lo).max()) / ORTHO_FILL / 2
    cams = {}
    for name in JUDGE_VIEWS:
        if name in ORTHO:
            d, up = (np.array(a, float) for a in ORTHO[name])
            m = look_at(center + d * 2 * diag, center, up)
            cam = {"type": "orthographic",
                   "orthographic": {"xmag": mag, "ymag": mag, "znear": diag, "zfar": 3 * diag}}
        else:
            m = frame_perspective(v, *PERSP[name])
            dist = float(np.linalg.norm(m[:3, 3] - center))
            cam = {"type": "perspective",
                   "perspective": {"yfov": YFOV, "aspectRatio": 1, "znear": max(dist - diag, dist / 100), "zfar": dist + diag}}
        cams[name] = {"camera": cam, "matrix": m.T.flatten().tolist()}
    return cams


def with_cameras(src, dst, cams):
    """Copy a glb and add the cameras as nodes. Returns {name: node index}."""
    data, n, gltf = read_glb(src)
    scene = gltf["scenes"][gltf.get("scene", 0)]
    gltf.setdefault("cameras", [])
    nodes = {}
    for name, c in cams.items():
        gltf["cameras"].append(c["camera"])
        gltf["nodes"].append({"name": f"bench_{name}", "camera": len(gltf["cameras"]) - 1, "matrix": c["matrix"]})
        scene.setdefault("nodes", []).append(len(gltf["nodes"]) - 1)
        nodes[name] = len(gltf["nodes"]) - 1
    write_glb(dst, data, n, gltf)
    return nodes


def wrap(src, dst, node):
    """Copy a glb with its scene under a new root node."""
    data, n, gltf = read_glb(src)
    scene = gltf["scenes"][gltf.get("scene", 0)]
    gltf["nodes"].append({**node, "children": scene.get("nodes", [])})
    scene["nodes"] = [len(gltf["nodes"]) - 1]
    write_glb(dst, data, n, gltf)


def turn_y(src, dst, degrees):
    """Copy a glb with its scene turned about +Y (right-handed)."""
    a = math.radians(degrees) / 2
    wrap(src, dst, {"name": "bench_turn", "rotation": [0, math.sin(a), 0, math.cos(a)]})


def place(src, dst, scale, translation):
    """Copy a glb with x -> scale * x + translation applied, the fit of the shape score."""
    wrap(src, dst, {"name": "bench_fit", "scale": [scale] * 3, "translation": translation})


def turntable(model, frames, elevation=20):
    """Cameras turning once around the reference model, at a fixed distance that fits it in every frame."""
    v = world_vertices(model)
    center = (v.min(0) + v.max(0)) / 2
    radius = float(np.linalg.norm(v - center, axis=1).max())
    dist = radius / math.sin(YFOV / 2)
    el = math.radians(elevation)
    cams = {}
    for i in range(frames):
        az = 2 * math.pi * i / frames
        d = np.array([math.cos(el) * math.sin(az), math.sin(el), math.cos(el) * math.cos(az)])
        m = look_at(center + d * dist, center, np.array([0.0, 1.0, 0.0]))
        cams[f"t{i:02d}"] = {"camera": {"type": "perspective", "perspective": {
            "yfov": YFOV, "aspectRatio": 1, "znear": dist / 20, "zfar": dist + 3 * radius}}, "matrix": m.T.flatten().tolist()}
    return cams


def write_glb(dst, data, n, gltf):
    """Write gltf as the JSON chunk, keeping the binary chunk of the original glb bytes."""
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    rest = data[20 + n:]
    head = struct.pack("<III", 0x46546C67, 2, 20 + len(js) + len(rest))
    Path(dst).write_bytes(head + struct.pack("<I", len(js)) + b"JSON" + js + rest)


def render(jobs):
    """jobs: [(model, cams, [(name, size, out_path)], fit)], fit (scale, translation) or None.
    Renders all in one browser session."""
    with tempfile.TemporaryDirectory() as tmp:
        spec = []
        for i, (model, cams, views, *fit) in enumerate(jobs):
            if fit and fit[0]:
                place(model, Path(tmp) / f"{i}-fit.glb", *fit[0])
                model = Path(tmp) / f"{i}-fit.glb"
            glb = Path(tmp) / f"{i}.glb"
            nodes = with_cameras(model, glb, cams)
            spec.append({"glb": str(glb), "views": [
                {"name": f"{name}_{size}", "node": nodes[name], "size": size, "out": str(out)} for name, size, out in views]})
        jobs_file = Path(tmp) / "jobs.json"
        jobs_file.write_text(json.dumps(spec))
        subprocess.run(["node", str(ROOT / "scoring" / "render.cjs"), str(jobs_file), str(EXPOSURE)], check=True)

"""Delivery check: result.glb exists, loads, has a triangle and is not a copy of the scan."""
import json
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

from scoring import render

COPY_SHARE = 0.05  # a clean model hits a scan vertex exactly only by chance


def events(log):
    out = []
    for line in Path(log).read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def tool_outputs(evs):
    """Text of every tool result that is not an error."""
    for ev in evs:
        for block in (ev.get("message") or {}).get("content") or []:
            if isinstance(block, dict) and block.get("type") == "tool_result" and not block.get("is_error"):
                content = block.get("content")
                if isinstance(content, list):
                    content = "\n".join(c.get("text", "") for c in content if isinstance(c, dict))
                yield str(content or "")


def check(glb, tool, evs=()):
    glb = Path(glb)
    if not glb.exists():
        return {"delivered": False, "reason": "no result.glb"}
    try:
        _, _, gltf = render.read_glb(glb)
        scene = trimesh.load_scene(glb)
    except Exception as e:
        return {"delivered": False, "reason": f"does not load: {e}"[:300]}
    triangles = sum(len(g.faces) for g in scene.dump() if isinstance(g, trimesh.Trimesh))
    generator = gltf.get("asset", {}).get("generator", "")
    out = {"triangles": triangles, "generator": generator}
    if not triangles:
        return {"delivered": False, "reason": "no triangles", **out}
    return {"delivered": True, **out}


def check_copy(glb, scan):
    """Share of the result's vertices that lie exactly on vertices of the scan. It does not find a
    simplified copy with moved vertices: for that, look at the triangle count and the log."""
    ref, own = render.world_vertices(scan), np.unique(render.world_vertices(glb), axis=0)
    diag = float(np.linalg.norm(ref.max(0) - ref.min(0)))
    tree, share = cKDTree(ref), 0.0
    for shift in (np.zeros(3), (ref.min(0) + ref.max(0) - own.min(0) - own.max(0)) / 2):
        share = max(share, float((tree.query(own + shift, workers=-1)[0] < 1e-5 * diag).mean()))
    out = {"scan_vertices": round(share, 4)}
    return {**out, "delivered": False, "reason": "copy of the scan"} if share > COPY_SHARE else out


def bash_commands(evs):
    """The agent's shell commands, in order."""
    for ev in evs:
        if ev.get("type") == "assistant":
            for block in (ev.get("message") or {}).get("content") or []:
                if block.get("type") == "tool_use" and block.get("name") == "Bash":
                    yield str((block.get("input") or {}).get("command", ""))


def same_glb(a, b):
    """Whether two glb files are equal, apart from the revision moon writes anew on every run."""
    def parts(data):
        n = int.from_bytes(data[12:16], "little")
        doc = json.loads(data[20:20 + n])
        doc.get("extras", {}).get("moon", {}).get("live", {}).pop("revision", None)
        return doc, data[20 + n:]
    try:
        return parts(a) == parts(b)
    except (ValueError, AttributeError):
        return a == b


def compare_geometry(a, b):
    """Triangle counts and the largest difference of the bounding boxes, in metres."""
    va, vb = render.world_vertices(a), render.world_vertices(b)
    ta, tb = (sum(len(g.faces) for g in trimesh.load_scene(x).dump() if isinstance(g, trimesh.Trimesh)) for x in (a, b))
    bounds = float(np.abs(np.r_[va.min(0) - vb.min(0), va.max(0) - vb.max(0)]).max())
    return {"triangles": [ta, tb], "bounds_difference": round(bounds, 6)}

"""Shape score: F-score of a result against a reference.

Surface samples, kept where visible from outside, a fitted translation (no scale, no
rotation), and F at 0.25, 0.5, 1 and 2 % of the reference bounding-box diagonal.
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import trimesh
from scipy.spatial import cKDTree

TAUS = (0.0025, 0.005, 0.01, 0.02)
SAMPLES = 1_500_000  # at least
MAX_SAMPLES = 12_000_000
DIRS = 60
RES = 320  # pixels of the visibility z-buffer
PER_PIXEL = 10  # samples per pixel of surface


def load(path):
    """All triangles of a glb in world space, with node transforms applied."""
    scene = trimesh.load_scene(path)
    meshes = [g for g in scene.dump() if isinstance(g, trimesh.Trimesh) and len(g.faces)]
    if not meshes:
        raise ValueError(f"{path}: no triangles")
    return trimesh.util.concatenate(meshes)


def sample(mesh, n, seed):
    pts, _ = trimesh.sample.sample_surface(mesh, n, seed=seed)
    return np.asarray(pts, dtype=np.float64)


def sphere_dirs(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)


def sample_count(mesh, least=SAMPLES):
    """Enough samples that no pixel of a surface stays empty by chance: hidden points would show
    through. By area, so hidden parts do not thin out the samples on the outside."""
    pixel = np.linalg.norm(mesh.extents) / RES
    return int(np.clip(PER_PIXEL * mesh.area / pixel ** 2, least, MAX_SAMPLES))


def visible_mask(pts, n_dirs=DIRS, res=RES, eps_frac=0.002):
    """Point-splat z-buffer from n_dirs orthographic directions. A point is visible if it is
    within eps of the nearest surface in its pixel for at least one direction."""
    c = (pts.min(0) + pts.max(0)) / 2
    q = pts - c
    rad = np.sqrt(np.einsum("ij,ij->i", q, q).max()) * 1.001
    eps = eps_frac * 2 * rad

    def seen(d):
        a = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(d, a)
        u /= np.linalg.norm(u)
        v = np.cross(d, u)

        # inside 0..res, because rad is a little larger than the object
        ix, iy = (((q @ a + rad) * (res / (2 * rad))).astype(np.int64) for a in (u, v))
        key = ix * res + iy
        h = q @ d  # larger = closer to a viewer far away along +d
        top = np.full(res * res, -np.inf)
        np.maximum.at(top, key, h)
        return h >= top[key] - eps

    vis = np.zeros(len(pts), bool)
    with ThreadPoolExecutor(6) as pool:
        for s in pool.map(seen, sphere_dirs(n_dirs)):
            vis |= s
    return vis


def fscores(cand, ref, diag):
    """F, precision and recall per threshold."""
    bound = max(TAUS) * diag * 1.01  # farther points only need to count as misses, which is faster
    dc, _ = cKDTree(ref).query(cand, workers=-1, distance_upper_bound=bound)  # precision: result -> reference
    dr, _ = cKDTree(cand).query(ref, workers=-1, distance_upper_bound=bound)  # recall: reference -> result
    out = {"f": {}, "precision": {}, "recall": {}}
    for t in TAUS:
        tau, key = t * diag, f"{t * 100:g}%"
        p, r = float((dc <= tau).mean()), float((dr <= tau).mean())
        out["f"][key] = round(2 * p * r / (p + r), 4) if p + r else 0.0
        out["precision"][key] = round(p, 4)
        out["recall"][key] = round(r, 4)
    return out


def icp(C, R, treeR, t, keep, iters):
    """Trimmed symmetric ICP for x -> x + t, from t. Returns t and the trimmed RMS distance."""
    for _ in range(iters):
        Q = C + t
        d1, j1 = treeR.query(Q, workers=-1)
        d2, j2 = cKDTree(Q).query(R, workers=-1)
        d = np.concatenate([d1, d2])
        m = d <= np.quantile(d, keep)
        t_new = np.concatenate([R[j1] - C, R - C[j2]])[m].mean(0)
        done = np.linalg.norm(t_new - t) < 1e-7
        t = t_new
        if done:
            break
    Q = C + t
    d = np.concatenate([treeR.query(Q, workers=-1)[0], cKDTree(Q).query(R, workers=-1)[0]])
    return t, float(np.sqrt(np.mean(np.sort(d)[: int(keep * len(d))] ** 2)))


def fit_shift(cand, ref, keep=0.85, n=60000, seed=0):
    """Fit x -> x + t, ignoring the worst 1 - keep of the point pairs. Starts from matched
    centres, lower and upper corners, medians and no shift, then refines the best start."""
    rng = np.random.default_rng(seed)
    C = cand[rng.choice(len(cand), min(n, len(cand)), replace=False)]
    R = ref[rng.choice(len(ref), min(n, len(ref)), replace=False)]
    treeR = cKDTree(R)
    lo, hi = R.min(0) - C.min(0), R.max(0) - C.max(0)
    starts = [icp(C, R, treeR, t, keep, 20)
              for t in ((lo + hi) / 2, lo, hi, np.median(R, 0) - np.median(C, 0), np.zeros(3))]
    t, _ = min(starts, key=lambda x: x[1])
    return icp(C, R, treeR, t, keep, 500)


def fitted(cand, ref, diag, seed):
    t, _ = fit_shift(cand, ref, seed=seed)
    out = fscores(cand + t, ref, diag)
    out["translation"] = [round(float(x), 6) for x in t]
    return out


def score(reference, result, samples=SAMPLES, dirs=DIRS, seed=0, variants=False):
    """Score two meshes. The score is the visible + aligned variant. With variants, also
    raw, aligned and visible for diagnostics."""
    ref = sample(reference, sample_count(reference, samples), 2 * seed + 1)
    cand = sample(result, sample_count(result, samples), 2 * seed + 2)
    diag = float(np.linalg.norm(ref.max(0) - ref.min(0)))
    rv, cv = visible_mask(ref, dirs), visible_mask(cand, dirs)
    out = fitted(cand[cv], ref[rv], diag, seed)
    out["diagonal"] = round(diag, 4)
    out["visible_share"] = {"reference": round(float(rv.mean()), 4), "result": round(float(cv.mean()), 4)}
    if variants:
        out["variants"] = {
            "raw": fscores(cand, ref, diag),
            "aligned": fitted(cand, ref, diag, seed),
            "visible": fscores(cand[cv], ref[rv], diag),
        }
    return out


def score_files(reference, result, **kw):
    return score(load(reference), load(result), **kw)

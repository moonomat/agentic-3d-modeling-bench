"""Procedural wood textures (numpy only, no image input). All noise is made in
Fourier space, so every map tiles seamlessly.  U = along the grain."""
import numpy as np

def noise(h, w, sy, sx, rng, power=0.0):
    """Periodic gaussian noise, feature size sy, sx in pixels, unit variance."""
    f = np.fft.rfft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None]
    f *= np.exp(-2 * ((fy * sy) ** 2 + (fx * sx) ** 2) * 2.0)
    f[0, 0] = 0
    n = np.fft.irfft2(f, (h, w))
    return n / n.std()

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def mix(a, b, t): return a * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]

def normal_map(height, strength):
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    n = np.dstack([-dx, -dy, np.ones_like(dx)])          # row 0 = v 0 (Blender order)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * .5 + .5

def solid_wood(base, w=2048, h=1024, size=(1.2, 0.3), seed=1, contrast=1.0):
    """Stained, straight grained hardwood with short dark pores. size in metres."""
    r = np.random.default_rng(seed)
    px, py = w / size[0] / 1000, h / size[1] / 1000       # pixels per mm
    y = np.arange(h)[:, None] / h
    # growth bands running along the board, gently wandering
    warp = noise(h, w, 30 * py, 260 * px, r) * .55 + noise(h, w, 9 * py, 90 * px, r) * .13
    band = .5 + .5 * np.sin(2 * np.pi * (y * 26 + warp * 1.6))
    fib = noise(h, w, .35 * py, 22 * px, r) * .6 + noise(h, w, .9 * py, 60 * px, r) * .5
    blot = noise(h, w, 16 * py, 70 * px, r) * .7 + noise(h, w, 45 * py, 160 * px, r) * .7
    pores = smooth(1.75, 3.0, noise(h, w, .32 * py, 8 * px, r) + .40 * noise(h, w, 9 * py, 40 * px, r))
    base = np.array(base, float)
    c = np.broadcast_to(base, (h, w, 3)).copy()
    k = 1 + contrast * (.045 * fib + .055 * blot - .07 * band)
    c = c * k[..., None]
    c = mix(c, base * [.86, .84, .88], smooth(.4, 2.2, blot) * .35 * contrast)   # greyish stain clouds
    c = mix(c, base * [1.10, .97, .80], smooth(.5, 2.2, -blot) * .35 * contrast) # warmer amber zones
    c = mix(c, base * [.58, .55, .56], pores * .5)
    hgt = .5 * fib - 2.2 * pores
    rough = .44 + .03 * fib + .03 * blot + .16 * pores
    return np.clip(c, 0, 255) / 255, np.clip(rough, .2, .9), normal_map(hgt, .07)

def plywood(base, size, seams, ppm=1800, seed=7, with_knots=False, rings=1.35):
    """Rotary cut veneer, one sheet per bay: ragged growth contours with pale
    edges, smoky clouds and a few knots.  U = x (grain), V = height."""
    h = int(size[1] * ppm / 1) // 2 * 2; w = int(size[0] * ppm) // 2 * 2
    r = np.random.default_rng(seed); mm = ppm / 1000
    base = np.array(base, float)
    out = np.zeros((h, w, 3)); hg = np.zeros((h, w)); ro = np.zeros((h, w))
    knots = {1: [(.36, .80), (.28, .45), (.42, .30)], 2: [(.66, .86), (.68, .52), (.31, .62)],
             3: [], 0: [], 4: []}
    n = len(seams) - 1
    for i in range(n):
        a, b = int(round(seams[i] * ppm)), int(round(seams[i + 1] * ppm)); b = min(b, h); m = b - a
        X, Y = np.meshgrid(np.arange(w) / w * size[0], np.arange(m) / ppm)
        H = m / ppm
        # height field of the log surface: contour lines = growth ring edges
        f = .95 * noise(m, w, 190 * mm, 520 * mm, r) + .26 * noise(m, w, 60 * mm, 190 * mm, r) \
            + .050 * noise(m, w, 9 * mm, 50 * mm, r) + .022 * noise(m, w, 2.5 * mm, 22 * mm, r)
        dark = np.zeros((m, w))
        for kx, ky in knots.get(i, []) if with_knots else []:
            dx, dy = (X - kx * size[0]), (Y - ky * H)
            wob = .35 * noise(m, w, 14 * mm, 40 * mm, r)
            d = np.sqrt((dx / .040) ** 2 + (dy / .026) ** 2) * (1 + .4 * wob) + .02
            f += 1.5 * np.exp(-d * d / 2.5)
            sw = .5 + .5 * np.sin(d * 12 + 7 * wob)   # swirling rings
            dark += np.exp(-d * d * .9) * (.38 + .35 * sw) + .9 * np.exp(-d * d * 26)
        p = f * rings + .3
        ph = p - np.floor(p)                              # sawtooth: one ragged edge per ring
        edge = np.exp(-ph / .045) * smooth(0, .006, ph)   # thin pale line at the edge
        late = np.exp(-(1 - ph) / .22)                    # darker latewood before it
        fib = noise(m, w, .5 * mm, 26 * mm, r); smoke = noise(m, w, 40 * mm, 75 * mm, r)
        fine = noise(m, w, 1.2 * mm, 1.2 * mm, r)
        pores = smooth(2.3, 3.3, noise(m, w, .5 * mm, 5 * mm, r))
        amp = .30 + .75 * smooth(-1, 1, noise(m, w, 110 * mm, 240 * mm, r))
        c = np.broadcast_to(base * (1 + .035 * r.standard_normal()), (m, w, 3)).copy()
        c *= (1 + .022 * fib + .035 * smoke + .010 * fine)[..., None]
        c = mix(c, base * [1.12, .98, .80], smooth(.2, 1.8, -smoke) * .30)
        c = mix(c, base * [.86, .86, .93], smooth(.2, 1.8, smoke) * .30)
        c = mix(c, base * [.86, .80, .76], late * .55 * amp)
        c = mix(c, base * [1.26, 1.16, .98], edge * .75 * amp)
        c = mix(c, base * [.58, .52, .50], np.clip(dark, 0, 1) * .60)
        c = mix(c, base * [.6, .55, .55], pores * .5)
        out[a:b] = c; hg[a:b] = .35 * fib - pores
        ro[a:b] = .46 + .02 * fib + .03 * smoke + .06 * np.clip(dark, 0, 1)
    return np.clip(out, 0, 255) / 255, np.clip(ro, .2, .9), normal_map(hg, .05)

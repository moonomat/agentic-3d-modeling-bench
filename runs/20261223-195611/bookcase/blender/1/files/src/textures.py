"""Procedural, tileable wood textures (numpy only - no image files are read)."""
import numpy as np, bpy

def noise(shape, su, sv, seed, power=2.0):
    """Periodic gaussian noise, correlation length su px along the grain (axis 1), sv px across (axis 0)."""
    h, w = shape
    r = np.random.default_rng(seed).standard_normal(shape)
    fy = np.fft.fftfreq(h)[:, None] * sv
    fx = np.fft.rfftfreq(w)[None, :] * su
    f = np.fft.rfft2(r) * np.exp(-((fx**2 + fy**2) * 9.0) ** (power / 2))
    f[0, 0] = 0
    n = np.fft.irfft2(f, s=shape)
    return n / n.std()

def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)

def mix(a, b, t):
    return a * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]

def pores(shape, length, width, seed, level):
    n = noise(shape, length, width, seed)
    gate = smooth(noise(shape, length * 6, 60, seed + 1), -0.6, 1.2)
    return smooth(n, level, level + 0.9) * gate

def solid_wood(px, c):
    """Straight-grained stained solid wood. px = (across, along)."""
    s = px
    ring = noise(s, 1300, 60, 11) + noise(s, 420, 14, 12) * .22
    ph = ring * 2.2 + noise(s, 40, 1.3, 17) * .05
    ph -= np.floor(ph)
    band = smooth(ph, .1, .85) * (1 - smooth(ph, .93, 1.))
    fibre = noise(s, 34, 1.2, 13) * .7 + noise(s, 110, 2.2, 18) * .3
    grain = noise(s, 5, 1.5, 19)
    cloud = noise(s, 260, 120, 14) * .55 + noise(s, 90, 60, 15) * .45
    pore = np.clip(pores(s, 22, 1.1, 16, 1.55) + .6 * pores(s, 50, 1.6, 30, 2.1), 0, 1)
    col = np.ones(s + (3,)) * np.asarray(c['base'], float)
    col = mix(col, c['light'], (1 - band) * .32)
    col = mix(col, c['dark'], band * .28)
    col = mix(col, c['dark'], smooth(cloud, .2, 2.2) * .5)
    col = mix(col, c['light'], smooth(-cloud, .2, 2.2) * .45)
    col *= (1 + .038 * fibre + .02 * grain)[..., None]
    col = mix(col, c['pore'], pore * .5)
    height = .25 * fibre + .1 * grain - 1.4 * pore
    rough = .43 + .025 * cloud + .012 * fibre + .10 * pore
    return col, height, rough

def plywood(px, c):
    """Rotary-cut veneer: contour figure of a slowly varying growth-ring field plus a few knots."""
    s = px; h, w = s
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    ring = noise(s, 760, 230, 21) + noise(s, 300, 95, 22) * .40 + noise(s, 110, 34, 23) * .13
    knot = np.zeros(s); rng = np.random.default_rng(5)
    for kx, ky, r in KNOTS:
        dx = (xx / w - kx + .5) % 1 * w - .5 * w
        dy = (yy / h - ky + .5) % 1 * h - .5 * h
        a = np.arctan2(dy, dx) + rng.uniform(0, 6)
        d = np.sqrt((dx / 1.45) ** 2 + dy ** 2) * (1 + .18 * np.sin(2 * a + d_wave(dx, dy, r)) + .10 * np.sin(5 * a))
        ring += 2.4 * np.exp(-(d / r))
        knot = np.maximum(knot, np.exp(-(d / (r * .30)) ** 2) + .38 * np.exp(-(d / (r * .95)) ** 2) * (.6 + .4 * np.sin(d / r * 22)))
    jag = noise(s, 34, 1.3, 24) * .6 + noise(s, 90, 2.4, 31) * .5     # ragged fibres where the knife leaves a ring
    f = ring * 1.25 + jag * .055
    ph = f - np.floor(f)
    band = smooth(ph, 0, .8)                          # early -> late wood, abrupt step at each ring
    sel = smooth(noise(s, 420, 130, 25), -.9, .7)
    line = np.exp(-(ph / .035)) * sel
    fibre = noise(s, 26, 1.2, 26)
    grain = noise(s, 3.5, 2.5, 32)
    cloud = noise(s, 230, 200, 27) * .6 + noise(s, 75, 60, 28) * .4
    warm = noise(s, 420, 200, 33)
    pore = pores(s, 16, 1.1, 29, 1.9)
    col = np.ones(s + (3,)) * np.asarray(c['base'], float)
    col = mix(col, c['light'], (1 - band) * (.25 + .5 * sel))
    col = mix(col, c['light'], smooth(warm, .2, 2) * .5)
    col = mix(col, c['dark'], band * .22 + smooth(cloud, -.2, 2) * .5)
    col = mix(col, c['line'], line * .6)
    col *= (1 + .02 * fibre + .022 * grain + .03 * cloud)[..., None]
    col = mix(col, c['pore'], np.clip(pore * .38 + knot * .48, 0, .8))
    height = .18 * fibre + .08 * grain - 1.0 * pore + .4 * line
    rough = .45 + .03 * cloud + .01 * fibre + .06 * pore
    return col, height, rough

KNOTS = ((.66, .43, 95), (.60, .475, 60), (.29, .62, 85), (.34, .655, 50), (.78, .13, 45))
def d_wave(dx, dy, r): return np.sqrt(dx * dx + dy * dy) / r

def normal_map(height, strength):
    dv = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * .5 * strength
    du = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * .5 * strength
    n = np.dstack([-du, -dv, np.ones_like(du)])
    return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5

def to_image(name, rgb01, data=False):
    h, w = rgb01.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False, is_data=data)
    if data: img.colorspace_settings.name = 'Non-Color'
    buf = np.ones((h, w, 4), np.float32)
    buf[..., :3] = np.clip(rgb01, 0, 1)
    img.pixels.foreach_set(buf.ravel())
    img.update(); img.pack()
    return img

def make_set(name, fn, px, colours, strength):
    col, height, rough = fn(px, colours)
    r = np.clip(rough, .05, 1)
    orm = np.dstack([np.ones_like(r), r, np.zeros_like(r)])
    return (to_image(name + '_color', col / 255.), to_image(name + '_orm', orm, True),
            to_image(name + '_normal', normal_map(height, strength), True))

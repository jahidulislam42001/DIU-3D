"""Draws every texture used by the model from scratch (no photographs)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'textures')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def noise(n, cells, octaves=4, seed=0):
    """Tileable value noise in 0..1."""
    r = np.random.default_rng(seed)
    out, amp, total = np.zeros((n, n), np.float32), 1.0, 0.0
    for o in range(octaves):
        c = cells * 2 ** o
        if c >= n:
            break
        g = r.random((c, c)).astype(np.float32)
        t = np.arange(n) * c / n
        i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f)
        a = g[i % c][:, i % c]; b = g[i % c][:, (i + 1) % c]
        d = g[(i + 1) % c][:, i % c]; e = g[(i + 1) % c][:, (i + 1) % c]
        fx, fy = f[None, :], f[:, None]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (d * (1 - fx) + e * fx) * fy)
        total += amp; amp *= 0.5
    return out / total


def save(name, rgb, q=88):
    a = np.clip(rgb * 255, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(os.path.join(OUT, name), quality=q)


def tint(base, *layers):
    c = np.ones(layers[0][0].shape + (3,), np.float32) * np.array(base, np.float32)
    for l, amt in layers:
        c *= (1 + (l[..., None] - 0.5) * amt)
    return c


def brick():
    """2 m x 2 m of red-brown brick."""
    n, cols, rows = 512, 8, 26
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    row = (y * rows).astype(int); u = (x * cols + (row % 2) * 0.5) % cols; col = u.astype(int); fu = u - col; fv = y * rows - row
    tone = rng.random((rows, cols))[row, col]
    m = np.minimum(np.minimum(fu, 1 - fu) * (n / cols), np.minimum(fv, 1 - fv) * (n / rows)); body = np.clip((m - 0.7) / 1.1, 0, 1)
    grain = noise(n, 64, 3, 3); c = tint((0.60, 0.33, 0.26), (tone, 0.35), (grain, 0.25), (noise(n, 4, 4, 5), 0.2)); mortar = tint((0.66, 0.52, 0.46), (grain, 0.3))
    save('brick.jpg', mortar * (1 - body[..., None]) + c * body[..., None], 86)


def plaster():
    """6 m x 6 m of white paint with faint rain marks."""
    n = 512; big, fine = noise(n, 3, 5, 15), noise(n, 64, 2, 16)
    streak = noise(n, 48, 2, 17).mean(0, keepdims=True).repeat(n, 0); streak = (streak - streak.min()) / np.ptp(streak)
    save('plaster.jpg', tint((0.93, 0.93, 0.915), (big, 0.10), (fine, 0.05), (streak, 0.06)))


def check():
    """Coloured paving squares, as on the plaza in front of Academic Building 1."""
    n = 512; y, x = np.mgrid[0:n, 0:n]; k = 12; i, j = x * k // n, y * k // n; t = rng.random((k, k))[j, i]
    cols = np.array([(0.71, 0.62, 0.48), (0.60, 0.42, 0.33), (0.55, 0.56, 0.44), (0.78, 0.72, 0.60)], np.float32); c = cols[(i + 2 * j + (j // 2)) % 4]
    f = np.minimum(np.minimum(x * k % n, n - x * k % n), np.minimum(y * k % n, n - y * k % n)) / k
    save('check.jpg', c * (0.92 + 0.16 * t[..., None]) * (0.7 + 0.3 * np.clip(f / 1.6, 0, 1))[..., None] * (0.92 + 0.16 * noise(n, 40, 3, 91))[..., None])


def farm():
    """Rows of vegetables, for the plots around the campus."""
    n = 512; y, x = np.mgrid[0:n, 0:n] / n; r = 0.5 + 0.5 * np.cos(x * 2 * np.pi * 12 + 1.5 * noise(n, 8, 3, 95)); r = np.clip((r - 0.35) * 2.2, 0, 1)[..., None]
    g = tint((0.27, 0.40, 0.14), (noise(n, 60, 2, 96), 0.7)); s = tint((0.50, 0.41, 0.29), (noise(n, 60, 2, 97), 0.4)); save('farm.jpg', g * r + s * (1 - r))


def canopy():
    """Dense leaves seen from outside, for the woods in the distance."""
    n = 512; a, b, c = noise(n, 14, 4, 98), noise(n, 40, 3, 99), noise(n, 110, 2, 100); k = np.clip((a * .45 + b * .35 + c * .4 - .32) * 1.9, 0.12, 1.25)
    save('canopy.jpg', np.array([0.34, 0.47, 0.17], np.float32) * k[..., None] * (0.9 + 0.25 * a[..., None]))


def concrete():
    """4 m x 4 m of board-marked, weathered concrete."""
    n = 512
    big, fine = noise(n, 3, 5, 11), noise(n, 48, 3, 12)
    y, x = np.mgrid[0:n, 0:n]
    streak = noise(n, 32, 2, 13).mean(0, keepdims=True).repeat(n, 0)
    streak = (streak - streak.min()) / np.ptp(streak)
    c = tint((0.86, 0.835, 0.785), (big, 0.34), (fine, 0.14), (streak, 0.14))
    c[(y % 128 < 1) | (x % 256 < 1)] *= 0.86
    save('concrete.jpg', c)


def ground(name, base, seed, big=0.35, fine=0.45, cells=6):
    n = 512
    c = tint(base, (noise(n, cells, 4, seed), big), (noise(n, 90, 2, seed + 1), fine))
    return c


def grass():
    c = ground('grass', (0.33, 0.45, 0.16), 21, 0.35, 0.75)
    n = 512; blades = noise(n, 170, 1, 23)
    c *= (0.8 + 0.4 * blades)[..., None]
    c[..., 0] *= 0.9 + 0.35 * noise(n, 5, 3, 24)
    save('grass.jpg', c)


def pavers(name, base, nx, ny, joint, seed, herring=False):
    n = 512
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    row = (y * ny).astype(int); u = (x * nx + (row % 2) * 0.5) % nx
    col = u.astype(int)
    tone = np.random.default_rng(seed).random((ny, nx))[row, col]
    fu, fv = u - col, y * ny - row
    m = np.minimum(np.minimum(fu, 1 - fu) * n / nx, np.minimum(fv, 1 - fv) * n / ny)
    body = np.clip((m - joint * 0.5) / 1.5, 0, 1)[..., None]
    c = tint(base, (tone, 0.30), (noise(n, 40, 3, seed), 0.22), (noise(n, 3, 3, seed + 2), 0.2))
    save(name, c * (0.62 + 0.38 * body))


def leaves():
    """Leaf clusters with transparency: tree crown, hanging creeper, palm frond, flowers."""
    s = 1024
    im = Image.new('RGBA', (s, s), (60, 92, 30, 0)); d = ImageDraw.Draw(im)
    r = np.random.default_rng(5)

    def leaf(x, y, a, L, w, col):
        ca, sa = np.cos(a), np.sin(a)
        pts = [(0, 0), (L * .3, w), (L * .65, w * .8), (L, 0), (L * .65, -w * .8), (L * .3, -w)]
        d.polygon([(x + p * ca - q * sa, y + p * sa + q * ca) for p, q in pts], fill=col)

    def green(k, warm=0.0):
        b = np.array([72 + 50 * warm, 112, 36]) * k
        return tuple(int(v) for v in np.clip(b, 0, 255)) + (255,)
    # crown (top left), brighter leaves last so they sit on top
    for i in range(1500):
        t = i / 1500
        a = r.random() * 6.283; q = r.random() ** 0.55
        rad = 232 * q * (0.80 + 0.2 * np.sin(a * 5 + 1))
        leaf(256 + np.cos(a) * rad, 256 + np.sin(a) * rad * 0.92, r.random() * 6.283, r.uniform(20, 38), r.uniform(5, 9),
             green(0.52 + 0.62 * t + r.uniform(-.08, .12), r.random() * .5))
    # creeper (top right): strands that hang down
    for k in range(34):
        x = 520 + k * 14.6 + r.uniform(-5, 5); L = r.uniform(170, 480); dx = r.uniform(-.06, .06)
        for y in np.arange(0, L, 9):
            leaf(x + dx * y + r.uniform(-3, 3), y, r.uniform(0.2, 2.9), r.uniform(13, 24), r.uniform(4, 7), green(0.62 + 0.5 * r.random(), .35))
    # palm frond (bottom left)
    for y in np.arange(530, 1010, 7):
        t = (y - 530) / 480; L = 210 * np.sin(np.pi * min(1, t * .86 + .12)) + 10
        for sgn in (-1, 1):
            leaf(256, y, np.pi / 2 - sgn * (1.05 - .35 * t), L, 7, green(0.7 + .4 * r.random(), .3))
    d.line([(256, 520), (256, 1016)], fill=(120, 130, 60, 255), width=6)
    # flower bed (bottom right)
    for j, c in enumerate([(226, 36, 104), (250, 160, 18), (142, 60, 190), (244, 242, 234)]):      # pink, marigold, violet, white
        cx, cy = 640 + (j % 2) * 256, 640 + (j // 2) * 256
        for i in range(620):
            a = r.random() * 6.283; q = r.random() ** .5 * 108
            x, y = cx + np.cos(a) * q, cy + np.sin(a) * q
            if i < 230:
                leaf(x, y, r.random() * 6.283, 26, 6, green(.6 + .4 * r.random()))
            else:
                k = r.uniform(.78, 1.06); d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=tuple(min(255, int(v * k)) for v in c) + (255,))
    # bleed colour under the transparent edge so mipmaps do not turn dark
    a = np.asarray(im).copy(); rgb = Image.fromarray(a[..., :3]); mask = Image.fromarray(a[..., 3])
    bl = np.asarray(rgb.filter(ImageFilter.GaussianBlur(14)), np.float32)
    ma = np.asarray(mask.filter(ImageFilter.GaussianBlur(14)), np.float32)[..., None] / 255
    base = np.array([60, 92, 30], np.float32)
    fillc = np.where(ma > .02, (bl - base * (1 - ma)) / np.maximum(ma, .02), base)
    out = np.where(a[..., 3:] > 0, a[..., :3], np.clip(fillc, 0, 255)).astype(np.uint8)
    Image.fromarray(np.dstack([out, a[..., 3]])).resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, 'leaves.png'))


brick(); concrete(); plaster(); check(); farm(); canopy(); grass(); leaves()
save('asphalt.jpg', ground('a', (0.47, 0.455, 0.435), 31, 0.22, 0.30))
save('soil.jpg', ground('s', (0.60, 0.50, 0.38), 41, 0.45, 0.30))
save('scrub.jpg', ground('u', (0.23, 0.31, 0.12), 51, 0.7, 0.7))
pavers('pavers.jpg', (0.76, 0.69, 0.58), 8, 16, 3, 61)
pavers('redpavers.jpg', (0.62, 0.38, 0.31), 10, 20, 3, 71)
pavers('slats.jpg', (0.48, 0.27, 0.15), 1, 12, 4, 81)
print(sorted(os.listdir(OUT)))

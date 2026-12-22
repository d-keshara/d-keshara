"""Generates the shader-style background textures (original, made here) as JPEGs."""
import numpy as np
from PIL import Image, ImageFilter
from pathlib import Path

OUT = Path(__file__).parent / "tex"
rng = np.random.default_rng(7)


def noise(h, w, scale, seed):
    r = np.random.default_rng(seed)
    gh, gw = int(h / scale) + 3, int(w / scale) + 3
    grid = r.random((gh, gw))
    img = Image.fromarray((grid * 255).astype(np.uint8)).resize((int(gw * scale), int(gh * scale)), Image.BICUBIC)
    return np.asarray(img, dtype=np.float32)[:h, :w] / 255.0


def fbm(h, w, scale, seed, octaves=5):
    total, amp, norm = np.zeros((h, w), np.float32), 1.0, 0.0
    for o in range(octaves):
        total += amp * noise(h, w, max(scale / 2 ** o, 2), seed + o)
        norm += amp
        amp *= 0.5
    return total / norm


def ramp(v, stops):
    """Map 0..1 to colours given [(pos, (r,g,b)), ...]."""
    out = np.zeros(v.shape + (3,), np.float32)
    pos = [p for p, _ in stops]
    for c in range(3):
        out[..., c] = np.interp(v, pos, [col[c] for _, col in stops])
    return out


def save(name, rgb, blur=0):
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im.save(OUT / name, quality=82, optimize=True)
    print(name, (OUT / name).stat().st_size // 1024, "KB")


def silk(name, w, h, seed, stops, stretch=7.0):
    """Long-exposure streaks: noise stretched sideways, bent by a second noise field."""
    H, W = h + 80, w
    warp = fbm(H, W, 160, seed + 50) - 0.5
    y = np.arange(H)[:, None] + warp * 120
    x = np.arange(W)[None, :].repeat(H, 0)
    base = fbm(H * 2, W, 90, seed)
    yi = np.clip((y * 1.0).astype(int) % (H * 2), 0, H * 2 - 1)
    streak = base[yi, np.clip(x, 0, W - 1)]
    fine = fbm(H, W // int(stretch) + 2, 6, seed + 9, 3)
    fine = np.asarray(Image.fromarray((fine * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    v = np.clip((streak * 0.75 + fine * 0.45 - 0.42) * 2.2, 0, 1) ** 1.6
    vign = fbm(H, W, 240, seed + 99)
    v *= 0.35 + vign
    save(name, ramp(np.clip(v, 0, 1), stops)[40:40 + h], blur=0.6)


def bars(name, w, h, seed, stops):
    """Vertical data-glitch bars that fade in from the bottom."""
    r = np.random.default_rng(seed)
    cols = np.zeros(w, np.float32)
    x = 0
    while x < w:
        bw = int(r.integers(1, 6))
        cols[x:x + bw] = r.random() ** 2.2
        x += bw
    v = np.tile(cols, (h, 1))
    fade = np.linspace(0.15, 1.0, h)[:, None] ** 1.4
    hue = np.tile(r.random(w), (h, 1))
    v = v * fade
    rgb = ramp(np.clip(v, 0, 1), stops)
    alt = ramp(np.clip(v, 0, 1), [(0, (0, 0, 0)), (1, (120, 220, 255))])
    rgb = rgb * (1 - hue[..., None] * 0.6) + alt * (hue[..., None] * 0.6)
    save(name, rgb)


OUT.mkdir(exist_ok=True)
NIGHT = [(0, (6, 7, 12)), (0.35, (14, 22, 70)), (0.6, (40, 70, 210)), (0.8, (110, 60, 200)), (1, (235, 120, 160))]
EMBER = [(0, (6, 6, 10)), (0.4, (40, 12, 30)), (0.65, (150, 30, 60)), (0.85, (230, 90, 90)), (1, (255, 200, 170))]
TEAL = [(0, (5, 8, 10)), (0.4, (8, 40, 60)), (0.7, (20, 140, 170)), (1, (180, 250, 255))]

silk("about.jpg", 900, 300, 3, NIGHT)
silk("learn.jpg", 360, 140, 11, EMBER)
bars("build.jpg", 360, 140, 5, [(0, (6, 7, 12)), (0.5, (40, 70, 210)), (1, (160, 120, 255))])

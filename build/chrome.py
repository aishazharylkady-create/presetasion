"""Procedural chrome 'liquid metal' blobs (numpy + Pillow), transparent PNG."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def smooth(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def render(field_fn, size=(1400, 1400), seed=0, tint=None, name="c.png", thresh=0.5, depth=1.0, ss=2):
    W, H = size[0] * ss, size[1] * ss
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    u = (x / W) * 2 - 1
    v = (y / H) * 2 - 1
    f = field_fn(u, v)
    # height: smooth dome above threshold
    z = np.sqrt(np.clip(f - thresh, 0, None) + 1e-6) * depth
    gy, gx = np.gradient(z * W * 0.18)
    n = np.stack([-gx, -gy, np.ones_like(z)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    # reflection of view vector (0,0,-1)
    r = np.stack([2 * n[..., 2] * n[..., 0], 2 * n[..., 2] * n[..., 1], 2 * n[..., 2] ** 2 - 1], -1)
    rx, ry, rz = r[..., 0], r[..., 1], r[..., 2]
    # studio environment: bright sky top, dark floor, a couple of soft light bars
    env = 0.55 - 0.45 * ry
    env += 0.55 * np.exp(-((ry + 0.55) ** 2) / 0.012) * (0.6 + 0.4 * rx)
    env += 0.35 * np.exp(-((rx - 0.65) ** 2) / 0.02)
    env -= 0.45 * np.exp(-((ry - 0.25) ** 2) / 0.03)
    env += 0.22 * np.sin(5 * rx + 3 * ry) + 0.18 * np.sin(11 * ry - 4 * rx)
    env = np.clip(env, 0, 1.15)
    fres = (1 - n[..., 2]) ** 2
    c = env * (0.85 + 0.3 * fres)
    spec = np.clip(n[..., 0] * -0.4 + n[..., 1] * -0.6 + n[..., 2] * 0.69, 0, 1) ** 60
    c = np.clip(c + spec * 0.9, 0, 1)
    rgb = np.stack([c, c, c], -1)
    if tint is not None:
        t = np.array(tint, np.float32) / 255
        w = (fres * 0.6)[..., None]
        rgb = rgb * (1 - w) + (rgb * t * 1.4) * w
    rgb = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    a = (smooth(thresh, thresh + 0.03, f) * 255).astype(np.uint8)
    im = Image.fromarray(np.dstack([rgb, a]), "RGBA")
    im = im.resize(size, Image.LANCZOS)
    bbox = im.getbbox()
    im = im.crop(bbox)
    im.save(os.path.join(OUT, name))
    return im.size


def blobs(params, warp=0.0, wf=3.0):
    def fn(u, v):
        uu = u + warp * np.sin(wf * v + 1.3)
        vv = v + warp * np.sin(wf * u + 0.4)
        f = np.zeros_like(u)
        for (cx, cy, sx, sy, ang, amp) in params:
            ca, sa = np.cos(ang), np.sin(ang)
            dx, dy = uu - cx, vv - cy
            px_ = ca * dx + sa * dy
            py_ = -sa * dx + ca * dy
            f += amp * np.exp(-(px_ ** 2 / sx ** 2 + py_ ** 2 / sy ** 2))
        return f
    return fn


def ribbon(n_waves=3, thick=0.16, amp=0.35, slope=0.5):
    def fn(u, v):
        center = slope * u + amp * np.sin(n_waves * u * np.pi * 0.5 + 0.7) * (0.6 + 0.4 * np.cos(2 * u))
        d = (v - center)
        th = thick * (0.7 + 0.5 * np.sin(4 * u + 1.0) ** 2)
        fade = smooth(-1.0, -0.75, u) * smooth(1.0, 0.75, u)
        return 1.6 * np.exp(-(d ** 2) / th ** 2) * fade
    return fn


def flower(petals=4, r0=0.42, w=0.17, rot=0.3):
    def fn(u, v):
        f = 1.2 * np.exp(-(u ** 2 + v ** 2) / 0.04)
        for k in range(petals):
            a = rot + 2 * np.pi * k / petals
            cx, cy = r0 * np.cos(a) * 1.0, r0 * np.sin(a)
            # ring petal
            d = np.sqrt((u - cx) ** 2 + (v - cy) ** 2)
            f += 1.1 * np.exp(-((d - 0.22) ** 2) / (w * 0.35) ** 2)
        return f
    return fn


def drape(n=4, gap=0.17, thick=0.12, amp=0.3, freq=2.2, slope=0.35):
    def fn(u, v):
        f = np.zeros_like(u)
        for k in range(n):
            off = (k - (n - 1) / 2) * gap
            c = slope * u + off + amp * np.sin(freq * u * np.pi * 0.5 + k * 0.55) * (1 - 0.15 * k)
            th = thick * (0.8 + 0.4 * np.sin(3 * u + k) ** 2)
            f = np.maximum(f, 1.6 * np.exp(-((v - c) ** 2) / th ** 2))
        fade = smooth(-1.0, -0.7, u) * smooth(1.0, 0.7, u)
        return f * fade
    return fn


if __name__ == "__main__":
    print(render(drape(4, 0.2, 0.13, 0.28, 2.4, 0.3), (1600, 1400), name="drape1.png", thresh=0.5))
    print(render(drape(5, 0.16, 0.11, 0.35, 1.8, -0.4), (1600, 1400), name="drape2.png", thresh=0.5))
    rng = np.random.default_rng(3)
    print(render(ribbon(3, 0.26, 0.3, 0.45), (1600, 1100), name="ribbon1.png", thresh=0.5))
    print(render(ribbon(2, 0.3, 0.38, -0.3), (1600, 1100), name="ribbon2.png", thresh=0.5))
    print(render(blobs([(0, 0, .55, .38, .4, 1.3), (.35, .3, .3, .25, 0, .9), (-.35, -.25, .28, .2, 1, .8)], warp=.18),
                 (1000, 1000), name="blob1.png", thresh=.7))
    print(render(blobs([(0, 0, .5, .5, 0, 1.2), (.2, -.2, .25, .35, .7, .7)], warp=.25, wf=4), (900, 900),
                 name="blob2.png", thresh=.7))
    print(render(flower(4, 0.4, 0.2, 0.35), (1000, 1000), name="flower.png", thresh=0.55))
    print(render(blobs([(0, 0, .6, .22, .6, 1.4), (-.2, .3, .3, .2, -.4, .8), (.3, -.3, .25, .2, .2, .8)], warp=.3,
                       wf=5), (1000, 1000), name="blob3.png", thresh=.7))
    print(render(ribbon(4, 0.14, 0.25, 0.2), (1800, 900), name="ribbon3.png", thresh=0.5))

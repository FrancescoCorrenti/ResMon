"""Draws assets/sidereswatcher.ico: a glowing gauge arc (CPU -> RAM -> GPU accents) around a load sparkline, on a dark tile.

Drawn at 1024 px and downscaled for smooth edges; 16-32 px get a simpler, thicker version so they stay legible.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

STOPS = [(0x6C, 0xB6, 0xF5), (0xA9, 0x93, 0xE8), (0x5C, 0xCB, 0x98)]  # cpu, ram, gpu (default accents)


def mix(t):
    t = min(max(t, 0.0), 1.0) * (len(STOPS) - 1)
    i = min(int(t), len(STOPS) - 2)
    f = t - i
    return tuple(round(a + (b - a) * f) for a, b in zip(STOPS[i], STOPS[i + 1]))


def tile(S):
    """Rounded square with a top-lit vertical gradient and a hairline rim."""
    grad = Image.new("RGBA", (S, S))
    top, bot = (0x23, 0x29, 0x38), (0x0B, 0x0D, 0x11)
    for y in range(S):
        f = y / (S - 1)
        grad.paste(tuple(round(a + (b - a) * f) for a, b in zip(top, bot)) + (255,), (0, y, S, y + 1))
    mask = Image.new("L", (S, S))
    m = S * 0.03
    ImageDraw.Draw(mask).rounded_rectangle((m, m, S - m, S - m), radius=S * 0.22, fill=255)
    out = Image.new("RGBA", (S, S))
    out.paste(grad, mask=mask)
    ImageDraw.Draw(out).rounded_rectangle((m, m, S - m, S - m), radius=S * 0.22, outline=(0x3A, 0x41, 0x50), width=max(1, round(S * 0.008)))
    return out, mask


def arc(S, r, width, start, sweep, color_of):
    """Gradient arc as many short round-capped strokes (degrees, clockwise from 12 o'clock)."""
    layer = Image.new("RGBA", (S, S))
    d = ImageDraw.Draw(layer)
    c = S / 2
    n = max(2, int(sweep * 2))
    for k in range(n + 1):
        t = k / n
        a = math.radians(start + sweep * t)
        x, y = c + r * math.sin(a), c - r * math.cos(a) + S * 0.03
        d.ellipse((x - width / 2, y - width / 2, x + width / 2, y + width / 2), fill=color_of(t) + (255,))
    return layer


def big(S=1024):
    img, mask = tile(S)
    r, w = S * 0.33, S * 0.085
    track = arc(S, r, w, -135, 270, lambda t: (0x1F, 0x23, 0x2C))
    fill = arc(S, r, w, -135, 205, mix)
    glow = fill.filter(ImageFilter.GaussianBlur(S * 0.035))
    glow.putalpha(glow.getchannel("A").point(lambda v: v * 0.55))
    for layer in (track, glow, fill):
        img.alpha_composite(layer)
    # sparkline inside the gauge
    d = ImageDraw.Draw(img)
    c = S / 2
    pts = [(-0.20, 0.06), (-0.12, 0.06), (-0.07, -0.02), (-0.02, 0.13), (0.04, -0.13), (0.09, 0.04), (0.20, 0.04)]
    line = [(c + x * S, c + y * S + S * 0.03) for x, y in pts]
    d.line(line, fill=(0xE6, 0xE8, 0xEE), width=round(S * 0.028), joint="curve")
    for p in (line[0], line[-1]):
        d.ellipse((p[0] - S * 0.014, p[1] - S * 0.014, p[0] + S * 0.014, p[1] + S * 0.014), fill=(0xE6, 0xE8, 0xEE))
    # soft sheen on the upper half
    sheen = Image.new("L", (S, S))
    ImageDraw.Draw(sheen).ellipse((-S * 0.3, -S * 0.75, S * 1.3, S * 0.42), fill=22)
    sheen = sheen.filter(ImageFilter.GaussianBlur(S * 0.06))
    white = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    white.putalpha(ImageChops.multiply(sheen, mask))
    img.alpha_composite(white)
    return img


def small(S=256):
    """16-32 px: no sparkline or glow, a fatter arc that survives the downscale."""
    img, _ = tile(S)
    r, w = S * 0.31, S * 0.16
    img.alpha_composite(arc(S, r, w, -135, 270, lambda t: (0x2A, 0x30, 0x40)))
    img.alpha_composite(arc(S, r, w, -135, 205, mix))
    return img


hi, lo = big(), small()
frames = [(lo if s <= 32 else hi).resize((s, s), Image.LANCZOS) for s in (16, 24, 32, 48, 64, 128, 256)]
out = Path(__file__).resolve().parent.parent / "assets" / "sidereswatcher.ico"
out.parent.mkdir(exist_ok=True)
frames[-1].save(out, append_images=frames[:-1], sizes=[f.size for f in frames])
print(out)
if len(sys.argv) > 1:  # optional preview strip: 256, 64, 48, 32, 16 px on dark and light
    shown = [frames[i] for i in (6, 4, 3, 2, 0)]
    strip = Image.new("RGBA", (sum(f.width + 24 for f in shown) + 24, 2 * 280), (0xF3, 0xF3, 0xF3, 255))
    strip.paste((0x20, 0x20, 0x20, 255), (0, 280, strip.width, 560))
    for row in (0, 280):
        x = 24
        for f in shown:
            strip.alpha_composite(f, (x, row + 12))
            x += f.width + 24
    strip.save(sys.argv[1])

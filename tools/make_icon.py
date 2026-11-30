"""Draws assets/resmon.ico: three gauge bars (CPU, RAM, GPU in the default accents) on a dark tile."""
from pathlib import Path

from PIL import Image, ImageDraw

S = 256
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((8, 8, S - 8, S - 8), radius=56, fill="#13161C", outline="#2A3040", width=6)
bars = [("#6CB6F5", 0.62), ("#A993E8", 0.86), ("#5CCB98", 0.44)]  # cpu, ram, gpu
w, gap, bottom, top = 44, 20, S - 56, 56
x = (S - 3 * w - 2 * gap) // 2
for color, level in bars:
    d.rounded_rectangle((x, top, x + w, bottom), radius=14, fill="#1F232C")
    d.rounded_rectangle((x, bottom - (bottom - top) * level, x + w, bottom), radius=14, fill=color)
    x += w + gap

out = Path(__file__).resolve().parent.parent / "assets" / "resmon.ico"
out.parent.mkdir(exist_ok=True)
img.save(out, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print(out)

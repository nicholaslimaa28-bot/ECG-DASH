"""Gera a versão numerada (para exercício) da ilustração do interior do coração:
cobre cada rótulo de texto com um número; as linhas indicadoras continuam visíveis."""
import sys
from PIL import Image, ImageDraw, ImageFont

SRC, DST = sys.argv[1], sys.argv[2]
# (número, caixa do rótulo x0, y0, x1, y1) em coordenadas da imagem original 1536x1024
BOXES = [
    (1, 78, 60, 197, 124), (2, 443, 3, 557, 60), (3, 383, 70, 497, 130), (4, 853, 10, 927, 44),
    (5, 858, 86, 942, 144), (6, 3, 220, 137, 307), (6, 988, 173, 1130, 264), (7, 53, 343, 167, 402),
    (8, 28, 432, 150, 465), (9, 966, 340, 1080, 400), (10, 18, 512, 164, 550), (11, 968, 436, 1100, 520),
    (12, 58, 593, 177, 652), (13, 973, 543, 1092, 602), (14, 973, 648, 1077, 707), (15, 80, 708, 209, 772),
    (16, 953, 756, 1079, 820), (17, 113, 805, 254, 862), (18, 913, 851, 1037, 907), (18, 200, 933, 329, 992),
    (19, 813, 953, 999, 1007),
]
im = Image.open(SRC).convert("RGB").crop((0, 0, 1118, 1024))
d = ImageDraw.Draw(im)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
except OSError:
    font = ImageFont.load_default()
for n, x0, y0, x1, y1 in BOXES:
    x1 = min(x1, 1117)
    d.rounded_rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], radius=10, fill=(255, 255, 255))
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, 22
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 51, 108))
    t = str(n)
    w = d.textlength(t, font=font)
    d.text((cx - w / 2, cy - 18), t, fill=(255, 255, 255), font=font)
im.save(DST, "JPEG", quality=88, optimize=True)

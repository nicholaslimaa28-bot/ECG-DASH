"""Utilitários mínimos para escrever SVG (papel de ECG, polilinhas, texto, setas)."""
from __future__ import annotations
import numpy as np

FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'DejaVu Sans Mono', monospace"

C = {  # paleta da coleção
    "ink": "#14213d", "ink2": "#3b4a66", "muted": "#7a869c", "line": "#d9dfe9",
    "red": "#e5484d", "coral": "#ff6b5e", "teal": "#0e9f8e", "amber": "#f0a020",
    "violet": "#6e56cf", "blue": "#3e63dd", "sky": "#47b5e6", "pink": "#e93d82",
    "green": "#2f9e5b", "paper": "#fff8f6", "minor": "#f6cbc6", "major": "#e89a92",
    "trace": "#1b1b22",
}


def rdp(pts: np.ndarray, eps: float) -> np.ndarray:
    """Ramer–Douglas–Peucker iterativo."""
    n = len(pts)
    if n < 3:
        return pts
    keep = np.zeros(n, bool)
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        p, q = pts[a], pts[b]
        seg = pts[a + 1:b]
        d = q - p
        L = np.hypot(*d)
        if L == 0:
            dist = np.hypot(*(seg - p).T)
        else:
            dist = np.abs(d[0] * (seg[:, 1] - p[1]) - d[1] * (seg[:, 0] - p[0])) / L
        i = int(np.argmax(dist))
        if dist[i] > eps:
            m = a + 1 + i
            keep[m] = True
            stack += [(a, m), (m, b)]
    return pts[keep]


def poly(xs, ys, stroke, sw=0.3, eps=0.03, extra=""):
    pts = rdp(np.column_stack([xs, ys]), eps)
    d = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    return (f'<polyline points="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linejoin="round" stroke-linecap="round" {extra}/>')


def path_from(xs, ys, eps=0.03):
    pts = rdp(np.column_stack([xs, ys]), eps)
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def text(x, y, s, size=3, fill=None, weight=600, anchor="start", family=None, extra=""):
    fill = fill or C["ink"]
    family = family or FONT
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>')


def ecg_grid(x0, y0, w, h, minor=True):
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{C["paper"]}"/>']
    if minor:
        d = []
        for i in range(int(w) + 1):
            if i % 5:
                d.append(f"M{x0 + i},{y0}v{h}")
        for j in range(int(h) + 1):
            if j % 5:
                d.append(f"M{x0},{y0 + j}h{w}")
        out.append(f'<path d="{"".join(d)}" stroke="{C["minor"]}" stroke-width="0.07"/>')
    d = []
    for i in range(0, int(w) + 1, 5):
        d.append(f"M{x0 + i},{y0}v{h}")
    for j in range(0, int(h) + 1, 5):
        d.append(f"M{x0},{y0 + j}h{w}")
    out.append(f'<path d="{"".join(d)}" stroke="{C["major"]}" stroke-width="0.2"/>')
    return "\n".join(out)


def cal_pulse(x, ybase, sw=0.3):
    return (f'<path d="M{x},{ybase} h1 v-10 h5 v10 h1" fill="none" stroke="{C["trace"]}" '
            f'stroke-width="{sw}" stroke-linejoin="round"/>')


def arrow_defs():
    out = ["<defs>"]
    for name, col in C.items():
        out.append(f'<marker id="ar-{name}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5" '
                   f'markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
    out.append("</defs>")
    return "\n".join(out)


def svg(w, h, body, unit="mm", title=""):
    t = f"<title>{title}</title>" if title else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}{unit}" height="{h}{unit}" role="img">{t}\n{body}\n</svg>\n')

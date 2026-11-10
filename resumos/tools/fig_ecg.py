"""Figuras de ECG: 12 derivações, tiras de ritmo e batimento anotado."""
from __future__ import annotations
import numpy as np
import ecg_modelo as M
from svgkit import C, poly, text, ecg_grid, cal_pulse, svg, arrow_defs

MM_S = 25.0
MM_MV = 10.0


def twelve_lead(leads, t, title=None, rhythm_lead="II"):
    rows = [["I", "aVR", "V1", "V4"], ["II", "aVL", "V2", "V5"], ["III", "aVF", "V3", "V6"]]
    x0, colw, rowh = 8.0, 62.5, 30.0
    top = 2.0
    W = x0 + 4 * colw + 2
    H = top + 4 * rowh + 2
    body = [ecg_grid(0, 0, W, H)]
    for r, row in enumerate(rows + [[rhythm_lead]]):
        base = top + r * rowh + rowh * 0.58
        body.append(cal_pulse(0.8, base))
        if r < 3:
            for c, name in enumerate(row):
                a, b = 2.5 * c, 2.5 * c + 2.5
                sel = (t >= a) & (t < b)
                xs = x0 + c * colw + (t[sel] - a) * MM_S
                ys = base - leads[name][sel] * MM_MV
                body.append(poly(xs, ys, C["trace"], 0.3))
                body.append(text(x0 + c * colw + 1.2, base - 11.5, name, 3.4, C["ink"], 700))
                if c:
                    body.append(f'<path d="M{x0 + c * colw},{base - 2}v4" stroke="{C["trace"]}" stroke-width="0.3"/>')
        else:
            sel = t < 10
            xs = x0 + t[sel] * MM_S
            ys = base - leads[rhythm_lead][sel] * MM_MV
            body.append(poly(xs, ys, C["trace"], 0.3))
            body.append(text(x0 + 1.2, base - 11.5, rhythm_lead, 3.4, C["ink"], 700))
    body.append(text(W - 2, H - 1.6, "25 mm/s · 10 mm/mV · traçado sintético didático", 2.4, C["ink2"], 600, "end"))
    return svg(W, H, "\n".join(body), title=title or "ECG 12 derivações")


def strip(leads, t, lead="II", secs=10.0, h=26.0, label=None, notes=None):
    x0 = 8.0
    W = x0 + secs * MM_S + 2
    H = h
    base = h * 0.6
    body = [ecg_grid(0, 0, W, H), cal_pulse(0.8, base)]
    sel = t < secs
    body.append(poly(x0 + t[sel] * MM_S, base - leads[lead][sel] * MM_MV, C["trace"], 0.32))
    lab = label or lead
    body.append(f'<rect x="{x0 + 0.6}" y="1.0" width="{len(lab) * 1.62 + 3}" height="4.6" rx="1.2" fill="#fff" opacity="0.9"/>')
    body.append(text(x0 + 2.0, 4.4, lab, 3.0, C["ink"], 700))
    for (tx, s, col) in (notes or []):
        body.append(text(x0 + tx * MM_S, h - 1.8, s, 2.6, col, 700, "middle"))
    return svg(W, H, "\n".join(body), title=label or "Tira de ritmo")


def beat_annotated():
    """Um batimento em D2 ampliado, com ondas, segmentos e intervalos anotados."""
    t = np.arange(-0.22, 0.56, 1 / M.FS)
    m = M.morph("bradi_vagal")
    v = M.beat_vector(t, m, 0.0, pr=0.16)
    ii = M.project(v)["II"]
    sc = 4.6  # ampliação: cada mm do papel vira 4,6 mm na figura
    W, H = 150, 142
    x0, base = 22, 84
    X = lambda tt: x0 + (tt + 0.22) * MM_S * sc
    Y = lambda mv: base - mv * MM_MV * sc
    body = [arrow_defs()]
    # grade ampliada
    body.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{C["paper"]}"/>')
    d1, d5 = [], []
    for i in range(-10, int(W / sc) + 2):
        xx = x0 + i * sc
        if xx < 0 or xx > W:
            continue
        (d5 if i % 5 == 0 else d1).append(f"M{xx:.2f},0v{H}")
    for j in range(-40, 40):
        yy = base + j * sc
        if 0 <= yy <= H:
            (d5 if j % 5 == 0 else d1).append(f"M0,{yy:.2f}h{W}")
    body.append(f'<path d="{"".join(d1)}" stroke="{C["minor"]}" stroke-width="0.12"/>')
    body.append(f'<path d="{"".join(d5)}" stroke="{C["major"]}" stroke-width="0.3"/>')
    # faixas coloridas (segmentos)
    def band(a, b, col, lab, y=8):
        body.append(f'<rect x="{X(a):.2f}" y="{y}" width="{X(b) - X(a):.2f}" height="{H - y - 22}" fill="{col}" opacity="0.10"/>')
    band(-0.16, 0.0, C["blue"], "PR")
    band(0.0, m["qrs_end"], C["red"], "QRS")
    band(m["qrs_end"], 0.215, C["amber"], "ST")
    body.append(poly(X(t), Y(ii), C["trace"], 0.75, eps=0.05))
    # rótulos das ondas
    def lab(tt, mv, s, col, dy=-4):
        body.append(text(X(tt), Y(mv) + dy, s, 5.2, col, 800, "middle", family="Fraunces, Georgia, serif"))
    lab(-0.12, ii[np.searchsorted(t, -0.12)], "P", C["blue"])
    lab(-0.004, -0.1, "Q", C["red"], 8)
    lab(0.04, ii.max(), "R", C["red"])
    lab(0.064, ii.min(), "S", C["red"], 7.5)
    lab(0.32, ii[np.searchsorted(t, 0.31)], "T", C["teal"])
    lab(0.475, 0.12, "U", C["violet"])
    # ponto J
    jx, jy = X(m["qrs_end"]), Y(ii[np.searchsorted(t, m["qrs_end"])])
    body.append(f'<circle cx="{jx:.2f}" cy="{jy:.2f}" r="1.3" fill="{C["amber"]}" stroke="#fff" stroke-width="0.4"/>')
    body.append(f'<path d="M{jx + 1.4:.2f},{jy + 1.2:.2f} L{jx + 9:.2f},{jy + 7:.2f}" stroke="{C["amber"]}" stroke-width="0.45" marker-start="url(#ar-amber)"/>')
    body.append(text(jx + 10, jy + 9, "ponto J", 3.4, C["amber"], 800))
    # intervalos (colchetes inferiores)
    def bracket(a, b, y, s, col):
        xa, xb = X(a), X(b)
        body.append(f'<path d="M{xa:.2f},{y - 2} v2 H{xb:.2f} v-2" fill="none" stroke="{col}" stroke-width="0.55"/>')
        body.append(text((xa + xb) / 2, y + 4.4, s, 3.4, col, 700, "middle"))
    bracket(-0.06, 0.0, base + 22, "seg. PR", C["ink2"])
    bracket(m["qrs_end"], 0.215, base + 22, "seg. ST", C["amber"])
    bracket(-0.16, 0.0, base + 31, "PR 120–200 ms", C["blue"])
    bracket(0.0, m["qrs_end"], base + 40, "QRS &lt; 120 ms", C["red"])
    bracket(0.0, 0.405, base + 49, "QT · QTc ♂ ≤ 450 | ♀ ≤ 470 ms", C["teal"])
    # escala
    body.append(f'<rect x="{W - 44}" y="4" width="41" height="17" rx="2" fill="#fff" opacity="0.92"/>')
    body.append(f'<path d="M{W - 40},{15} h{5 * sc} M{W - 40},{13} v4 M{W - 40 + 5 * sc},{13} v4" stroke="{C["ink"]}" stroke-width="0.5"/>')
    body.append(text(W - 40 + 2.5 * sc, 10.5, "1 quadrado grande = 0,20 s", 2.6, C["ink"], 700, "middle"))
    body.append(f'<path d="M{W - 8},{base} v{-10 * sc}" stroke="{C["ink"]}" stroke-width="0.5"/>')
    body.append(text(W - 9.5, base - 5 * sc, "1 mV", 3, C["ink"], 700, "end"))
    return svg(W, H, "\n".join(body), title="Batimento anotado")


def axis_examples():
    """Mini-traçados de D1 e aVF para 4 quadrantes do eixo."""
    cases = [("Normal", 60, C["teal"]), ("Desvio à esquerda", -60, C["blue"]),
             ("Desvio à direita", 120, C["amber"]), ("Extremo (noroeste)", -135, C["red"])]
    W, H = 200, 46
    body = []
    t = np.arange(-0.05, 0.16, 1 / M.FS)
    for i, (nome, ang, col) in enumerate(cases):
        ox = i * 50
        a = np.radians(ang)
        d = [np.cos(a), np.sin(a), -0.1]
        m = M.morph_normal()
        m["QRS"] = [M.comp(0.015, 0.006, 0.18, [-np.cos(a) * 0.5 - 0.2, -np.sin(a) * 0.5, 0.6]),
                    M.comp(0.045, 0.012, 1.25, d)]
        m["P"], m["T"] = [], []
        L = M.project(M.beat_vector(t, m, 0.0, pr=None))
        body.append(f'<rect x="{ox + 1}" y="1" width="48" height="{H - 2}" rx="3" fill="#fff" stroke="{C["line"]}" stroke-width="0.3"/>')
        body.append(text(ox + 25, 6.5, nome, 3.1, col, 800, "middle"))
        for j, ld in enumerate(["I", "aVF"]):
            bx = ox + 4 + j * 23
            base = 26
            body.append(ecg_grid(bx, 10, 20, 30))
            xs = bx + 2 + (t + 0.05) * 25 * 3.0 * 0.28
            body.append(poly(xs, base - L[ld] * 10 * 0.9, C["trace"], 0.4))
            body.append(text(bx + 1.2, 13.5, "D1" if ld == "I" else "aVF", 2.6, C["ink"], 800))
        sI = "+" if L["I"][np.argmax(np.abs(L["I"]))] > 0 else "−"
        sF = "+" if L["aVF"][np.argmax(np.abs(L["aVF"]))] > 0 else "−"
        body.append(text(ox + 25, H - 2.4, f"D1 {sI} · aVF {sF} · ≈ {ang:+d}°", 2.7, C["ink2"], 700, "middle"))
    return svg(W, H, "\n".join(body), title="Eixo pelo método dos quadrantes")


def generate(out):
    import os
    os.makedirs(out, exist_ok=True)
    w = lambda n, s: open(os.path.join(out, n), "w").write(s)
    w("ecg-batimento-anotado.svg", beat_annotated())
    w("ecg-eixo-quadrantes.svg", axis_examples())
    # 12 derivações
    for kind, name, title in [("normal", "ecg12-normal.svg", "ECG normal"),
                              ("brd", "ecg12-brd.svg", "Bloqueio de ramo direito"),
                              ("bre", "ecg12-bre.svg", "Bloqueio de ramo esquerdo"),
                              ("sve", "ecg12-sve.svg", "Sobrecarga ventricular esquerda"),
                              ("iam_inferior", "ecg12-iam-inferior.svg", "Supra de ST inferior"),
                              ("iam_anterior", "ecg12-iam-anterior.svg", "Supra de ST anterior"),
                              ("bdas", "ecg12-bdas.svg", "BDAS")]:
        hr = 72
        t, L = rhythm_with(kind, hr)
        w(name, twelve_lead(L, t, title))
    strips = [
        ("sinusal", "Ritmo sinusal · 72 bpm"), ("bradi", "Bradicardia sinusal · 44 bpm"),
        ("taqui", "Taquicardia sinusal · 125 bpm"), ("arritmia_sinusal", "Arritmia sinusal respiratória"),
        ("bav1", "BAV 1º grau · PR 300 ms"), ("mobitz1", "BAV 2º grau Mobitz I (Wenckebach)"),
        ("mobitz2", "BAV 2º grau Mobitz II"), ("bav2_1", "BAV 2:1"), ("bavt", "BAV total (3º grau)"),
        ("fa", "Fibrilação atrial"), ("flutter", "Flutter atrial com condução 4:1"),
        ("bigeminismo", "Extrassístoles ventriculares em bigeminismo"), ("tv", "Taquicardia ventricular monomórfica"),
        ("torsades", "Torsades de pointes"), ("fv", "Fibrilação ventricular"),
    ]
    for kind, label in strips:
        t, L = M.rhythm(kind, dur=10.0)
        w(f"ritmo-{kind}.svg", strip(L, t, "II", 10.0, 26, "D2 · " + label))
    for kind, label in [("hiperK", "Hiperpotassemia — T apiculada, simétrica, de base estreita"),
                        ("hipoK", "Hipopotassemia — T achatada, onda U proeminente")]:
        t, L = rhythm_with(kind, 64, dur=5.0)
        w(f"ritmo-{kind}.svg", strip(L, t, "V3", 5.0, 30, "V3 · " + label))


def rhythm_with(morph_kind, hr, dur=10.0, seed=5):
    t = np.arange(0, dur, 1 / M.FS)
    v = np.zeros((t.size, 3))
    m = M.morph(morph_kind)
    rr = 60 / hr
    rng = np.random.default_rng(seed)
    q = 0.32
    while q < dur + 0.4:
        v += M.beat_vector(t, m, q, pr=0.16, qt_scale=M.qt_factor(rr))
        q += rr * (1 + rng.normal(0, 0.01))
    L = M.project(v)
    nz = M.noise(t, seed)
    return t, {k: L[k] + nz for k in L}


if __name__ == "__main__":
    import sys
    generate(sys.argv[1])


def cover_line(kind="sinusal", secs=8.4, color="#ffffff", glow="#ff6b5e", fname=None):
    """Traçado luminoso para capas (fundo transparente)."""
    t, L = M.rhythm(kind, dur=secs + 0.2, seed=11)
    x0 = 0
    W, H = secs * MM_S, 34
    base = 22
    sel = t < secs
    xs = x0 + t[sel] * MM_S
    ys = base - L["II"][sel] * 12
    from svgkit import path_from
    d = path_from(xs, ys, 0.05)
    body = f'''<defs><linearGradient id="lg" gradientUnits="userSpaceOnUse" x1="0" x2="{W}" y1="0" y2="0">
<stop offset="0" stop-color="{color}" stop-opacity="0"/><stop offset=".25" stop-color="{color}" stop-opacity=".9"/>
<stop offset=".8" stop-color="{color}" stop-opacity="1"/><stop offset="1" stop-color="{color}" stop-opacity=".2"/></linearGradient>
<filter id="gl" x="-5%" y="-50%" width="110%" height="200%"><feGaussianBlur stdDeviation="1.2"/></filter></defs>
<path d="{d}" fill="none" stroke="{glow}" stroke-width="1.6" opacity=".85" filter="url(#gl)"/>
<path d="{d}" fill="none" stroke="url(#lg)" stroke-width="0.55" stroke-linejoin="round"/>'''
    return svg(W, H, body, title="Traçado")


def generate_covers(out):
    import os
    open(os.path.join(out, "capa-linha.svg"), "w").write(cover_line())
    open(os.path.join(out, "capa-linha-fa.svg"), "w").write(cover_line("fa", glow="#ffb020"))


if __name__ == "__main__":
    import sys
    generate_covers(sys.argv[1])

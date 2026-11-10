"""Figuras de fisiologia cardiovascular — todas desenhadas/calculadas do zero (originais)."""
from __future__ import annotations
import math, os
import numpy as np
import ecg_modelo as M
from svgkit import C, poly, path_from, text, svg, arrow_defs, ecg_grid, FONT

SERIF = "Fraunces, Georgia, serif"


# ------------------------------------------------------------------ utilidades
def pchip(xk, yk, x):
    """Interpolação cúbica monotônica (Fritsch–Carlson)."""
    xk, yk = np.asarray(xk, float), np.asarray(yk, float)
    h = np.diff(xk)
    d = np.diff(yk) / h
    m = np.zeros_like(yk)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xk) - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = np.clip(np.searchsorted(xk, x) - 1, 0, len(h) - 1)
    t = (x - xk[i]) / h[i]
    h00 = (2 * t ** 3 - 3 * t ** 2 + 1); h10 = (t ** 3 - 2 * t ** 2 + t)
    h01 = (-2 * t ** 3 + 3 * t ** 2); h11 = (t ** 3 - t ** 2)
    return h00 * yk[i] + h10 * h[i] * m[i] + h01 * yk[i + 1] + h11 * h[i] * m[i + 1]


class Plot:
    def __init__(self, x, y, w, h, xr, yr):
        self.x, self.y, self.w, self.h, self.xr, self.yr = x, y, w, h, xr, yr

    def X(self, v):
        return self.x + (np.asarray(v, float) - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def Y(self, v):
        return self.y + self.h - (np.asarray(v, float) - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def axes(self, xt=None, yt=None, xl="", yl="", grid=True, fs=2.6, yfmt="{:g}", xfmt="{:g}"):
        o = []
        if grid:
            for v in (yt or []):
                o.append(f'<path d="M{self.x},{self.Y(v):.2f}h{self.w}" stroke="{C["line"]}" stroke-width="0.18"/>')
        o.append(f'<path d="M{self.x},{self.y}V{self.y + self.h}H{self.x + self.w}" fill="none" stroke="{C["ink2"]}" stroke-width="0.35"/>')
        for v in (yt or []):
            o.append(text(self.x - 1.2, self.Y(v) + 0.9, yfmt.format(v), fs, C["muted"], 600, "end"))
        for v in (xt or []):
            o.append(f'<path d="M{self.X(v):.2f},{self.y + self.h}v1" stroke="{C["ink2"]}" stroke-width="0.3"/>')
            o.append(text(self.X(v), self.y + self.h + 3.6, xfmt.format(v), fs, C["muted"], 600, "middle"))
        if xl:
            o.append(text(self.x + self.w / 2, self.y + self.h + 8, xl, fs + 0.3, C["ink2"], 700, "middle"))
        if yl:
            cx, cy = self.x - 9, self.y + self.h / 2
            o.append(text(cx, cy, yl, fs + 0.3, C["ink2"], 700, "middle", extra=f'transform="rotate(-90 {cx} {cy})"'))
        return "\n".join(o)

    def line(self, xs, ys, col, sw=0.6, dash=None, eps=0.02):
        ex = f'stroke-dasharray="{dash}"' if dash else ""
        return poly(self.X(xs), self.Y(ys), col, sw, eps, ex)


def label_pill(x, y, s, col, fs=2.6, anchor="middle"):
    w = len(s) * fs * 0.56 + 3
    x0 = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
    return (f'<rect x="{x0:.2f}" y="{y - fs - 0.6:.2f}" width="{w:.2f}" height="{fs + 2:.2f}" rx="{(fs + 2) / 2:.2f}" fill="{col}"/>'
            + text(x0 + w / 2, y + 0.1, s, fs, "#fff", 700, "middle"))


# ------------------------------------------------------------------ potencial de ação
def pa_ventricular():
    t = np.linspace(-30, 420, 1400)
    v = np.full_like(t, -90.0)
    up = (t >= 0) & (t < 2)
    v[up] = -90 + 112 * (t[up] / 2)
    s1 = (t >= 2) & (t < 12)
    v[s1] = 22 - 17 * (1 - np.exp(-(t[s1] - 2) / 3))
    pl = (t >= 12) & (t < 200)
    v[pl] = 5 - 18 * ((t[pl] - 12) / 188) ** 1.6
    rp = (t >= 200) & (t < 300)
    x = (t[rp] - 200) / 100
    v[rp] = -13 - 77 * (3 * x ** 2 - 2 * x ** 3)
    W, H = 180, 104
    P = Plot(34, 7, 140, 54, (-30, 420), (-100, 50))
    b = [arrow_defs()]
    # períodos refratários
    def band(a, bb, col, lab, row):
        b.append(f'<rect x="{P.X(a):.2f}" y="{P.y}" width="{P.X(bb) - P.X(a):.2f}" height="{P.h}" fill="{col}" opacity="0.09"/>')
        b.append(f'<path d="M{P.X(a):.2f},{P.y + 2 + row * 4.6}H{P.X(bb):.2f}" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/>')
        b.append(text(P.X(bb) + 1.4, P.y + 2.9 + row * 4.6, lab, 2.4, col, 800))
    band(0, 250, C["red"], "Período refratário absoluto", 0)
    band(250, 300, C["amber"], "Relativo", 1)
    band(300, 330, C["green"], "Supranormal", 2)
    b.append(P.axes(xt=[0, 100, 200, 300, 400], yt=[-90, -60, -30, 0, 30], xl="tempo (ms)", yl="Vm (mV)"))
    b.append(P.line(t, v, C["ink"], 0.9))
    for (tt, vv, s) in [(-15, -82, "4"), (-12, 12, "0"), (18, 18, "1"), (100, 10, "2"), (264, -40, "3"), (370, -82, "4")]:
        b.append(f'<circle cx="{P.X(tt):.2f}" cy="{P.Y(vv):.2f}" r="2.3" fill="{C["violet"]}"/>')
        b.append(text(P.X(tt), P.Y(vv) + 0.95, s, 2.7, "#fff", 800, "middle"))
    # correntes (diagrama de Gantt)
    rows = [("I<tspan baseline-shift='sub' font-size='1.9'>Na</tspan> (Nav1.5)", 0, 3, C["blue"], "entrada rápida de Na⁺ → fase 0"),
            ("I<tspan baseline-shift='sub' font-size='1.9'>to</tspan>", 2, 20, C["sky"], "saída transitória de K⁺ → entalhe da fase 1"),
            ("I<tspan baseline-shift='sub' font-size='1.9'>Ca,L</tspan> (Cav1.2)", 3, 210, C["red"], "entrada de Ca²⁺ → platô e gatilho da contração"),
            ("I<tspan baseline-shift='sub' font-size='1.9'>Kr</tspan> · I<tspan baseline-shift='sub' font-size='1.9'>Ks</tspan>", 60, 300, C["teal"], "saída de K⁺ retardada → repolarização (fase 3)"),
            ("I<tspan baseline-shift='sub' font-size='1.9'>K1</tspan> (Kir2.1)", 240, 420, C["green"], "mantém repouso em −90 mV (fase 4)")]
    for i, (nm, a, bb, col, desc) in enumerate(rows):
        y = 71 + i * 6.4
        b.append(text(P.x - 2, y + 1, nm, 2.6, col, 800, "end"))
        b.append(f'<rect x="{P.X(a):.2f}" y="{y - 1.8}" width="{max(P.X(bb) - P.X(a), 1.2):.2f}" height="3.6" rx="1.8" fill="{col}" opacity="0.85"/>')
        if P.X(bb) - P.X(a) > 40:
            b.append(text(P.X(a) + 2, y + 0.85, desc, 2.2, "#fff", 700))
        else:
            b.append(text(P.X(bb) + 1.5, y + 0.85, desc, 2.3, C["ink2"], 600))
    return svg(W, H, "\n".join(b), title="Potencial de ação ventricular")


def pa_nodal():
    W, H = 180, 92
    P = Plot(22, 6, 150, 58, (0, 1800), (-75, 25))
    b = [arrow_defs(), P.axes(xt=[0, 400, 800, 1200, 1600], yt=[-60, -40, -20, 0, 20], xl="tempo (ms)", yl="Vm (mV)")]

    def cycle(t0, slope_ms, mdp, thr=-40, up=60, rep=130):
        ts, vs = [], []
        # fase 4
        d4 = (thr - mdp) / slope_ms
        tt = np.linspace(0, d4, 60)
        ts += list(t0 + tt); vs += list(mdp + slope_ms * tt + 1.8 * np.sin(np.pi * tt / d4))
        # fase 0
        tt = np.linspace(0, up, 30)
        ts += list(t0 + d4 + tt); vs += list(thr + 50 * (1 - np.cos(np.pi * tt / up)) / 2)
        # fase 3
        tt = np.linspace(0, rep, 50)
        ts += list(t0 + d4 + up + tt); vs += list(thr + 50 - (thr + 50 - mdp) * (1 - np.cos(np.pi * tt / rep)) / 2)
        return ts, vs, t0 + d4 + up + rep

    def train(slope, mdp, col, sw, dash=None, n=4):
        T, V = [], []
        t0 = 0
        for _ in range(n):
            ts, vs, t0 = cycle(t0, slope, mdp)
            T += ts; V += vs
        T, V = np.array(T), np.array(V)
        sel = T <= 1800
        return P.line(T[sel], V[sel], col, sw, dash)
    b.append(f'<path d="M{P.x},{P.Y(-40):.2f}h{P.w}" stroke="{C["muted"]}" stroke-width="0.3" stroke-dasharray="1.2 1"/>')
    b.append(text(P.x + P.w - 0.5, P.Y(-40) - 1, "limiar ≈ −40 mV", 2.3, C["muted"], 700, "end"))
    b.append(train(0.035, -60, C["blue"], 0.6, "1.6 1"))
    b.append(train(0.055, -60, C["red"], 0.6, "0.6 0.8"))
    b.append(train(0.042, -60, C["ink"], 0.95))
    lg = [(C["ink"], "basal (~70 bpm)", None), (C["red"], "simpático: ↑ I<tspan baseline-shift='sub' font-size='1.7'>f</tspan>/I<tspan baseline-shift='sub' font-size='1.7'>Ca</tspan> → fase 4 mais íngreme", "0.6 0.8"),
          (C["blue"], "vagal (ACh): ↑ I<tspan baseline-shift='sub' font-size='1.7'>K,ACh</tspan>, ↓ I<tspan baseline-shift='sub' font-size='1.7'>f</tspan> → fase 4 mais lenta", "1.6 1")]
    for i, (col, s, dash) in enumerate(lg):
        y = H - 13 + i * 4.4
        x = 24
        ex = f'stroke-dasharray="{dash}"' if dash else ""
        b.append(f'<path d="M{x},{y - 0.8}h6" stroke="{col}" stroke-width="0.9" {ex}/>')
        b.append(text(x + 7.5, y, s, 2.4, C["ink2"], 600))
    # fases
    for (tt, vv, s) in [(250, -58, "4"), (470, -14, "0"), (640, -22, "3")]:
        b.append(f'<circle cx="{P.X(tt):.2f}" cy="{P.Y(vv):.2f}" r="2.3" fill="{C["violet"]}"/>')
        b.append(text(P.X(tt), P.Y(vv) + 0.95, s, 2.7, "#fff", 800, "middle"))
    return svg(W, H, "\n".join(b), title="Potencial de ação do nó sinusal")


# ------------------------------------------------------------------ Wiggers
def wiggers():
    t = np.linspace(0, 0.8, 900)
    lv = pchip([0, .04, .09, .13, .17, .19, .23, .27, .32, .40, .47, .50, .535, .565, .58, .62, .70, .80],
               [6, 6, 10.5, 8, 9, 14, 82, 110, 122, 115, 100, 90, 40, 9, 5, 3, 4.5, 6], t)
    ao = np.where(t < .23, 86 * np.exp(-t / 3.93), 0)
    ej = (t >= .23) & (t <= .50)
    ao[ej] = pchip([.23, .27, .32, .40, .47, .50], [81, 107, 118, 112, 97, 90], t[ej])
    nt = (t > .50) & (t <= .53)
    ao[nt] = pchip([.50, .508, .518, .53], [90, 86.5, 93, 92], t[nt])
    di = t > .53
    ao[di] = 92 * np.exp(-(t[di] - .53) / 3.93)
    la = pchip([0, .07, .13, .19, .23, .35, .50, .575, .64, .72, .80], [4, 9, 4.5, 6.5, 2.5, 6, 10, 12, 5, 4, 4], t)
    vol = pchip([0, .04, .14, .19, .23, .30, .40, .50, .58, .63, .68, .80], [108, 108.5, 120, 120, 120, 86, 61, 50, 50, 84, 100, 108], t)
    ecg_v = M.beat_vector(t, M.morph_normal(), 0.16, pr=0.16)
    ecg = M.project(ecg_v)["II"]
    W, H = 182, 176
    X0, PW = 24, 150
    Pe = Plot(X0, 18, PW, 18, (0, .8), (-0.5, 1.7))
    Pp = Plot(X0, 42, PW, 64, (0, .8), (0, 130))
    Pv = Plot(X0, 114, PW, 32, (0, .8), (40, 130))
    Ps = Plot(X0, 152, PW, 10, (0, .8), (-1, 1))
    b = [arrow_defs()]
    phases = [(0, .14, "Sístole\natrial", C["violet"]), (.17, .23, "Contração\nisovolumétrica", C["red"]),
              (.23, .50, "Ejeção\n(rápida → lenta)", C["coral"]), (.50, .575, "Relaxamento\nisovolumétrico", C["blue"]),
              (.575, .68, "Enchimento\nrápido", C["teal"]), (.68, .80, "Diástase", C["sky"])]
    for (a, bb, lab, col) in phases:
        b.append(f'<rect x="{Pp.X(a):.2f}" y="12" width="{Pp.X(bb) - Pp.X(a):.2f}" height="{Ps.y + Ps.h - 12}" fill="{col}" opacity="0.07"/>')
        for k, ln in enumerate(lab.split("\n")):
            b.append(text((Pp.X(a) + Pp.X(bb)) / 2, 5 + k * 3.1, ln, 2.25, col, 800, "middle"))
    b.append(f'<path d="M{Pp.X(.14):.2f},12V{Ps.y + Ps.h}" stroke="{C["muted"]}" stroke-width="0.2" stroke-dasharray="0.8 0.8"/>')
    # ECG
    b.append(Pe.line(t, ecg, C["ink"], 0.55))
    b.append(text(X0 - 2, Pe.y + 10, "ECG", 2.6, C["ink"], 800, "end"))
    for (tt, s) in [(.075, "P"), (.205, "QRS"), (.47, "T")]:
        b.append(text(Pe.X(tt), Pe.y + 1.5, s, 2.4, C["muted"], 800, "middle"))
    # pressões
    b.append(Pp.axes(yt=[0, 40, 80, 120], yl="Pressão (mmHg)"))
    b.append(Pp.line(t, ao, C["red"], 0.9))
    b.append(Pp.line(t, lv, C["ink"], 0.9))
    b.append(Pp.line(t, la, C["blue"], 0.8))
    b.append(text(Pp.X(.30), Pp.Y(126), "Aorta", 2.6, C["red"], 800, "end"))
    b.append(text(Pp.X(.36), Pp.Y(124), "VE", 2.6, C["ink"], 800))
    b.append(text(Pp.X(.43), Pp.Y(15), "AE", 2.6, C["blue"], 800))
    b.append(text(Pp.X(.07), Pp.Y(14), "a", 2.5, C["blue"], 800, "middle"))
    b.append(text(Pp.X(.19), Pp.Y(11), "c", 2.5, C["blue"], 800, "middle"))
    b.append(text(Pp.X(.575), Pp.Y(16), "v", 2.5, C["blue"], 800, "middle"))
    b.append(text(Pp.X(.52), Pp.Y(99), "incisura", 2.3, C["red"], 700, "start"))
    evs = [(.17, 12, "Fecha mitral"), (.23, 81, "Abre aórtica"), (.50, 90, "Fecha aórtica"), (.575, 9, "Abre mitral")]
    for (tt, pp, s) in evs:
        b.append(f'<circle cx="{Pp.X(tt):.2f}" cy="{Pp.Y(pp):.2f}" r="1.1" fill="#fff" stroke="{C["ink"]}" stroke-width="0.45"/>')
    b.append(label_pill(Pp.X(.17) - 1, Pp.Y(30), "fecha mitral", C["ink2"], 2.1, "end"))
    b.append(label_pill(Pp.X(.23) - 1, Pp.Y(70), "abre aórtica", C["red"], 2.1, "end"))
    b.append(label_pill(Pp.X(.50) + 1.5, Pp.Y(72), "fecha aórtica", C["red"], 2.1, "start"))
    b.append(label_pill(Pp.X(.575) + 1.5, Pp.Y(30), "abre mitral", C["ink2"], 2.1, "start"))
    # volume
    b.append(Pv.axes(yt=[50, 90, 120], xt=None, yl="Volume VE (mL)"))
    b.append(Pv.line(t, vol, C["teal"], 0.9))
    b.append(text(Pv.X(.205), Pv.Y(124), "VDF 120", 2.4, C["teal"], 800, "middle"))
    b.append(text(Pv.X(.54), Pv.Y(44), "VSF 50", 2.4, C["teal"], 800, "middle"))
    b.append(f'<path d="M{Pv.X(.44):.2f},{Pv.Y(120):.2f}V{Pv.Y(51):.2f}" stroke="{C["teal"]}" stroke-width="0.4" marker-start="url(#ar-teal)" marker-end="url(#ar-teal)"/>')
    b.append(text(Pv.X(.445) + 1, Pv.Y(88), "VS = 70 mL · FE ≈ 58%", 2.4, C["teal"], 800))
    # fonocardiograma
    rng = np.random.default_rng(2)
    snd = np.zeros_like(t)
    for (c0, w, a) in [(.185, .014, 1), (.51, .011, .85), (.625, .012, .25), (.105, .01, .2)]:
        snd += a * np.exp(-0.5 * ((t - c0) / w) ** 2) * np.sin(2 * np.pi * 160 * t + rng.uniform(0, 6))
    b.append(Ps.line(t, snd, C["violet"], 0.4, eps=0.005))
    b.append(text(X0 - 2, Ps.y + 6, "Bulhas", 2.6, C["violet"], 800, "end"))
    for (tt, s) in [(.185, "B1"), (.51, "B2"), (.625, "(B3)"), (.105, "(B4)")]:
        b.append(text(Ps.X(tt), Ps.y + Ps.h + 3.6, s, 2.4, C["violet"], 800, "middle"))
    b.append(f'<path d="M{X0},{H - 4.5}H{X0 + PW}" stroke="{C["ink2"]}" stroke-width="0.3"/>')
    for v in [0, .2, .4, .6, .8]:
        b.append(text(Pp.X(v), H - 1, f"{v:.1f} s".replace(".", ","), 2.3, C["muted"], 600, "middle"))
    return svg(W, H, "\n".join(b), title="Diagrama de Wiggers")


# ------------------------------------------------------------------ alça P-V
def loop(edv, esv, popen, pes, ped, pmax_bump=28, n=60):
    s = np.linspace(0, 1, n)
    Vej = edv - (edv - esv) * (s ** 0.85)
    Pej = popen * (1 - s) + pes * s + pmax_bump * np.sin(np.pi * s) ** 1.2
    Vfill = np.linspace(esv, edv, n)
    pmin = 3
    Pfill = pmin + (ped - pmin) * ((Vfill - esv) / (edv - esv)) ** 2.2
    V = np.concatenate([[edv], Vej, [esv], Vfill])
    P = np.concatenate([[ped], Pej, [pmin + 1], Pfill])
    return V, P


def alca_pv():
    W, H = 180, 112
    P = Plot(24, 8, 92, 86, (0, 160), (0, 160))
    b = [arrow_defs(), P.axes(xt=[0, 40, 80, 120, 160], yt=[0, 40, 80, 120, 160], xl="Volume do VE (mL)", yl="Pressão do VE (mmHg)")]
    V = np.linspace(8, 160, 100)
    b.append(P.line(V, 0.8 * np.exp(0.03 * (V - 50)) + 2, C["blue"], 0.45, "1.4 1"))
    b.append(P.line(np.array([10, 66]), 2.5 * (np.array([10, 66]) - 10), C["red"], 0.45, "1.4 1"))
    b.append(text(P.X(60), P.Y(150), "RPVSF (elastância Ees)", 2.4, C["red"], 800, "middle"))
    b.append(text(P.X(150), P.Y(40), "RPVDF", 2.4, C["blue"], 800, "end"))
    Vl, Pl = loop(120, 50, 80, 100, 8.5)
    pts = " ".join(f"{P.X(a):.2f},{P.Y(c):.2f}" for a, c in zip(Vl, Pl))
    b.append(f'<polygon points="{pts}" fill="{C["coral"]}" fill-opacity="0.16" stroke="{C["ink"]}" stroke-width="0.9" stroke-linejoin="round"/>')
    for (v, p, s, dx, dy, anc) in [(120, 8.5, "A", 2, 4, "start"), (120, 80, "B", 2, 1, "start"), (50, 100, "C", -2, -1, "end"), (50, 4, "D", -2, 3, "end")]:
        b.append(f'<circle cx="{P.X(v):.2f}" cy="{P.Y(p):.2f}" r="1.5" fill="{C["violet"]}"/>')
        b.append(text(P.X(v) + dx, P.Y(p) + dy, s, 3, C["violet"], 800, anc))
    b.append(f'<path d="M{P.X(50):.2f},{P.Y(-0.1) - 3:.2f}H{P.X(120):.2f}" stroke="{C["teal"]}" stroke-width="0.45" marker-start="url(#ar-teal)" marker-end="url(#ar-teal)"/>')
    b.append(text(P.X(85), P.Y(0) - 4.4, "VS = VDF − VSF", 2.4, C["teal"], 800, "middle"))
    b.append(text(P.X(85), P.Y(60), "trabalho", 2.5, C["ink2"], 700, "middle"))
    b.append(text(P.X(85), P.Y(52), "sistólico", 2.5, C["ink2"], 700, "middle"))
    # legenda das fases
    lg = [("A → B", "contração isovolumétrica (todas as valvas fechadas)"), ("B", "abre a aórtica (P do VE supera a diastólica da aorta)"),
          ("B → C", "ejeção"), ("C", "fecha a aórtica → volume sistólico final"),
          ("C → D", "relaxamento isovolumétrico"), ("D", "abre a mitral"),
          ("D → A", "enchimento ao longo da RPVDF"), ("A", "fecha a mitral → volume diastólico final")]
    for i, (k, s) in enumerate(lg):
        y = 14 + i * 9.6
        b.append(f'<rect x="124" y="{y - 3.6}" width="13" height="5.2" rx="2.6" fill="{C["violet"]}"/>')
        b.append(text(130.5, y + 0.1, k, 2.4, "#fff", 800, "middle"))
        words, line, lines = s.split(" "), "", []
        for wd in words:
            if len(line + wd) > 24:
                lines.append(line); line = ""
            line += wd + " "
        lines.append(line)
        for j, ln in enumerate(lines[:3]):
            b.append(text(139, y + j * 2.9 - 0.2, ln.strip(), 2.2, C["ink2"], 600))
    return svg(W, H, "\n".join(b), title="Alça pressão–volume do VE")


def alca_variacoes():
    W, H = 182, 66
    b = [arrow_defs()]
    base = loop(120, 50, 80, 100, 8.5)
    cases = [("↑ Pré-carga", loop(150, 55, 80, 102, 13), "VDF ↑ → VS ↑ (Frank-Starling)", C["teal"], None),
             ("↑ Pós-carga", loop(125, 72, 110, 128, 9.5, 22), "P aórtica ↑ → VSF ↑ → VS ↓", C["red"], None),
             ("↑ Contratilidade", loop(120, 30, 80, 108, 8.5, 30), "Ees ↑ → VSF ↓ → VS ↑ e FE ↑", C["violet"], 4.0)]
    for i, (nm, (V, Pp), desc, col, ees) in enumerate(cases):
        ox = 4 + i * 60
        P = Plot(ox + 8, 9, 46, 42, (0, 170), (0, 150))
        b.append(text(ox + 31, 5, nm, 3.2, col, 800, "middle", family=SERIF))
        b.append(P.axes(xt=[0, 80, 160], yt=[0, 75, 150], fs=2.1))
        pts = " ".join(f"{P.X(a):.2f},{P.Y(c):.2f}" for a, c in zip(*base))
        b.append(f'<polygon points="{pts}" fill="none" stroke="{C["muted"]}" stroke-width="0.5" stroke-dasharray="1 0.8"/>')
        pts = " ".join(f"{P.X(a):.2f},{P.Y(c):.2f}" for a, c in zip(V, Pp))
        b.append(f'<polygon points="{pts}" fill="{col}" fill-opacity="0.15" stroke="{col}" stroke-width="0.8"/>')
        e = ees or 2.5
        xs = np.array([10, 10 + 140 / e])
        b.append(P.line(xs, e * (xs - 10), col if ees else C["muted"], 0.4, "1 0.8"))
        b.append(text(ox + 31, H - 3, desc, 2.3, C["ink2"], 700, "middle"))
    return svg(W, H, "\n".join(b), title="Alça P-V: pré-carga, pós-carga e contratilidade")


# ------------------------------------------------------------------ Frank–Starling e Guyton
def frank_starling():
    W, H = 88, 70
    P = Plot(16, 6, 66, 48, (0, 30), (0, 130))
    x = np.linspace(0, 30, 200)
    b = [arrow_defs(), P.axes(xt=[0, 10, 20, 30], yt=[0, 40, 80, 120], xl="Pressão diastólica final do VE (mmHg)", yl="Volume sistólico (mL)", fs=2.3)]
    b.append(P.line(x, 128 * (1 - np.exp(-x / 6)), C["violet"], 0.8))
    b.append(P.line(x, 98 * (1 - np.exp(-x / 7)), C["ink"], 0.9))
    b.append(P.line(x, 55 * (1 - np.exp(-x / 9)), C["red"], 0.8))
    b.append(text(P.X(14), P.Y(122), "↑ inotropismo", 2.3, C["violet"], 800, "end"))
    b.append(text(P.X(29.5), P.Y(101), "normal", 2.3, C["ink"], 800, "end"))
    b.append(text(P.X(29.5), P.Y(44), "IC sistólica", 2.3, C["red"], 800, "end"))
    pts = [(8, 98 * (1 - math.exp(-8 / 7)), C["ink"]), (24, 55 * (1 - math.exp(-24 / 9)), C["red"])]
    for (xx, yy, col) in pts:
        b.append(f'<circle cx="{P.X(xx):.2f}" cy="{P.Y(yy):.2f}" r="1.3" fill="{col}"/>')
    b.append(f'<path d="M{P.X(23):.2f},{P.Y(53):.2f} L{P.X(15):.2f},{P.Y(48):.2f}" stroke="{C["teal"]}" stroke-width="0.5" marker-end="url(#ar-teal)"/>')
    b.append(text(P.X(18), P.Y(55), "diurético", 2.2, C["teal"], 800, "middle"))
    b.append(f'<path d="M{P.X(24):.2f},{P.Y(57):.2f} L{P.X(24):.2f},{P.Y(84):.2f}" stroke="{C["violet"]}" stroke-width="0.5" marker-end="url(#ar-violet)"/>')
    b.append(text(P.X(23.4), P.Y(73), "inotrópico", 2.2, C["violet"], 800, "end"))
    return svg(W, H, "\n".join(b), title="Curvas de Frank-Starling")


def guyton():
    W, H = 88, 70
    P = Plot(16, 6, 66, 48, (-4, 12), (0, 15))
    x = np.linspace(-4, 12, 300)
    vr = lambda pmsf: np.clip(5 * (pmsf - x) / 7, 0, None) * np.where(x < 0, 0, 1) + np.where(x < 0, 5 * pmsf / 7, 0)
    co = lambda k: np.clip(k / (1 + np.exp(-(x - 1.2) / 1.0)), 0, None)
    b = [arrow_defs(), P.axes(xt=[-4, 0, 4, 8, 12], yt=[0, 5, 10, 15], xl="Pressão atrial direita (mmHg)", yl="Débito / retorno (L/min)", fs=2.3)]
    b.append(P.line(x, co(11), C["red"], 0.85))
    b.append(P.line(x, co(14.5), C["red"], 0.55, "1.2 0.8"))
    b.append(P.line(x, vr(7), C["blue"], 0.85))
    b.append(P.line(x, vr(10), C["blue"], 0.55, "1.2 0.8"))
    b.append(text(P.X(11.5), P.Y(9.6), "débito cardíaco", 2.2, C["red"], 800, "end"))
    b.append(text(P.X(11.5), P.Y(13.4), "↑ simpático", 2.1, C["red"], 700, "end"))
    b.append(text(P.X(-3.6), P.Y(7.6), "RV com ↑ volemia", 2.1, C["blue"], 700))
    b.append(text(P.X(-3.6), P.Y(5.5), "retorno venoso", 2.2, C["blue"], 800))
    b.append(f'<circle cx="{P.X(7):.2f}" cy="{P.Y(0):.2f}" r="1.1" fill="{C["blue"]}"/>')
    b.append(text(P.X(7), P.Y(0) - 2, "Psm", 2.2, C["blue"], 800, "middle"))
    # equilíbrio
    eq = x[np.argmin(np.abs(co(11) - vr(7)))]
    b.append(f'<circle cx="{P.X(eq):.2f}" cy="{P.Y(5 * (7 - eq) / 7):.2f}" r="1.4" fill="{C["ink"]}"/>')
    b.append(f'<path d="M{P.X(eq):.2f},{P.Y(5 * (7 - eq) / 7):.2f} L{P.X(-1.2):.2f},{P.Y(11):.2f}" stroke="{C["ink"]}" stroke-width="0.3"/>')
    b.append(label_pill(P.X(-1.2), P.Y(11.4), "equilíbrio: DC = RV", C["ink"], 2.1))
    return svg(W, H, "\n".join(b), title="Curvas de Guyton")


# ------------------------------------------------------------------ derivações
def hexaxial():
    W, H = 180, 98
    cx, cy, R = 50, 47, 34
    b = [arrow_defs()]
    def sector(a1, a2, col):
        p1 = (cx + R * math.cos(math.radians(a1)), cy + R * math.sin(math.radians(a1)))
        p2 = (cx + R * math.cos(math.radians(a2)), cy + R * math.sin(math.radians(a2)))
        large = 1 if (a2 - a1) % 360 > 180 else 0
        return f'<path d="M{cx},{cy} L{p1[0]:.2f},{p1[1]:.2f} A{R},{R} 0 {large} 1 {p2[0]:.2f},{p2[1]:.2f} Z" fill="{col}" opacity="0.16"/>'
    b.append(sector(-30, 90, C["teal"]))
    b.append(sector(-90, -30, C["blue"]))
    b.append(sector(90, 180, C["amber"]))
    b.append(sector(180, 270, C["red"]))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{C["line"]}" stroke-width="0.4"/>')
    leads = [("D1", 0), ("D2", 60), ("D3", 120), ("aVF", 90), ("aVL", -30), ("aVR", -150)]
    for nm, a in leads:
        r = math.radians(a)
        x1, y1 = cx - R * math.cos(r), cy - R * math.sin(r)
        x2, y2 = cx + (R + 1) * math.cos(r), cy + (R + 1) * math.sin(r)
        b.append(f'<path d="M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}" stroke="{C["ink"]}" stroke-width="0.45" marker-end="url(#ar-ink)"/>')
        lx, ly = cx + (R + 6.5) * math.cos(r), cy + (R + 6.5) * math.sin(r)
        b.append(text(lx, ly + 1.1, nm, 3, C["ink"], 800, "middle"))
        b.append(text(cx + (R - 5) * math.cos(r) + 2.4 * math.sin(r), cy + (R - 5) * math.sin(r) - 2.4 * math.cos(r) + 0.9, f"{a:+d}°".replace("+0", "0"), 2.1, C["muted"], 700, "middle"))
    b.append(text(cx + 2, cy - R - 1.6, "−90°", 2.1, C["muted"], 700, "start"))
    b.append(text(cx - R - 1.5, cy + 4, "±180°", 2.1, C["muted"], 700, "end"))
    for (a, s, col) in [(30, "normal", C["teal"]), (-60, "desvio E", C["blue"]), (135, "desvio D", C["amber"]), (-135, "extremo", C["red"])]:
        r = math.radians(a)
        b.append(text(cx + 19 * math.cos(r), cy + 19 * math.sin(r) + 1, s, 2.5, col, 800, "middle"))
    b.append(text(cx, H - 2, "SBC 2022: eixo normal do QRS entre −30° e +90°", 2.5, C["ink2"], 700, "middle"))
    # triângulo de Einthoven
    ox, oy = 112, 14
    RA, LA, LL = (ox, oy), (ox + 56, oy), (ox + 28, oy + 50)
    b.append(f'<path d="M{RA[0]},{RA[1]} L{LA[0]},{LA[1]} L{LL[0]},{LL[1]} Z" fill="{C["blue"]}" fill-opacity="0.05" stroke="{C["blue"]}" stroke-width="0.5"/>')
    b.append(text(ox + 28, oy + 22, "Einthoven", 3.2, C["blue"], 800, "middle", family=SERIF))
    b.append(text(ox + 28, oy + 26.5, "D2 = D1 + D3", 2.6, C["ink2"], 700, "middle"))
    for (p, s, dx, dy) in [(RA, "BD (−)", -2, -2.5), (LA, "BE (+)", 2, -2.5), (LL, "PE (+)", 0, 5)]:
        b.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="2" fill="{C["ink"]}"/>')
        b.append(text(p[0] + dx, p[1] + dy, s, 2.5, C["ink"], 800, "middle" if dx == 0 else ("end" if dx < 0 else "start")))
    b.append(text(ox + 28, oy - 2.5, "D1: BD → BE", 2.4, C["blue"], 700, "middle"))
    b.append(text(ox + 8, oy + 34, "D2", 2.6, C["blue"], 800, "end"))
    b.append(text(ox + 48, oy + 34, "D3", 2.6, C["blue"], 800, "start"))
    b.append(text(ox + 28, oy + 62, "Goldberger: aVR, aVL, aVF = eletrodo explorador", 2.3, C["ink2"], 600, "middle"))
    b.append(text(ox + 28, oy + 65.5, "vs. média dos outros dois (central)", 2.3, C["ink2"], 600, "middle"))
    return svg(W, H, "\n".join(b), title="Sistema hexaxial")


def precordiais():
    W, H = 180, 92
    b = [arrow_defs()]
    # tórax frontal
    ox = 8
    b.append(f'<path d="M{ox + 14},10 C{ox + 26},6 {ox + 36},6 {ox + 40},4 L{ox + 52},4 C{ox + 56},6 {ox + 66},6 {ox + 78},10 C{ox + 86},26 {ox + 88},52 {ox + 84},86 L{ox + 8},86 C{ox + 4},52 {ox + 6},26 {ox + 14},10 Z" fill="#fff4ef" stroke="{C["ink2"]}" stroke-width="0.5"/>')
    b.append(f'<rect x="{ox + 43}" y="12" width="6" height="40" rx="2" fill="#f1e2da" stroke="{C["muted"]}" stroke-width="0.3"/>')
    for i, y in enumerate([18, 25, 32, 39, 46, 53]):
        b.append(f'<path d="M{ox + 43},{y} C{ox + 30},{y + 2} {ox + 18},{y + 6} {ox + 10},{y + 12}" fill="none" stroke="{C["line"]}" stroke-width="1.2"/>')
        b.append(f'<path d="M{ox + 49},{y} C{ox + 62},{y + 2} {ox + 74},{y + 6} {ox + 82},{y + 12}" fill="none" stroke="{C["line"]}" stroke-width="1.2"/>')
    b.append(f'<path d="M{ox + 28},8 L{ox + 28},86" stroke="{C["muted"]}" stroke-width="0.25" stroke-dasharray="1 1"/>')
    b.append(f'<path d="M{ox + 64},8 L{ox + 64},86" stroke="{C["muted"]}" stroke-width="0.25" stroke-dasharray="1 1"/>')
    b.append(text(ox + 64, 89.5, "linha hemiclavicular E", 2, C["muted"], 600, "middle"))
    pts = [("V1", ox + 41, 39.5), ("V2", ox + 51, 39.5), ("V3", ox + 57, 44), ("V4", ox + 64, 48), ("V5", ox + 73, 49), ("V6", ox + 81, 50)]
    cols = [C["blue"], C["blue"], C["teal"], C["teal"], C["amber"], C["amber"]]
    for (nm, x, y), col in zip(pts, cols):
        b.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{col}" stroke="#fff" stroke-width="0.5"/>')
        b.append(text(x, y + 0.9, nm[1], 2.4, "#fff", 800, "middle"))
    b.append(text(ox + 46, 70, "V1/V2: 4º EIC paraesternal D/E", 2.3, C["ink2"], 700, "middle"))
    b.append(text(ox + 46, 74, "V4: 5º EIC, linha hemiclavicular", 2.3, C["ink2"], 700, "middle"))
    b.append(text(ox + 46, 78, "V3 entre V2 e V4 · V5 axilar anterior", 2.3, C["ink2"], 700, "middle"))
    b.append(text(ox + 46, 82, "V6 axilar média (mesmo nível de V4)", 2.3, C["ink2"], 700, "middle"))
    # plano horizontal
    cx, cy = 140, 50
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="34" ry="24" fill="#fff4ef" stroke="{C["ink2"]}" stroke-width="0.5"/>')
    b.append(f'<path d="M{cx - 8},{cy + 2} C{cx - 10},{cy - 12} {cx + 6},{cy - 16} {cx + 14},{cy - 6} C{cx + 20},{cy + 2} {cx + 14},{cy + 10} {cx + 4},{cy + 10} C{cx - 2},{cy + 10} {cx - 6},{cy + 8} {cx - 8},{cy + 2} Z" fill="{C["coral"]}" fill-opacity="0.55" stroke="{C["red"]}" stroke-width="0.4"/>')
    b.append(text(cx, cy - 26, "Anterior", 2.4, C["muted"], 700, "middle"))
    b.append(text(cx, cy + 29, "Posterior", 2.4, C["muted"], 700, "middle"))
    b.append(text(cx - 37, cy + 1, "D", 2.6, C["muted"], 800, "end"))
    b.append(text(cx + 37, cy + 1, "E", 2.6, C["muted"], 800, "start"))
    angs = [118, 96, 76, 58, 34, 10]
    for (nm, a), col in zip(zip(["V1", "V2", "V3", "V4", "V5", "V6"], angs), cols):
        r = math.radians(a)
        ex, ey = cx + 31 * math.cos(r) * 1.0, cy - 21 * math.sin(r)
        b.append(f'<path d="M{cx + 2},{cy} L{ex:.2f},{ey:.2f}" stroke="{col}" stroke-width="0.5" marker-end="url(#ar-{"blue" if col == C["blue"] else ("teal" if col == C["teal"] else "amber")})"/>')
        b.append(text(cx + 36 * math.cos(r), cy - 25 * math.sin(r) + 1, nm, 2.6, col, 800, "middle"))
    b.append(text(cx, H - 2, "V1–V2 septais · V3–V4 anteriores · V5–V6 laterais", 2.4, C["ink2"], 700, "middle"))
    return svg(W, H, "\n".join(b), title="Derivações precordiais")


# ------------------------------------------------------------------ Starling capilar e pressões
def starling_capilar():
    W, H = 180, 74
    b = [arrow_defs(), '<defs><linearGradient id="cap" x1="0" x2="1"><stop offset="0" stop-color="#e5484d"/><stop offset="1" stop-color="#5b5bd6"/></linearGradient></defs>']
    b.append(f'<rect x="10" y="20" width="160" height="10" rx="5" fill="url(#cap)" opacity="0.9"/>')
    b.append(f'<path d="M10,20 h160 M10,30 h160" stroke="#fff" stroke-width="0.6" stroke-dasharray="3 1.5"/>')
    b.append(text(12, 17, "extremidade arteriolar", 2.6, C["red"], 800))
    b.append(text(168, 17, "extremidade venular", 2.6, C["violet"], 800, "end"))
    for x in (30, 50):
        b.append(f'<path d="M{x},31 v10" stroke="{C["teal"]}" stroke-width="0.9" marker-end="url(#ar-teal)"/>')
        b.append(f'<path d="M{x},19 v-9" stroke="{C["teal"]}" stroke-width="0.9" marker-end="url(#ar-teal)"/>')
    for x in (130, 150):
        b.append(f'<path d="M{x},42 v-10" stroke="{C["blue"]}" stroke-width="0.6" marker-end="url(#ar-blue)"/>')
    b.append(text(40, 47, "filtração líquida", 2.6, C["teal"], 800, "middle"))
    b.append(text(140, 47, "reabsorção (pequena/transitória)", 2.6, C["blue"], 800, "middle"))
    b.append(f'<path d="M95,34 C95,44 100,50 110,52" fill="none" stroke="{C["amber"]}" stroke-width="0.8" marker-end="url(#ar-amber)"/>')
    b.append(text(112, 53, "linfa: ~8 L/dia de linfa periférica → ~4 L/dia ao sangue", 2.4, C["amber"], 800))
    b.append(text(90, 60, "J", 3.4, C["ink"], 800, "end", family=SERIF))
    b.append(text(91, 60, "v = K<tspan baseline-shift='sub' font-size='2'>f</tspan> · [(P<tspan baseline-shift='sub' font-size='2'>c</tspan> − P<tspan baseline-shift='sub' font-size='2'>i</tspan>) − σ (π<tspan baseline-shift='sub' font-size='2'>c</tspan> − π<tspan baseline-shift='sub' font-size='2'>gl</tspan>)]", 3.2, C["ink"], 700, "start", family=SERIF))
    b.append(text(90, 66.5, "π do espaço sob o glicocálice (π gl) substitui o π intersticial clássico — modelo revisado (Levick &amp; Michel, 2010)", 2.3, C["ink2"], 600, "middle"))
    b.append(text(90, 7, "Pc ↓ ao longo do capilar (≈ 35 → 15 mmHg); πc ≈ 25 mmHg quase constante", 2.5, C["ink2"], 700, "middle"))
    return svg(W, H, "\n".join(b), title="Forças de Starling no capilar")


def pressoes_circulacao():
    W, H = 180, 84
    segs = ["Aorta", "Grandes\nartérias", "Pequenas\nartérias", "Arteríolas", "Capilares", "Vênulas", "Veias", "Veias\ncavas"]
    n = len(segs)
    P = Plot(22, 8, 150, 46, (0, n), (0, 130))
    x = np.linspace(0, n, 500)
    mean = pchip([0, 1, 2, 3, 3.5, 4, 5, 6, 7, 8], [96, 94, 88, 80, 55, 32, 16, 12, 6, 2], x)
    amp = pchip([0, 1, 2, 3, 3.7, 4, 8], [22, 26, 20, 12, 2, 0, 0], x)
    puls = mean + amp * np.sin(2 * np.pi * x * 2.2)
    b = [arrow_defs(), P.axes(yt=[0, 40, 80, 120], yl="Pressão (mmHg)", fs=2.3)]
    for i in range(n):
        if i % 2 == 0:
            b.append(f'<rect x="{P.X(i):.2f}" y="{P.y}" width="{P.w / n:.2f}" height="{P.h}" fill="{C["ink"]}" opacity="0.03"/>')
        for k, ln in enumerate(segs[i].split("\n")):
            b.append(text(P.X(i + 0.5), P.y + P.h + 3.6 + k * 2.8, ln, 2.2, C["ink2"], 700, "middle"))
    b.append(P.line(x, puls, C["red"], 0.6))
    b.append(P.line(x, mean, C["ink"], 0.6, "1.2 0.8"))
    b.append(label_pill(P.X(3.5), P.Y(98), "maior queda: arteríolas (resistência)", C["red"], 2.2))
    b.append(text(P.X(0.1), P.Y(126), "pulsátil", 2.2, C["red"], 800))
    b.append(text(P.X(5.2), P.Y(24), "média", 2.2, C["ink"], 800))
    # área e velocidade
    Q = Plot(22, 66, 150, 12, (0, n), (0, 1))
    area = pchip([0, 1, 2, 3, 4, 5, 6, 7, 8], [0.02, 0.05, 0.12, 0.35, 1.0, 0.6, 0.25, 0.08, 0.03], x)
    b.append(f'<path d="{path_from(Q.X(x), Q.Y(area))} L{Q.X(n):.2f},{Q.Y(0):.2f} L{Q.X(0):.2f},{Q.Y(0):.2f} Z" fill="{C["teal"]}" opacity="0.25"/>')
    vel = 0.05 / (area + 0.04)
    vel = vel / vel.max()
    b.append(Q.line(x, vel, C["blue"], 0.6))
    b.append(text(Q.X(4), Q.y - 1, "área de secção transversal total (máx. nos capilares)", 2.2, C["teal"], 800, "middle"))
    b.append(text(Q.X(0.1), Q.y + 3, "velocidade", 2.2, C["blue"], 800))
    b.append(text(Q.X(8), Q.y + Q.h + 3, "v = Q / A", 2.4, C["blue"], 800, "end", family=SERIF))
    return svg(W, H, "\n".join(b), title="Pressão ao longo da circulação")


# ------------------------------------------------------------------ ilustração do coração
def coracao_conducao(dark=False, labels=True):
    W, H = 280, 222
    ink = "#ffffff" if dark else C["ink"]
    b = ['''<defs>
<radialGradient id="mio" cx="45%" cy="40%" r="70%"><stop offset="0" stop-color="#f58c8c"/><stop offset=".65" stop-color="#d9414f"/><stop offset="1" stop-color="#a3243a"/></radialGradient>
<radialGradient id="cav" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#fff1ef"/><stop offset="1" stop-color="#f9c9c5"/></radialGradient>
<linearGradient id="vaso" x1="0" x2="1"><stop offset="0" stop-color="#b4344a"/><stop offset=".5" stop-color="#e46a72"/><stop offset="1" stop-color="#b4344a"/></linearGradient>
<linearGradient id="veia" x1="0" x2="1"><stop offset="0" stop-color="#4b4fb8"/><stop offset=".5" stop-color="#7f86e6"/><stop offset="1" stop-color="#4b4fb8"/></linearGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="sombra" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#14213d" flood-opacity=".25"/></filter>
</defs>''']
    # vasos (atrás)
    b.append('<path d="M92,92 C92,60 96,40 112,30 C128,20 152,22 160,36 C164,44 164,56 162,66 L150,66 C152,56 151,46 146,41 C138,34 122,36 114,44 C108,52 108,72 108,92 Z" fill="url(#vaso)"/>')
    b.append('<path d="M150,64 h12 v18 h-12z" fill="url(#vaso)"/>')  # aorta descendente
    b.append('<path d="M58,20 h20 v62 h-20z" fill="url(#veia)"/>')  # VCS
    b.append('<path d="M60,168 h18 v26 h-18z" fill="url(#veia)"/>')  # VCI
    b.append('<path d="M118,96 C122,74 130,62 146,56 L150,66 C138,72 132,82 130,98 Z" fill="#6f7be0"/>')  # tronco pulmonar
    b.append('<path d="M178,96 h16 v7 h-16z M178,110 h16 v7 h-16z" fill="url(#vaso)" opacity=".85"/>')  # veias pulmonares
    # miocárdio
    b.append('<path d="M60,80 C40,88 30,110 36,134 C44,166 96,200 148,214 C170,190 192,160 192,126 C192,104 184,88 170,82 C140,72 88,70 60,80 Z" fill="url(#mio)" filter="url(#sombra)"/>')
    # cavidades
    b.append('<path d="M60,90 C48,98 46,116 52,126 L98,128 C102,112 99,98 92,90 C82,85 68,86 60,90 Z" fill="url(#cav)"/>')  # AD
    b.append('<path d="M118,90 C113,100 113,116 117,127 L178,130 C182,114 179,100 170,92 C154,85 132,85 118,90 Z" fill="url(#cav)"/>')  # AE
    b.append('<path d="M50,138 L100,138 C102,158 108,178 120,194 C92,182 62,162 50,138 Z" fill="url(#cav)"/>')  # VD
    b.append('<path d="M124,140 L176,142 C174,166 162,188 146,200 C136,180 126,160 124,140 Z" fill="url(#cav)"/>')  # VE
    # valvas
    for (x1, x2, y) in [(56, 98, 132), (120, 178, 135)]:
        b.append(f'<path d="M{x1},{y} Q{(x1 + x2) / 2 - 8},{y + 7} {(x1 + x2) / 2 - 2},{y + 1} M{(x1 + x2) / 2 + 2},{y + 1} Q{(x1 + x2) / 2 + 8},{y + 7} {x2},{y}" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>')
    # rótulos de câmaras
    for (x, y, s) in [(74, 112, "AD"), (146, 113, "AE"), (82, 156, "VD"), (150, 165, "VE")]:
        b.append(text(x, y, s, 7, "#c23b4a", 800, "middle", family=SERIF, extra='opacity=".45"'))
    # sistema de condução
    Y = "#ffd166"; YS = "#b7791f"
    cond = []
    cond.append('<path d="M70,86 C76,98 92,104 104,124" />')  # internodal anterior
    cond.append('<path d="M68,88 C66,104 84,116 104,126" />')  # médio
    cond.append('<path d="M66,90 C56,112 82,126 103,127" />')  # posterior
    cond.append('<path d="M72,84 C96,76 128,78 158,90" />')  # Bachmann
    cond.append('<path d="M106,127 L112,140" />')  # His
    cond.append('<path d="M112,140 C106,154 104,170 112,186" />')  # ramo D
    cond.append('<path d="M112,140 C120,152 124,166 132,186 M118,150 C130,150 150,148 166,152" />')  # ramo E + fascículo
    pk = ['M112,186 C100,190 84,180 66,166', 'M112,186 C110,192 118,196 126,198', 'M132,186 C138,194 144,196 148,198',
          'M132,186 C150,186 164,176 172,160', 'M166,152 C172,148 176,140 178,132', 'M84,180 C78,170 74,160 72,148',
          'M150,186 C156,176 160,166 162,156', 'M98,184 C94,172 92,160 92,148']
    b.append(f'<g fill="none" stroke="{YS}" stroke-width="3.6" stroke-linecap="round" opacity=".55">{"".join(cond)}</g>')
    b.append(f'<g fill="none" stroke="{Y}" stroke-width="2.2" stroke-linecap="round" filter="url(#glow)">{"".join(cond)}</g>')
    b.append(f'<g fill="none" stroke="{Y}" stroke-width="0.9" stroke-linecap="round" opacity=".95">' + "".join(f'<path d="{p}"/>' for p in pk) + '</g>')
    b.append(f'<ellipse cx="69" cy="86" rx="5.5" ry="3.6" fill="{Y}" stroke="{YS}" stroke-width="0.8" filter="url(#glow)"/>')
    b.append(f'<ellipse cx="105" cy="126" rx="4.8" ry="3.2" fill="{Y}" stroke="{YS}" stroke-width="0.8" filter="url(#glow)"/>')
    if labels:
        def lab(px, py, lx, ly, s1, s2, anchor):
            b.append(f'<path d="M{px},{py} L{lx},{ly}" stroke="{ink}" stroke-width="0.4"/>')
            b.append(f'<circle cx="{px}" cy="{py}" r="0.9" fill="{ink}"/>')
            b.append(text(lx + (1.5 if anchor == "start" else -1.5), ly - 0.6, s1, 4.4, ink, 800, anchor))
            if s2:
                b.append(text(lx + (1.5 if anchor == "start" else -1.5), ly + 4.4, s2, 3.4, C["amber"] if not dark else "#ffd166", 700, anchor))
        lab(66, 84, 30, 64, "Nó sinoatrial", "0 ms · marcapasso", "end")
        lab(64, 106, 26, 108, "Vias internodais", "~30–50 ms", "end")
        lab(104, 128, 30, 142, "Nó AV", "atraso ~90 ms", "end")
        lab(110, 136, 30, 172, "Feixe de His", "~160 ms (fim do PR)", "end")
        lab(120, 80, 120, 10, "Feixe de Bachmann", "ativa o AE", "middle")
        lab(108, 170, 96, 214, "Ramo direito", "", "end")
        lab(128, 176, 186, 214, "Ramo esquerdo", "fascículos anterior/posterior", "start")
        lab(172, 158, 198, 146, "Purkinje", "~4 m/s", "end")
    if not labels:
        W = 200
        return svg(W, H, "\n".join(b), unit="mm", title="Coração")
    inner = "\n".join(b)
    return svg(W, H, f'<g transform="translate(40,0)">{inner}</g>', unit="mm", title="Sistema de condução cardíaco")


def generate(out):
    os.makedirs(out, exist_ok=True)
    figs = {
        "pa-ventricular.svg": pa_ventricular(), "pa-nodal.svg": pa_nodal(), "wiggers.svg": wiggers(),
        "alca-pv.svg": alca_pv(), "alca-pv-variacoes.svg": alca_variacoes(), "frank-starling.svg": frank_starling(),
        "guyton-curvas.svg": guyton(), "hexaxial.svg": hexaxial(), "precordiais.svg": precordiais(),
        "starling-capilar.svg": starling_capilar(), "pressoes-circulacao.svg": pressoes_circulacao(),
        "coracao-conducao.svg": coracao_conducao(), "coracao-capa.svg": coracao_conducao(dark=True, labels=False),
    }
    for k, v in figs.items():
        open(os.path.join(out, k), "w").write(v)


if __name__ == "__main__":
    import sys
    generate(sys.argv[1])

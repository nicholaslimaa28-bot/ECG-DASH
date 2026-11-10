"""
Modelo vetorial (dipolo cardíaco) para gerar ECGs sintéticos e coerentes nas 12 derivações.

O vetor cardiaco instantâneo é a soma de componentes gaussianas no tempo, cada uma com
direção 3D fixa (x = esquerda do paciente, y = inferior, z = anterior). Cada derivação é a
projeção desse vetor sobre o seu eixo — exatamente a lógica ensinada nos resumos.
Todos os traçados produzidos são originais (sem uso de imagens de terceiros).
"""
from __future__ import annotations
import math
import numpy as np

FS = 500  # Hz

# ---------------------------------------------------------------- derivações
def _u(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)

def _hp(deg, inf=0.0):
    a = math.radians(deg)
    return _u([math.cos(a), inf, math.sin(a)])

LEAD_I = np.array([1.0, 0, 0])
LEAD_II = np.array([0.5, math.sqrt(3) / 2, 0])
PRECORD = {  # (vetor, ganho por proximidade do coração)
    "V1": (_hp(118), 1.25),
    "V2": (_hp(96), 1.55),
    "V3": (_hp(76, 0.05), 1.55),
    "V4": (_hp(58, 0.12), 1.45),
    "V5": (_hp(34, 0.10), 1.2),
    "V6": (_hp(10, 0.08), 1.0),
}
LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]


def project(vec_t: np.ndarray) -> dict[str, np.ndarray]:
    """vec_t: (N,3) -> sinais (mV) das 12 derivações (Einthoven/Goldberger coerentes)."""
    I = vec_t @ LEAD_I
    II = vec_t @ LEAD_II
    out = {
        "I": I, "II": II, "III": II - I,
        "aVR": -(I + II) / 2, "aVL": I - II / 2, "aVF": II - I / 2,
    }
    for k, (v, g) in PRECORD.items():
        out[k] = g * (vec_t @ v)
    return out

# ---------------------------------------------------------------- componentes
def comp(t0, w, amp, d, wr=None):
    """Componente gaussiana (assimétrica se wr) com direção d."""
    return (t0, w, wr if wr else w, amp, _u(d))


def morph_normal(scale=1.0):
    return {
        "P": [comp(-0.135, 0.017, 0.14, [0.25, 0.75, 0.45]),
              comp(-0.100, 0.019, 0.13, [0.6, 0.45, -0.45])],
        "QRS": [comp(0.012, 0.0065, 0.34 * scale, [-0.35, 0.3, 0.88]),
                comp(0.040, 0.0105, 1.55 * scale, [0.72, 0.66, -0.2]),
                comp(0.054, 0.0095, 0.55 * scale, [0.75, 0.0, -0.66]),
                comp(0.074, 0.0075, 0.30 * scale, [-0.25, -0.55, -0.75])],
        "ST": [],
        "T": [comp(0.300, 0.055, 0.42, [0.7, 0.62, 0.3], wr=0.034)],
        "U": [],
        "qrs_end": 0.088,
    }


def morph(kind: str) -> dict:
    m = morph_normal()
    if kind == "normal":
        return m
    if kind == "bradi_vagal":
        m["U"] = [comp(0.47, 0.03, 0.04, [0.7, 0.6, 0.3])]
        return m
    if kind == "brd":  # bloqueio de ramo direito
        m["QRS"] = m["QRS"][:3] + [comp(0.105, 0.021, 0.62, [-0.7, 0.05, 0.72])]
        m["T"] = [comp(0.33, 0.055, 0.24, [0.75, 0.55, -0.45], wr=0.035)]
        m["qrs_end"] = 0.135
        return m
    if kind == "bre":  # bloqueio de ramo esquerdo
        m["QRS"] = [comp(0.030, 0.016, 0.85, [0.62, 0.25, -0.75]),
                    comp(0.070, 0.016, 0.75, [0.8, 0.35, -0.5]),
                    comp(0.110, 0.017, 1.05, [0.85, 0.15, -0.5])]
        m["ST"] = [comp(0.21, 0.07, 0.10, [-0.65, -0.25, 0.7])]
        m["T"] = [comp(0.34, 0.06, 0.42, [-0.65, -0.25, 0.7], wr=0.04)]
        m["qrs_end"] = 0.150
        return m
    if kind == "sve":  # sobrecarga VE com strain
        m["QRS"] = [comp(0.012, 0.0065, 0.36, [-0.35, 0.3, 0.88]),
                    comp(0.042, 0.0115, 2.05, [0.75, 0.48, -0.45]),
                    comp(0.058, 0.0100, 0.65, [0.75, -0.05, -0.6]),
                    comp(0.078, 0.0075, 0.28, [-0.25, -0.55, -0.75])]
        m["ST"] = [comp(0.19, 0.06, 0.09, [-0.7, -0.35, 0.6])]
        m["T"] = [comp(0.30, 0.05, 0.34, [-0.7, -0.35, 0.62], wr=0.03)]
        m["P"].append(comp(-0.075, 0.02, 0.07, [0.4, 0.2, -0.9]))
        m["qrs_end"] = 0.098
        return m
    if kind == "bdas":
        m["QRS"] = [comp(0.012, 0.0075, 0.32, [0.0, 0.75, 0.6]),
                    comp(0.045, 0.012, 1.45, [0.6, -0.72, -0.15]),
                    comp(0.066, 0.009, 0.5, [0.4, -0.7, -0.5])]
        m["qrs_end"] = 0.096
        return m
    if kind == "iam_inferior":
        m["QRS"] = [comp(0.016, 0.009, 0.42, [0.15, -0.95, 0.25])] + m["QRS"][1:]
        m["ST"] = [comp(0.17, 0.075, 0.34, [-0.2, 0.95, -0.15])]
        m["T"] = [comp(0.29, 0.055, 0.52, [-0.15, 0.95, 0.0], wr=0.04)]
        return m
    if kind == "iam_anterior":
        m["QRS"] = [comp(0.040, 0.0105, 1.05, [0.75, 0.6, -0.35]),
                    comp(0.056, 0.0095, 0.55, [0.75, 0.0, -0.66]),
                    comp(0.020, 0.009, 0.32, [0.0, 0.0, -1.0])]
        m["ST"] = [comp(0.17, 0.08, 0.30, [0.25, 0.05, 0.95])]
        m["T"] = [comp(0.29, 0.06, 0.50, [0.25, 0.1, 0.95], wr=0.045)]
        return m
    if kind == "hiperK":
        m["P"] = [comp(-0.12, 0.02, 0.04, [0.4, 0.7, 0.1])]
        m["QRS"] = [comp(c[0] * 1.25, c[1] * 1.3, c[3] * 0.85, c[4]) for c in m["QRS"]]
        m["T"] = [comp(0.25, 0.026, 0.95, [0.55, 0.5, 0.65])]
        m["qrs_end"] = 0.11
        return m
    if kind == "hipoK":
        m["ST"] = [comp(0.2, 0.06, 0.05, [-0.7, -0.6, -0.3])]
        m["T"] = [comp(0.30, 0.05, 0.07, [0.7, 0.62, 0.3])]
        m["U"] = [comp(0.46, 0.042, 0.26, [0.6, 0.55, 0.55])]
        return m
    if kind == "ev":  # extrassístole ventricular (VE, eixo inferior)
        m["P"] = []
        m["QRS"] = [comp(0.040, 0.022, 1.4, [0.25, 0.85, -0.45]),
                    comp(0.095, 0.022, 0.7, [0.6, 0.7, -0.4])]
        m["T"] = [comp(0.33, 0.06, 0.55, [-0.4, -0.8, 0.45], wr=0.04)]
        m["qrs_end"] = 0.15
        return m
    if kind == "tv":
        m["P"] = []
        m["QRS"] = [comp(0.045, 0.024, 2.3, [0.5, -0.75, -0.4]),
                    comp(0.10, 0.022, 0.8, [0.6, -0.5, -0.5])]
        m["T"] = [comp(0.24, 0.04, 0.7, [-0.45, 0.7, 0.5])]
        m["qrs_end"] = 0.16
        return m
    if kind == "escape_largo":
        m["P"] = []
        m["QRS"] = [comp(0.045, 0.022, 1.2, [0.7, 0.3, -0.6]),
                    comp(0.10, 0.02, 0.6, [0.8, 0.1, -0.5])]
        m["T"] = [comp(0.36, 0.06, 0.4, [-0.6, -0.3, 0.6], wr=0.04)]
        m["qrs_end"] = 0.15
        return m
    raise ValueError(kind)


def _gauss(t, t0, wl, wr):
    w = np.where(t < t0, wl, wr)
    return np.exp(-0.5 * ((t - t0) / w) ** 2)


def beat_vector(t: np.ndarray, m: dict, qrs_t: float, pr: float | None = 0.16,
                qt_scale: float = 1.0, p_t: float | None = None) -> np.ndarray:
    """Soma o vetor de um batimento cujo QRS começa em qrs_t."""
    v = np.zeros((t.size, 3))
    if m["P"] and (p_t is not None or pr is not None):
        p_on = p_t if p_t is not None else qrs_t - pr
        # P definida relativa a QRS=0 com PR padrão 0.16 -> desloca
        for (t0, wl, wr, a, d) in m["P"]:
            v += np.outer(a * _gauss(t, p_on + 0.16 + t0, wl, wr), d)
    for key in ("QRS",):
        for (t0, wl, wr, a, d) in m[key]:
            v += np.outer(a * _gauss(t, qrs_t + t0, wl, wr), d)
    for key in ("ST", "T", "U"):
        for (t0, wl, wr, a, d) in m[key]:
            tt = qrs_t + m["qrs_end"] + (t0 - m["qrs_end"]) * qt_scale
            v += np.outer(a * _gauss(t, tt, wl * qt_scale, wr * qt_scale), d)
    return v


def p_only(t, p_t, m=None):
    m = m or morph_normal()
    v = np.zeros((t.size, 3))
    for (t0, wl, wr, a, d) in m["P"]:
        v += np.outer(a * _gauss(t, p_t + 0.16 + t0, wl, wr), d)
    return v


def qt_factor(rr):
    """Encurta a repolarização com a FC (aprox. Bazett invertido)."""
    return float(np.clip(math.sqrt(rr / 0.833), 0.72, 1.2))


def noise(t, seed=1, amp=0.008, wander=0.03):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amp, t.size)
    k = np.ones(5) / 5
    n = np.convolve(n, k, mode="same")
    phase = rng.uniform(0, 6.28)
    return n + wander * np.sin(2 * math.pi * 0.23 * t + phase)


# ---------------------------------------------------------------- ritmos
def rhythm(kind: str, dur=10.0, seed=3, morph_kind="normal"):
    """Retorna (t, dict de derivações) para um ritmo de 'dur' segundos."""
    rng = np.random.default_rng(seed)
    t = np.arange(0, dur, 1 / FS)
    v = np.zeros((t.size, 3))
    m = morph(morph_kind)
    extra = np.zeros(t.size)  # atividade atrial escalar (FA/flutter) somada em II-like

    def add(qrs_t, mm=m, pr=0.16, rr=0.833):
        nonlocal v
        v += beat_vector(t, mm, qrs_t, pr=pr, qt_scale=qt_factor(rr))

    if kind in ("sinusal", "bradi", "taqui", "bav1"):
        hr = {"sinusal": 72, "bradi": 44, "taqui": 125, "bav1": 68}[kind]
        rr = 60 / hr
        pr = 0.30 if kind == "bav1" else (0.13 if kind == "taqui" else 0.16)
        q = 0.35
        while q < dur + 0.3:
            add(q, pr=pr, rr=rr)
            q += rr * (1 + rng.normal(0, 0.012))
    elif kind == "arritmia_sinusal":
        q = 0.4
        i = 0
        while q < dur + 0.3:
            rr = 0.9 + 0.22 * math.sin(i * 0.9)
            add(q, rr=rr)
            q += rr
            i += 1
    elif kind == "mobitz1":
        pp = 0.78
        prs = [0.18, 0.27, 0.32, 0.345, None]
        p = 0.1
        i = 0
        while p < dur:
            pr = prs[i % 5]
            if pr is None:
                v += p_only(t, p)
            else:
                add(p + pr, pr=pr, rr=0.8)
            p += pp
            i += 1
    elif kind == "mobitz2":
        pp = 0.78
        p = 0.1
        i = 0
        while p < dur:
            if i % 4 == 3:
                v += p_only(t, p)
            else:
                add(p + 0.18, pr=0.18, rr=0.8)
            p += pp
            i += 1
    elif kind == "bav2_1":
        pp = 0.72
        p = 0.1
        i = 0
        while p < dur:
            if i % 2:
                v += p_only(t, p)
            else:
                add(p + 0.17, pr=0.17, rr=1.44)
            p += pp
            i += 1
    elif kind == "bavt":
        p = 0.05
        while p < dur:
            v += p_only(t, p)
            p += 0.75
        q = 0.6
        me = morph("escape_largo")
        while q < dur + 0.3:
            v += beat_vector(t, me, q, pr=None, qt_scale=1.15)
            q += 1.6
    elif kind == "fa":
        q = 0.3
        while q < dur + 0.3:
            mm = dict(m)
            mm["P"] = []
            v += beat_vector(t, mm, q, pr=None, qt_scale=0.95)
            q += rng.uniform(0.42, 1.05)
        f = np.zeros(t.size)
        for fr in (6.3, 7.4, 8.9, 5.7, 9.6):
            f += rng.uniform(0.008, 0.017) * np.sin(2 * math.pi * fr * t + rng.uniform(0, 6.28))
        extra = f
    elif kind == "flutter":
        q = 0.3
        mm = dict(m)
        mm["P"] = []
        while q < dur + 0.3:
            v += beat_vector(t, mm, q, pr=None, qt_scale=0.9)
            q += 0.8
        ph = (t * 5.0) % 1.0  # 300/min
        saw = np.where(ph < 0.75, -0.18 * ph / 0.75 + 0.06, -0.12 + 0.18 * (ph - 0.75) / 0.25)
        extra = saw - saw.mean()
    elif kind == "bigeminismo":
        q = 0.35
        i = 0
        mev = morph("ev")
        while q < dur + 0.3:
            if i % 2 == 0:
                add(q, rr=0.85)
                q += 0.52
            else:
                v += beat_vector(t, mev, q, pr=None)
                q += 1.18
            i += 1
    elif kind == "tv":
        q = 0.2
        mt = morph("tv")
        while q < dur + 0.3:
            v += beat_vector(t, mt, q, pr=None, qt_scale=0.8)
            q += 0.35
    elif kind == "fv":
        sig = np.zeros(t.size)
        for k in range(7):
            fr = rng.uniform(3.5, 7.0)
            sig += rng.uniform(0.15, 0.32) * np.sin(2 * math.pi * fr * t + rng.uniform(0, 6.28))
        env = 0.65 + 0.35 * np.sin(2 * math.pi * 0.35 * t)
        sig *= env
        return t, {k: sig + noise(t, seed, 0.01, 0.0) for k in LEADS}
    elif kind == "torsades":
        sig = np.zeros(t.size)
        env = 0.18 + 0.72 * np.abs(np.sin(2 * math.pi * 0.27 * t))
        fase = 2 * math.pi * (4.2 * t + 0.25 * np.sin(2 * math.pi * 0.6 * t))
        sig = env * (np.sin(fase) + 0.25 * np.sin(2 * fase + 1.0))
        return t, {k: sig + noise(t, seed, 0.01, 0.0) for k in LEADS}
    else:
        raise ValueError(kind)

    leads = project(v)
    nz = noise(t, seed)
    for k in leads:
        a = extra * (1.0 if k in ("II", "III", "aVF", "V1") else 0.45)
        leads[k] = leads[k] + nz + a
    return t, leads

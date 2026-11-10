"""Ilustrações originais de anatomia cardiovascular (SVG desenhado à mão, em mm)."""
from __future__ import annotations
import math, os
from svgkit import C, text, svg, arrow_defs

SERIF = "Fraunces, Georgia, serif"

DEFS = '''<defs>
<radialGradient id="mioA" cx="42%" cy="38%" r="75%"><stop offset="0" stop-color="#f39a8f"/><stop offset=".55" stop-color="#d9545a"/><stop offset="1" stop-color="#9e2b3f"/></radialGradient>
<radialGradient id="mioB" cx="40%" cy="35%" r="80%"><stop offset="0" stop-color="#eb8579"/><stop offset=".6" stop-color="#c8434f"/><stop offset="1" stop-color="#8d2236"/></radialGradient>
<radialGradient id="atrio" cx="40%" cy="35%" r="80%"><stop offset="0" stop-color="#f0a08f"/><stop offset="1" stop-color="#b9475a"/></radialGradient>
<linearGradient id="aorta" x1="0" x2="1"><stop offset="0" stop-color="#b5293f"/><stop offset=".45" stop-color="#ef6b6f"/><stop offset="1" stop-color="#a1233a"/></linearGradient>
<linearGradient id="aortaV" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ef6b6f"/><stop offset="1" stop-color="#b5293f"/></linearGradient>
<linearGradient id="pulm" x1="0" x2="1"><stop offset="0" stop-color="#4b4fb8"/><stop offset=".5" stop-color="#8a8ff0"/><stop offset="1" stop-color="#3e42a3"/></linearGradient>
<linearGradient id="veia" x1="0" x2="1"><stop offset="0" stop-color="#3a4fae"/><stop offset=".5" stop-color="#7c8ff0"/><stop offset="1" stop-color="#34479f"/></linearGradient>
<radialGradient id="cavA" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#fff3f0"/><stop offset="1" stop-color="#f6c4bf"/></radialGradient>
<linearGradient id="gord" x1="0" x2="1"><stop offset="0" stop-color="#ffe7a8"/><stop offset="1" stop-color="#f6cf6b"/></linearGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="2.5" stdDeviation="3" flood-color="#14213d" flood-opacity=".28"/></filter>
<filter id="soft" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation=".35"/></filter>
</defs>'''

ART = "#ff4d2e"     # artérias coronárias
ARTD = "#9b1c12"
VEN = "#3b5bdb"     # veias cardíacas
VEND = "#1f2f7a"


def vessel(d, col, dark, w):
    """Vaso tubular: contorno escuro + preenchimento + brilho."""
    return (f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="{w + 1.0}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w * 0.28}" stroke-linecap="round" opacity=".45" transform="translate(-0.3,-0.3)"/>')


def leader(b, px, py, lx, ly, s1, s2="", anchor="end", col=None, sub=None):
    col = col or C["ink"]
    b.append(f'<path d="M{px},{py} L{lx},{ly}" stroke="{col}" stroke-width="0.35"/>')
    b.append(f'<circle cx="{px}" cy="{py}" r="0.9" fill="{col}"/>')
    dx = -1.6 if anchor == "end" else (1.6 if anchor == "start" else 0)
    b.append(text(lx + dx, ly + 1.4, s1, 4.3, col, 800, anchor))
    if s2:
        b.append(text(lx + dx, ly + 5.9, s2, 3.4, sub or C["muted"], 600, anchor))


# ====================================================================== vista anterior
def coracao_anterior(labels=True):
    b = [DEFS]
    # --- grandes vasos (atrás)
    b.append('<path d="M100,104 C98,70 100,46 112,34 C126,20 152,18 166,30 C174,38 176,50 174,62 L162,62 C163,52 161,44 155,39 C145,31 129,33 121,42 C114,52 114,76 116,104 Z" fill="url(#aorta)" filter="url(#sh)"/>')
    b.append('<path d="M162,58 h12 v26 h-12z" fill="url(#aortaV)" opacity=".9"/>')
    for d in ["M116,36 C112,26 106,16 100,6", "M134,28 C134,18 134,10 134,2", "M151,30 C156,20 162,12 168,5"]:
        b.append(f'<path d="{d}" fill="none" stroke="#9e2236" stroke-width="7.8" stroke-linecap="round"/>')
        b.append(f'<path d="{d}" fill="none" stroke="url(#aortaV)" stroke-width="6.6" stroke-linecap="round"/>')
    b.append('<path d="M56,6 h19 v94 h-19z" fill="url(#veia)"/>')  # VCS
    b.append('<path d="M75,26 C88,22 98,20 112,18" fill="none" stroke="#34479f" stroke-width="9"/><path d="M75,26 C88,22 98,20 112,18" fill="none" stroke="url(#veia)" stroke-width="7.6"/>')  # v. braquiocefálica E
    # tronco pulmonar
    b.append('<path d="M124,112 C122,92 126,74 136,62 C144,54 158,50 172,50 L178,50 L178,62 L172,62 C160,62 152,66 148,72 C142,82 142,96 146,112 Z" fill="url(#pulm)" filter="url(#sh)"/>')
    b.append('<path d="M136,62 C130,56 124,54 116,54" fill="none" stroke="#3e42a3" stroke-width="10" stroke-linecap="round" opacity=".7"/>')
    # ligamento arterioso
    b.append('<path d="M150,58 L156,42" stroke="#c9a27a" stroke-width="2.4" stroke-linecap="round"/>')
    # --- átrio direito e aurícula
    b.append('<path d="M54,96 C38,108 32,140 44,168 C50,182 60,192 70,194 C76,170 82,136 92,104 C84,94 68,90 54,96 Z" fill="url(#atrio)" filter="url(#sh)"/>')
    b.append('<path d="M70,92 C80,84 96,84 108,92 C112,96 110,102 104,104 C100,100 96,104 92,102 C88,106 84,102 80,106 C76,102 72,100 70,92 Z" fill="#c8505d" stroke="#8d2236" stroke-width="0.5"/>')
    # --- ventrículos
    b.append('<path d="M92,104 C104,100 126,98 150,100 C170,100 190,108 198,128 C204,150 194,186 168,226 C164,232 158,234 154,230 C126,214 90,204 70,194 C76,170 82,136 92,104 Z" fill="url(#mioA)" filter="url(#sh)"/>')
    # VE (faixa à esquerda do sulco interventricular anterior)
    b.append('<path d="M150,100 C170,100 190,108 198,128 C204,150 194,186 168,226 C164,232 158,234 154,230 C160,200 160,150 150,100 Z" fill="url(#mioB)" opacity=".95"/>')
    # aurícula esquerda
    b.append('<path d="M168,96 C176,86 190,86 196,94 C198,100 194,104 190,104 C188,100 184,104 180,102 C176,106 172,102 168,96 Z" fill="#b8404e" stroke="#7d1d2f" stroke-width="0.5"/>')
    # gordura nos sulcos
    b.append('<path d="M92,104 C84,136 78,168 70,194" fill="none" stroke="url(#gord)" stroke-width="6" stroke-linecap="round" opacity=".85"/>')
    b.append('<path d="M150,102 C158,148 160,196 156,228" fill="none" stroke="url(#gord)" stroke-width="5.5" stroke-linecap="round" opacity=".85"/>')
    b.append('<path d="M152,104 C164,98 180,100 194,112" fill="none" stroke="url(#gord)" stroke-width="4.5" stroke-linecap="round" opacity=".8"/>')
    # --- veias cardíacas
    b.append(vessel("M156,226 C162,196 162,150 154,108 C162,100 178,100 196,114", VEN, VEND, 1.5))
    b.append(vessel("M110,140 C100,136 90,134 82,136", VEN, VEND, 1.1))
    b.append(vessel("M104,170 C96,166 86,164 78,164", VEN, VEND, 1.0))
    # --- artérias coronárias
    b.append(vessel("M100,106 C92,124 84,150 78,176 C76,184 72,192 68,198", ART, ARTD, 2.2))  # CD
    b.append(vessel("M98,110 C106,112 116,110 124,108", ART, ARTD, 1.0))  # ramo do cone
    b.append(vessel("M92,108 C86,100 80,96 72,94", ART, ARTD, 1.0))  # ramo do nó SA
    b.append(vessel("M74,188 C92,200 118,212 146,222", ART, ARTD, 1.4))  # marginal aguda
    b.append(vessel("M86,140 C96,146 106,150 114,150", ART, ARTD, 0.9))  # ramo VD
    b.append(vessel("M140,104 C145,104 149,104 151,104", ART, ARTD, 2.4))  # tronco CE (emergindo)
    b.append(vessel("M151,104 C156,140 160,188 158,226 C157,232 160,236 165,234", ART, ARTD, 2.0))  # DA
    b.append(vessel("M154,128 C166,134 178,140 190,148", ART, ARTD, 1.2))  # diagonal 1
    b.append(vessel("M157,160 C168,168 178,176 188,184", ART, ARTD, 1.0))  # diagonal 2
    b.append(vessel("M151,104 C162,98 178,100 196,112 C198,114 200,118 200,122", ART, ARTD, 1.8))  # Cx
    b.append(vessel("M195,112 C200,128 200,146 196,164", ART, ARTD, 1.2))  # marginal obtusa
    if not labels:
        return b
    L = []
    leader(L, 64, 30, 40, 22, "Veia cava superior", "", "end")
    leader(L, 94, 90, 40, 52, "Aurícula direita", "", "end")
    leader(L, 76, 94, 40, 70, "Ramo do nó sinoatrial", "~2/3 dos casos (CD)", "end", ART, ARTD)
    leader(L, 116, 110, 40, 90, "Ramo do cone arterial", "", "end", ART, ARTD)
    leader(L, 84, 140, 40, 112, "A. coronária direita", "no sulco coronário", "end", ART, ARTD)
    leader(L, 52, 150, 40, 140, "Átrio direito", "margem direita", "end")
    leader(L, 112, 172, 40, 168, "Ventrículo direito", "face esternocostal", "end")
    leader(L, 104, 205, 40, 198, "Ramo marginal agudo", "margem inferior (VD)", "end", ART, ARTD)
    leader(L, 108, 18, 76, 6, "Tronco braquiocefálico", "", "end")
    leader(L, 134, 8, 150, 2, "A. carótida comum E", "", "start")
    leader(L, 165, 10, 190, 12, "A. subclávia E", "", "start")
    leader(L, 170, 40, 212, 34, "Arco da aorta", "", "start")
    leader(L, 154, 48, 212, 46, "Lig. arterioso", "resquício do ducto", "start")
    leader(L, 176, 56, 212, 60, "A. pulmonar E", "", "start")
    leader(L, 140, 84, 212, 76, "Tronco pulmonar", "", "start")
    leader(L, 186, 94, 212, 92, "Aurícula esquerda", "", "start")
    leader(L, 147, 104, 212, 106, "Tronco da coronária E", "", "start", ART, ARTD)
    leader(L, 199, 120, 212, 122, "Circunflexa", "sulco coronário E", "start", ART, ARTD)
    leader(L, 184, 145, 212, 140, "Diagonal", "", "start", ART, ARTD)
    leader(L, 198, 156, 212, 156, "Marginal obtusa", "", "start", ART, ARTD)
    leader(L, 159, 176, 212, 174, "Descendente anterior", "sulco interventricular anterior", "start", ART, ARTD)
    leader(L, 161, 194, 212, 192, "V. cardíaca magna", "acompanha a DA", "start", VEN, VEND)
    leader(L, 182, 200, 212, 210, "Ventrículo esquerdo", "margem esquerda", "start")
    leader(L, 164, 232, 212, 228, "Ápice", "5º EIC, linha hemiclavicular E", "start")
    return b + L


def fig_coracao_anterior():
    b = coracao_anterior()
    inner = "\n".join(b)
    return svg(318, 244, f'<g transform="translate(46,4)">{inner}</g>', title="Coração — vista anterior")


def fig_capa():
    inner = "\n".join(coracao_anterior(labels=False))
    return svg(210, 240, f'<g transform="translate(0,2)">{inner}</g>', title="Coração")


# ====================================================================== vista posterior/inferior
def fig_coracao_posterior():
    b = [DEFS]
    # átrio esquerdo e veias pulmonares
    b.append('<path d="M70,60 C76,44 140,40 150,58 C156,72 150,88 140,96 L80,98 C70,88 64,74 70,60 Z" fill="url(#atrio)" filter="url(#sh)"/>')
    for (x, y, dx) in [(72, 56, -18), (70, 78, -20), (148, 54, 18), (150, 76, 20)]:
        d = f"M{x},{y} L{x + dx},{y - 4}"
        b.append(f'<path d="{d}" stroke="#9e2236" stroke-width="9.2" stroke-linecap="round"/><path d="{d}" stroke="url(#aortaV)" stroke-width="8" stroke-linecap="round"/>')
    # VCS e VCI (lado direito do observador)
    b.append('<path d="M176,8 h17 v86 h-17z" fill="url(#veia)"/>')
    b.append('<path d="M146,86 C168,80 192,86 200,104 C204,116 200,128 192,134 L170,128 C164,112 156,100 146,96 Z" fill="url(#atrio)" filter="url(#sh)"/>')
    # ventrículos (face diafragmática)
    b.append('<path d="M60,102 C40,118 36,150 52,180 C66,204 92,218 112,224 C134,214 166,194 182,168 C190,152 186,132 178,118 C160,104 100,98 60,102 Z" fill="url(#mioA)" filter="url(#sh)"/>')
    b.append('<path d="M60,102 C40,118 36,150 52,180 C66,204 92,218 112,224 C116,190 118,140 114,100 C96,99 76,100 60,102 Z" fill="url(#mioB)" opacity=".96"/>')
    b.append('<path d="M184,124 h17 v30 h-17z" fill="url(#veia)"/>')
    # gordura sulcos
    b.append('<path d="M56,102 C90,96 140,96 180,110" fill="none" stroke="url(#gord)" stroke-width="6" stroke-linecap="round" opacity=".85"/>')
    b.append('<path d="M114,102 C118,140 116,190 112,222" fill="none" stroke="url(#gord)" stroke-width="5.5" stroke-linecap="round" opacity=".85"/>')
    # seio coronário e tributárias
    b.append(vessel("M48,112 C70,100 110,98 150,104 C158,106 164,110 168,114", VEN, VEND, 4.2))
    b.append(vessel("M110,220 C114,180 116,140 116,106", VEN, VEND, 1.5))  # v. cardíaca média
    b.append(vessel("M178,150 C172,128 168,120 166,114", VEN, VEND, 1.0))  # v. parva
    b.append(vessel("M78,96 C76,84 76,72 78,62", VEN, VEND, 0.8))  # v. oblíqua do AE (Marshall)
    b.append(vessel("M70,170 C76,140 80,120 80,104", VEN, VEND, 1.0))  # v. posterior do VE
    # artérias
    b.append(vessel("M186,104 C178,116 170,110 150,108 C140,106 128,104 118,104", ART, ARTD, 2.2))  # CD distal até a cruz
    b.append(vessel("M118,104 C120,140 118,186 114,218", ART, ARTD, 1.8))  # DP
    b.append(vessel("M118,104 C106,106 96,110 90,118 C86,126 82,134 78,142", ART, ARTD, 1.3))  # ventricular posterior E (CD)
    b.append(vessel("M120,104 C122,98 124,94 126,90", ART, ARTD, 0.9))  # ramo do nó AV
    b.append(vessel("M46,108 C54,104 62,102 70,102", ART, ARTD, 1.6))  # Cx terminal
    b.append(vessel("M60,104 C54,120 52,138 54,156", ART, ARTD, 1.1))  # ramo posterolateral Cx
    L = []
    leader(L, 46, 66, 22, 50, "Veias pulmonares E", "", "end")
    leader(L, 96, 62, 22, 66, "Átrio esquerdo", "base do coração", "end")
    leader(L, 78, 80, 22, 82, "V. oblíqua do AE", "(Marshall)", "end", VEN, VEND)
    leader(L, 56, 108, 22, 100, "Circunflexa (final)", "", "end", ART, ARTD)
    leader(L, 66, 114, 22, 116, "Seio coronário", "sulco coronário posterior", "end", VEN, VEND)
    leader(L, 54, 146, 22, 134, "Ramo posterolateral", "", "end", ART, ARTD)
    leader(L, 72, 160, 22, 152, "V. posterior do VE", "", "end", VEN, VEND)
    leader(L, 86, 190, 22, 172, "Ventrículo esquerdo", "face diafragmática", "end")
    leader(L, 184, 20, 212, 14, "Veia cava superior", "", "start")
    leader(L, 166, 50, 212, 40, "Veias pulmonares D", "", "start")
    leader(L, 194, 104, 212, 66, "Átrio direito", "", "start")
    leader(L, 125, 92, 212, 84, "Ramo do nó AV", "~80–90% da CD", "start", ART, ARTD)
    leader(L, 160, 108, 212, 102, "A. coronária direita", "", "start", ART, ARTD)
    leader(L, 118, 104, 212, 120, "Cruz do coração", "", "start")
    leader(L, 196, 146, 212, 138, "Veia cava inferior", "", "start")
    leader(L, 176, 146, 212, 156, "V. cardíaca parva", "", "start", VEN, VEND)
    leader(L, 117, 170, 212, 174, "Descendente posterior", "define a dominância", "start", ART, ARTD)
    leader(L, 112, 204, 212, 192, "V. cardíaca média", "acompanha a DP", "start", VEN, VEND)
    leader(L, 150, 196, 212, 212, "Ventrículo direito", "face diafragmática", "start")
    inner = "\n".join(b + L)
    return svg(326, 232, f'<g transform="translate(46,2)">{inner}</g>', title="Coração — vista posteroinferior")


# ====================================================================== projeção no tórax e focos
def fig_torax():
    b = [DEFS, arrow_defs()]
    ox = 10
    # contorno do tórax
    b.append(f'<path d="M{ox + 20},18 C{ox + 40},8 {ox + 64},8 {ox + 76},6 L{ox + 104},6 C{ox + 116},8 {ox + 140},8 {ox + 160},18 C{ox + 176},48 {ox + 180},110 {ox + 172},176 L{ox + 8},176 C{ox},110 {ox + 4},48 {ox + 20},18 Z" fill="#fff6f1" stroke="{C["ink2"]}" stroke-width="0.6"/>')
    # clavículas
    b.append(f'<path d="M{ox + 84},20 C{ox + 66},14 {ox + 46},16 {ox + 24},22" fill="none" stroke="#d9c3b5" stroke-width="3.4" stroke-linecap="round"/>')
    b.append(f'<path d="M{ox + 96},20 C{ox + 114},14 {ox + 134},16 {ox + 156},22" fill="none" stroke="#d9c3b5" stroke-width="3.4" stroke-linecap="round"/>')
    # costelas
    for i in range(7):
        y = 30 + i * 15
        b.append(f'<path d="M{ox + 84},{y} C{ox + 60},{y + 2} {ox + 34},{y + 10} {ox + 14},{y + 24}" fill="none" stroke="#ead8cc" stroke-width="3.2" stroke-linecap="round"/>')
        b.append(f'<path d="M{ox + 96},{y} C{ox + 120},{y + 2} {ox + 146},{y + 10} {ox + 166},{y + 24}" fill="none" stroke="#ead8cc" stroke-width="3.2" stroke-linecap="round"/>')
        b.append(text(ox + 176 - 2, y + 25, f"{i + 1}ª", 3.24, C["muted"], 700, "start"))
    # esterno
    b.append(f'<path d="M{ox + 82},18 h16 v12 l-2,4 v86 l-6,10 l-6,-10 v-86 l-2,-4 z" fill="#efe1d6" stroke="#c8b2a3" stroke-width="0.5"/>')
    b.append(text(ox + 90, 62, "esterno", 2.4, "#9a8475", 700, "middle", extra=f'transform="rotate(-90 {ox + 90} 62)"'))
    # silhueta cardíaca
    heart = f"M{ox + 78},52 C{ox + 70},56 {ox + 66},70 {ox + 66},86 C{ox + 66},102 {ox + 70},112 {ox + 78},118 L{ox + 132},128 C{ox + 140},118 {ox + 144},100 {ox + 138},82 C{ox + 132},68 {ox + 120},58 {ox + 104},54 Z"
    b.append(f'<path d="{heart}" fill="{C["red"]}" fill-opacity=".28" stroke="{C["red"]}" stroke-width="0.8"/>')
    b.append(f'<path d="M{ox + 80},52 C{ox + 80},40 {ox + 82},30 {ox + 86},24 M{ox + 104},54 C{ox + 104},44 {ox + 102},34 {ox + 98},26" stroke="{C["red"]}" stroke-width="0.6" fill="none" stroke-dasharray="1.4 1"/>')
    # margens
    b.append(text(ox + 60, 86, "margem D (AD)", 3.51, C["red"], 800, "end"))
    b.append(text(ox + 104, 136, "margem inferior (VD)", 3.51, C["red"], 800, "middle"))
    b.append(text(ox + 146, 92, "margem E", 3.51, C["red"], 800, "start"))
    b.append(text(ox + 146, 95.6, "(VE + aurícula E)", 3.10, C["red"], 600, "start"))
    b.append(f'<circle cx="{ox + 132}" cy="{128}" r="1.6" fill="{C["red"]}"/>')
    b.append(text(ox + 136, 134, "ápice · 5º EIC LHC", 3.38, C["red"], 800, "start"))
    # focos de ausculta
    focos = [("A", ox + 78, 39, C["blue"]), ("P", ox + 102, 39, C["violet"]), ("Ae", ox + 102, 54, C["teal"]),
             ("T", ox + 98, 104, C["amber"]), ("M", ox + 132, 120, C["pink"])]
    for (s, x, y, col) in focos:
        b.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{col}" stroke="#fff" stroke-width="0.7"/>')
        b.append(text(x, y + 1.2, s, 3.2 if len(s) == 1 else 2.6, "#fff", 800, "middle"))
    b.append(text(ox + 90, 172, "linha hemiclavicular E", 2.97, C["muted"], 600, "start"))
    b.append(f'<path d="M{ox + 130},12 V176" stroke="{C["muted"]}" stroke-width="0.3" stroke-dasharray="1.2 1"/>')
    # legenda
    lx = 198
    leg = [("A", "Aórtico", "2º EIC, borda esternal D", C["blue"]), ("P", "Pulmonar", "2º EIC, borda esternal E", C["violet"]),
           ("Ae", "Aórtico acessório (Erb)", "3º EIC, borda esternal E", C["teal"]), ("T", "Tricúspide", "4º–5º EIC, borda esternal E inferior", C["amber"]),
           ("M", "Mitral", "ápice: 5º EIC, linha hemiclavicular E", C["pink"])]
    b.append(text(lx, 14, "Focos de ausculta", 5.67, C["ink"], 800, "start", family=SERIF))
    for i, (s, n, d, col) in enumerate(leg):
        y = 28 + i * 17
        b.append(f'<circle cx="{lx + 4}" cy="{y}" r="4" fill="{col}"/>')
        b.append(text(lx + 4, y + 1.2, s, 3.1 if len(s) == 1 else 2.5, "#fff", 800, "middle"))
        b.append(text(lx + 11, y, n, 4.46, C["ink"], 800, "start"))
        b.append(text(lx + 11, y + 5, d, 3.51, C["ink2"], 600, "start"))
    b.append(text(lx, 118.0, "Os focos marcam onde o som de cada valva", 3.51, C["ink2"], 600, "start"))
    b.append(text(lx, 122.6, "melhor se propaga — não a projeção", 3.51, C["ink2"], 600, "start"))
    b.append(text(lx, 127.2, "anatômica da valva (que fica atrás do", 3.51, C["ink2"], 600, "start"))
    b.append(text(lx, 131.8, "esterno, entre o 3º e o 4º EIC).", 3.51, C["ink2"], 600, "start"))
    return svg(300, 180, "\n".join(b), title="Projeção do coração e focos de ausculta")


# ====================================================================== base do coração (valvas)
def fig_valvas():
    b = [DEFS, arrow_defs()]
    cx, cy = 100, 74
    # esqueleto fibroso
    b.append(f'<path d="M58,70 C58,44 84,30 104,32 C126,32 148,46 150,70 C152,96 128,118 100,118 C72,118 58,96 58,70 Z" fill="#fbf3e6" stroke="#e3cfa9" stroke-width="0.8"/>')
    def valve(x, y, r, n, col, rot=0, label=""):
        out = [f'<circle cx="{x}" cy="{y}" r="{r + 2.2}" fill="#f3e2c0" stroke="#d1b47e" stroke-width="0.8"/>',
               f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity=".9"/>']
        for k in range(n):
            a = math.radians(rot + k * 360 / n)
            out.append(f'<path d="M{x},{y} L{x + r * math.cos(a):.2f},{y + r * math.sin(a):.2f}" stroke="#fff" stroke-width="0.9" stroke-linecap="round"/>')
        return "".join(out)
    # aórtica (central), pulmonar (anterior-esquerda), mitral (posterior-esquerda), tricúspide (direita)
    b.append(valve(100, 62, 11, 3, "#f08a8a", -90))
    b.append(valve(120, 38, 9.5, 3, "#8b90ee", 90))
    b.append(valve(124, 90, 15, 2, "#ef9a8a", 180))
    b.append(valve(77, 88, 15.5, 3, "#9aa0f2", -90))
    # óstios coronários
    b.append(vessel("M91,56 C82,54 72,56 60,62", ART, ARTD, 1.6))
    b.append(vessel("M109,58 C120,60 134,62 148,64", ART, ARTD, 1.6))
    b.append(f'<circle cx="91" cy="56" r="1.8" fill="{ART}" stroke="{ARTD}" stroke-width="0.4"/>')
    b.append(f'<circle cx="109" cy="58" r="1.8" fill="{ART}" stroke="{ARTD}" stroke-width="0.4"/>')
    # trígonos
    b.append(f'<path d="M96,76 L106,77 L100,84 Z" fill="#d9b16a"/>')
    b.append(f'<path d="M112,73 L119,75 L114,79 Z" fill="#d9b16a"/>')
    b.append(f'<path d="M100,84 C99,90 98,96 97,100" stroke="#e0a82e" stroke-width="1.4" fill="none" stroke-dasharray="1.2 0.8"/>')
    lab = []
    leader(lab, 124, 34, 168, 18, "Valva pulmonar", "anterior, direita e esquerda", "start")
    leader(lab, 104, 68, 168, 36, "Valva aórtica", "coronária D, coronária E, não coronária", "start")
    leader(lab, 140, 63, 168, 54, "A. coronária E", "do seio de Valsalva esquerdo", "start", ART, ARTD)
    leader(lab, 134, 94, 168, 74, "Valva mitral", "anterior (aórtica) e posterior", "start")
    leader(lab, 116, 76, 168, 92, "Trígono fibroso E", "", "start")
    leader(lab, 68, 59, 32, 36, "A. coronária D", "do seio de Valsalva direito", "end", ART, ARTD)
    leader(lab, 70, 92, 32, 70, "Valva tricúspide", "anterior, posterior e septal", "end")
    leader(lab, 100, 86, 100, 124, "Corpo fibroso central", "trígono D · atravessado pelo His", "middle")
    lab.append(text(100, 139, "ANTERIOR ↑ · POSTERIOR ↓ · vista superior, átrios removidos", 2.6, C["muted"], 700, "middle"))
    inner = "\n".join(b + lab)
    return svg(282, 146, f'<g transform="translate(30,2)">{inner}</g>', title="Base do coração: valvas e esqueleto fibroso")


# ====================================================================== 17 segmentos (bull's-eye)
def fig_17seg():
    b = []
    cx, cy = 60, 58
    r = [0, 13, 26, 39, 50]
    LAD, RCA, LCX = "#e5484d", "#3e63dd", "#0e9f8e"
    terr = {1: LAD, 2: LAD, 3: RCA, 4: RCA, 5: LCX, 6: LCX, 7: LAD, 8: LAD, 9: RCA, 10: RCA, 11: LCX, 12: LCX,
            13: LAD, 14: LAD, 15: RCA, 16: LCX, 17: LAD}
    def sector(r1, r2, a1, a2, col, n):
        a1r, a2r = math.radians(a1), math.radians(a2)
        p = lambda rr, a: (cx + rr * math.cos(a), cy + rr * math.sin(a))
        x1, y1 = p(r2, a1r); x2, y2 = p(r2, a2r); x3, y3 = p(r1, a2r); x4, y4 = p(r1, a1r)
        large = 1 if (a2 - a1) > 180 else 0
        d = f"M{x1:.2f},{y1:.2f} A{r2},{r2} 0 {large} 1 {x2:.2f},{y2:.2f} L{x3:.2f},{y3:.2f} A{r1},{r1} 0 {large} 0 {x4:.2f},{y4:.2f} Z"
        am = math.radians((a1 + a2) / 2)
        tx, ty = p((r1 + r2) / 2, am)
        return (f'<path d="{d}" fill="{col}" fill-opacity=".82" stroke="#fff" stroke-width="0.8"/>'
                + text(tx, ty + 1.3, str(n), 3.6, "#fff", 800, "middle"))
    # anel basal (1-6) e médio (7-12): 6 segmentos de 60°, começando no anterior (topo = −90°)
    names_b = [1, 2, 3, 4, 5, 6]  # anterior, anterosseptal, inferosseptal, inferior, inferolateral, anterolateral
    for k, n in enumerate(names_b):
        a1 = -120 - k * 60 + 0
        # sentido anti-horário a partir do anterior (topo) para o septo (esquerda do observador)
        b.append(sector(r[3], r[4], -120 - k * 60, -60 - k * 60, terr[n], n))
    for k, n in enumerate([7, 8, 9, 10, 11, 12]):
        b.append(sector(r[2], r[3], -120 - k * 60, -60 - k * 60, terr[n], n))
    for k, n in enumerate([13, 14, 15, 16]):
        b.append(sector(r[1], r[2], -135 - k * 90, -45 - k * 90, terr[n], n))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r[1]}" fill="{terr[17]}" fill-opacity=".82" stroke="#fff" stroke-width="0.8"/>')
    b.append(text(cx, cy + 1.3, "17", 3.6, "#fff", 800, "middle"))
    b.append(text(cx, cy - r[4] - 2.5, "anterior", 2.6, C["muted"], 700, "middle"))
    b.append(text(cx, cy + r[4] + 4.5, "inferior", 2.6, C["muted"], 700, "middle"))
    b.append(text(cx - r[4] - 2, cy + 1, "septal", 2.6, C["muted"], 700, "end"))
    b.append(text(cx + r[4] + 2, cy + 1, "lateral", 2.6, C["muted"], 700, "start"))
    # legenda
    lx = 128
    items = [(LAD, "Descendente anterior", "1, 2, 7, 8, 13, 14, 17"), (RCA, "Coronária direita", "3, 4, 9, 10, 15"), (LCX, "Circunflexa", "5, 6, 11, 12, 16")]
    for i, (col, n, s) in enumerate(items):
        y = 26 + i * 15
        b.append(f'<rect x="{lx}" y="{y - 4}" width="6" height="6" rx="1.4" fill="{col}"/>')
        b.append(text(lx + 8.5, y, n, 3.4, C["ink"], 800))
        b.append(text(lx + 8.5, y + 4, "segmentos " + s, 2.7, C["ink2"], 600))
    b.append(text(lx, 78, "Anéis: basal (1–6) · médio (7–12) · apical", 2.6, C["ink2"], 600))
    b.append(text(lx, 82, "(13–16) · ápice (17). Atribuição típica;", 2.6, C["ink2"], 600))
    b.append(text(lx, 86, "varia com a dominância e a anatomia individual.", 2.6, C["ink2"], 600))
    b.append(text(lx, 92, "Modelo de 17 segmentos (Cerqueira et al., 2002)", 2.5, C["muted"], 700))
    return svg(206, 116, "\n".join(b), title="Territórios coronarianos — 17 segmentos")


# ====================================================================== pericárdio
def fig_pericardio():
    b = [DEFS, arrow_defs()]
    # esquema em camadas (corte)
    cx, cy = 62, 66
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="52" ry="50" fill="#f2e6d8" stroke="#bfa58a" stroke-width="1.6"/>')   # fibroso
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="47.5" ry="45.5" fill="#fff" stroke="#6fb7d8" stroke-width="1"/>')     # seroso parietal
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="46" ry="44" fill="#dff1f8"/>')                                          # cavidade
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="40" ry="38" fill="url(#mioA)" stroke="#6fb7d8" stroke-width="1.2"/>') # visceral + miocárdio
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="24" ry="22" fill="url(#cavA)"/>')
    b.append(text(cx, cy + 1.5, "cavidade", 3, C["red"], 800, "middle"))
    b.append(text(cx, cy + 5.5, "ventricular", 3, C["red"], 800, "middle"))
    L = []
    leader(L, cx + 50, cy - 14, 136, 18, "Pericárdio fibroso", "denso, inextensível · fixo ao diafragma e esterno", "start")
    leader(L, cx + 46, cy + 8, 136, 34, "Lâmina parietal (serosa)", "reveste o fibroso por dentro", "start")
    leader(L, cx + 43, cy + 18, 136, 50, "Cavidade pericárdica", "15–50 mL de líquido seroso", "start", "#2b8bb5")
    leader(L, cx + 37, cy + 26, 136, 66, "Lâmina visceral = epicárdio", "aderida ao miocárdio", "start")
    leader(L, cx + 26, cy + 10, 136, 82, "Miocárdio", "", "start")
    leader(L, cx + 12, cy + 18, 136, 96, "Endocárdio", "", "start")
    inner = "\n".join(b + L)
    return svg(240, 120, inner, title="Camadas do pericárdio")


def fig_seios():
    b = [DEFS, arrow_defs()]
    # seios (vista posterior da parede do saco)
    ox, oy = 2, 2
    b.append(f'<rect x="{ox}" y="{oy}" width="96" height="110" rx="10" fill="#fbf3ea" stroke="#bfa58a" stroke-width="0.8"/>')
    b.append(text(ox + 48, oy + 7, "Saco pericárdico sem o coração", 3, C["ink"], 800, "middle", family=SERIF))
    b.append(text(ox + 48, oy + 11, "(parede posterior, vista anterior)", 2.4, C["muted"], 600, "middle"))
    # reflexão arterial (Ao + TP)
    b.append(f'<ellipse cx="{ox + 48}" cy="{oy + 23}" rx="20" ry="7" fill="#fff" stroke="{C["red"]}" stroke-width="0.8"/>')
    b.append(f'<circle cx="{ox + 40}" cy="{oy + 23}" r="5" fill="url(#aorta)"/><circle cx="{ox + 56}" cy="{oy + 23}" r="5" fill="url(#pulm)"/>')
    b.append(text(ox + 40, oy + 24.3, "Ao", 2.6, "#fff", 800, "middle"))
    b.append(text(ox + 56, oy + 24.3, "TP", 2.6, "#fff", 800, "middle"))
    # reflexão venosa (VCS, VCI, 4 VP) em "J" invertido
    b.append('<g transform="translate(0,6)">')
    b.append(f'<path d="M{ox + 18},{oy + 42} C{ox + 18},{oy + 40} {ox + 26},{oy + 38} {ox + 30},{oy + 42} L{ox + 30},{oy + 80} C{ox + 40},{oy + 88} {ox + 58},{oy + 88} {ox + 66},{oy + 80} L{ox + 66},{oy + 50} C{ox + 70},{oy + 46} {ox + 80},{oy + 46} {ox + 82},{oy + 50} L{ox + 82},{oy + 92} C{ox + 70},{oy + 102} {ox + 26},{oy + 102} {ox + 18},{oy + 92} Z" fill="#fff" stroke="{C["blue"]}" stroke-width="0.8"/>')
    for (x, y, s) in [(24, 46, "VCS"), (24, 94, "VCI"), (74, 54, "VP"), (74, 66, "VP"), (36, 78, "VP"), (60, 78, "VP")]:
        b.append(f'<circle cx="{ox + x}" cy="{oy + y}" r="3.6" fill="url(#veia)"/>')
        b.append(text(ox + x, oy + y + 1, s, 2, "#fff", 800, "middle"))
    b.append(f'<rect x="{ox + 34}" y="{oy + 50}" width="28" height="22" rx="3" fill="{C["amber"]}" opacity=".25"/>')
    b.append(text(ox + 48, oy + 60, "seio", 2.8, "#8a5a00", 800, "middle"))
    b.append(text(ox + 48, oy + 64, "oblíquo", 2.8, "#8a5a00", 800, "middle"))
    b.append('</g>')
    b.append(f'<path d="M{ox + 8},{oy + 34} C{ox + 30},{oy + 34} {ox + 66},{oy + 34} {ox + 90},{oy + 34}" stroke="{C["teal"]}" stroke-width="0.9" fill="none" marker-end="url(#ar-teal)" marker-start="url(#ar-teal)"/>')
    b.append(text(ox + 48, oy + 39.5, "seio transverso (atrás de Ao e TP)", 2.5, C["teal"], 800, "middle"))
    return svg(100, 116, "\n".join(b), title="Seios pericárdicos")


# ====================================================================== interior (câmaras)
def fig_camaras():
    b = [DEFS]
    # vasos
    b.append('<path d="M56,8 h20 v70 h-20z" fill="url(#veia)"/>')
    b.append('<path d="M58,170 h18 v34 h-18z" fill="url(#veia)"/>')
    b.append('<path d="M100,92 C98,60 104,40 120,32 C138,24 160,28 168,44 L156,52 C150,42 136,40 128,46 C118,54 116,72 118,92 Z" fill="url(#aorta)"/>')
    b.append('<path d="M120,100 C120,78 126,62 140,56 L150,68 C138,74 134,86 134,102 Z" fill="url(#pulm)" opacity=".9"/>')
    for (y) in (96, 110):
        b.append(f'<path d="M182,{y} h18 v7 h-18z" fill="url(#aorta)" opacity=".9"/>')
    # paredes
    b.append('<path d="M60,78 C38,86 28,110 34,136 C42,170 94,206 148,222 C172,196 194,162 194,128 C194,104 186,90 172,84 C140,74 90,72 60,78 Z" fill="url(#mioA)" filter="url(#sh)"/>')
    # cavidades
    b.append('<path d="M60,88 C46,96 42,116 48,130 L98,132 C102,116 99,100 92,90 C82,84 68,84 60,88 Z" fill="url(#cavA)"/>')   # AD
    b.append('<path d="M118,88 C112,98 112,116 116,130 L180,133 C184,116 181,100 172,92 C154,84 132,84 118,88 Z" fill="url(#cavA)"/>')  # AE
    b.append('<path d="M46,142 L100,142 C102,162 110,182 122,200 C92,188 60,166 46,142 Z" fill="url(#cavA)"/>')  # VD (parede fina)
    b.append('<path d="M126,145 L176,147 C174,170 162,192 146,206 C136,186 128,164 126,145 Z" fill="url(#cavA)"/>')  # VE (parede espessa)
    # septo membranoso (área fina)
    b.append('<path d="M100,136 L118,138 L114,146 L104,146 Z" fill="#f7d9d5" stroke="#d88c8c" stroke-width="0.4"/>')
    # fossa oval
    b.append('<ellipse cx="104" cy="110" rx="5" ry="7" fill="#f5c0b8" stroke="#c46b72" stroke-width="0.6"/>')
    # crista terminal e músculos pectíneos
    b.append('<path d="M62,90 C54,104 52,118 56,130" fill="none" stroke="#c4505d" stroke-width="2"/>')
    for k in range(5):
        y = 96 + k * 7
        b.append(f'<path d="M56,{y} C50,{y + 1} 48,{y + 3} 46,{y + 4}" fill="none" stroke="#d0707a" stroke-width="1.1"/>')
    # óstio do seio coronário
    b.append('<ellipse cx="88" cy="128" rx="3" ry="2" fill="#7b2a36"/>')
    # valvas AV + cordas + papilares
    for (x1, x2, y) in [(48, 98, 136), (118, 180, 139)]:
        m = (x1 + x2) / 2
        b.append(f'<path d="M{x1},{y} Q{m - 10},{y + 9} {m - 3},{y + 3}" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>')
        b.append(f'<path d="M{m + 3},{y + 3} Q{m + 10},{y + 9} {x2},{y}" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>')
    # papilares VE
    b.append('<path d="M140,190 C136,180 136,170 140,164 C144,170 146,180 142,190 Z" fill="#b8404e"/>')
    b.append('<path d="M164,182 C166,172 168,164 172,160 C172,168 170,178 166,186 Z" fill="#b8404e"/>')
    for (px, py, ex, ey) in [(140, 164, 136, 144), (140, 164, 146, 144), (172, 160, 160, 144), (172, 160, 170, 143)]:
        b.append(f'<path d="M{px},{py} L{ex},{ey}" stroke="#fff" stroke-width="0.35"/>')
    # papilar VD + banda moderadora
    b.append('<path d="M84,182 C80,172 80,164 84,158 C88,164 90,172 86,182 Z" fill="#b8404e"/>')
    b.append('<path d="M100,170 C94,168 90,166 86,164" stroke="#a83445" stroke-width="2.6" stroke-linecap="round" fill="none"/>')
    for (ex, ey) in [(70, 142), (80, 141), (90, 142)]:
        b.append(f'<path d="M84,158 L{ex},{ey}" stroke="#fff" stroke-width="0.35"/>')
    # valva aórtica (no VE→Ao) e pulmonar
    b.append('<path d="M120,96 q4,4 8,0 q4,4 8,0" fill="none" stroke="#fff" stroke-width="1"/>')
    L = []
    leader(L, 66, 30, 30, 18, "Veia cava superior", "", "end")
    leader(L, 58, 100, 30, 40, "Crista terminal", "limite liso/trabeculado", "end")
    leader(L, 76, 110, 30, 58, "Átrio direito", "", "end")
    leader(L, 47, 112, 30, 76, "Músculos pectíneos", "parte trabeculada do AD", "end")
    leader(L, 88, 128, 30, 94, "Óstio do seio coronário", "valva de Tebésio", "end")
    leader(L, 60, 138, 30, 112, "Valva tricúspide", "", "end")
    leader(L, 80, 150, 30, 130, "Cordas tendíneas", "", "end")
    leader(L, 66, 156, 30, 148, "Ventrículo direito", "parede ≤ 5 mm", "end")
    leader(L, 96, 169, 30, 166, "Trabécula septomarginal", "(banda moderadora) · leva o ramo D", "end")
    leader(L, 84, 176, 30, 184, "M. papilar anterior", "", "end")
    leader(L, 67, 194, 30, 202, "Veia cava inferior", "", "end")
    leader(L, 140, 34, 212, 22, "Aorta ascendente", "", "start")
    leader(L, 140, 66, 212, 38, "Tronco pulmonar", "", "start")
    leader(L, 104, 106, 212, 54, "Fossa oval", "resquício do forame oval", "start")
    leader(L, 190, 100, 212, 70, "Veias pulmonares", "", "start")
    leader(L, 150, 110, 212, 86, "Átrio esquerdo", "parede lisa", "start")
    leader(L, 110, 141, 212, 104, "Septo membranoso", "local típico de CIV", "start")
    leader(L, 160, 141, 212, 120, "Valva mitral", "", "start")
    leader(L, 120, 175, 212, 138, "Septo muscular", "", "start")
    leader(L, 170, 172, 212, 156, "M. papilar anterolateral", "dupla irrigação (DA + Cx)", "start")
    leader(L, 142, 182, 212, 174, "M. papilar posteromedial", "só a DP → rompe mais no IAM", "start")
    leader(L, 160, 196, 212, 192, "Ventrículo esquerdo", "parede ≈ 6–10 mm", "start")
    inner = "\n".join(b + L)
    return svg(330, 226, f'<g transform="translate(46,0)">{inner}</g>', title="Interior do coração")


# ====================================================================== triângulo de Koch
def fig_koch():
    b = [DEFS, arrow_defs()]
    b.append('<rect x="4" y="4" width="132" height="100" rx="8" fill="#fbe7e2" stroke="#e7b7ae" stroke-width="0.6"/>')
    b.append(text(70, 11, "Parede septal do AD (vista lateral direita)", 3, C["ink"], 800, "middle", family=SERIF))
    b.append('<path d="M20,4 h22 v20 C36,28 26,28 20,24 Z" fill="url(#veia)"/>')
    b.append(text(31, 16, "VCS", 2.6, "#fff", 800, "middle"))
    b.append('<path d="M14,84 C20,78 30,78 36,84 L36,104 L14,104 Z" fill="url(#veia)"/>')
    b.append(text(25, 96, "VCI", 2.6, "#fff", 800, "middle"))
    b.append('<ellipse cx="46" cy="50" rx="10" ry="13" fill="#f5c0b8" stroke="#c46b72" stroke-width="0.8"/>')
    b.append(text(46, 51, "fossa", 2.4, "#a0404c", 800, "middle"))
    b.append(text(46, 54.4, "oval", 2.4, "#a0404c", 800, "middle"))
    # valva de Eustáquio e tendão de Todaro
    b.append('<path d="M36,82 C48,76 56,72 64,68" stroke="#c46b72" stroke-width="1.6" fill="none"/>')
    b.append('<path d="M64,68 C78,60 92,52 104,44" stroke="#8d2236" stroke-width="0.9" fill="none" stroke-dasharray="2 1"/>')
    # óstio do seio coronário
    b.append('<ellipse cx="66" cy="82" rx="6" ry="4.4" fill="#7b2a36"/>')
    # anel tricúspide (válvula septal)
    b.append('<path d="M74,98 C90,86 104,68 112,46" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/>')
    b.append('<path d="M74,98 C90,86 104,68 112,46" stroke="#9aa0f2" stroke-width="1.4" fill="none" stroke-linecap="round"/>')
    # triângulo
    b.append('<path d="M66,77 L104,46 L76,92 Z" fill="#ffd166" fill-opacity=".45" stroke="#b7791f" stroke-width="0.6"/>')
    b.append('<ellipse cx="100" cy="50" rx="3.6" ry="2.6" fill="#ffd166" stroke="#b7791f" stroke-width="0.7"/>')
    b.append('<path d="M102,48 C108,42 112,38 116,34" stroke="#ffd166" stroke-width="1.6" fill="none"/>')
    L = []
    leader(L, 114, 36, 150, 16, "Feixe de His", "atravessa o corpo fibroso central", "start")
    leader(L, 100, 50, 150, 34, "Nó AV compacto", "no ápice do triângulo", "start")
    leader(L, 84, 58, 150, 50, "Tendão de Todaro", "continuação da valva de Eustáquio", "start")
    leader(L, 98, 72, 150, 66, "Válvula septal da tricúspide", "", "start")
    leader(L, 70, 84, 150, 82, "Óstio do seio coronário", "base do triângulo", "start")
    leader(L, 50, 79, 150, 98, "Valva da VCI (Eustáquio)", "", "start")
    b.append(text(76, 74, "Koch", 3, "#8a5a00", 800, "middle", family=SERIF))
    inner = "\n".join(b + L)
    return svg(228, 108, inner, title="Triângulo de Koch")


# ====================================================================== arco aórtico e nervos
def fig_arco():
    b = [DEFS, arrow_defs()]
    # traqueia e esôfago (atrás)
    b.append('<rect x="92" y="4" width="16" height="70" rx="6" fill="#e8eef6" stroke="#b9c6d8" stroke-width="0.6"/>')
    for y in range(8, 72, 6):
        b.append(f'<path d="M92,{y} h16" stroke="#c6d2e2" stroke-width="1.2"/>')
    # aorta
    b.append('<path d="M82,120 C80,86 84,62 98,50 C114,38 140,38 152,52 C160,62 160,78 158,96 L158,132 L146,132 L146,96 C148,80 146,68 140,62 C132,54 116,54 108,62 C98,72 96,92 98,120 Z" fill="url(#aorta)" filter="url(#sh)"/>')
    for d in ["M102,52 C96,40 90,26 84,10", "M118,44 C118,32 118,18 118,6", "M136,46 C142,34 148,22 156,8"]:
        b.append(f'<path d="{d}" fill="none" stroke="#9e2236" stroke-width="8.4" stroke-linecap="round"/><path d="{d}" fill="none" stroke="url(#aortaV)" stroke-width="7.2" stroke-linecap="round"/>')
    b.append('<path d="M88,20 C84,12 80,8 74,4" fill="none" stroke="#9e2236" stroke-width="5.4" stroke-linecap="round"/><path d="M88,20 C84,12 80,8 74,4" fill="none" stroke="url(#aortaV)" stroke-width="4.4" stroke-linecap="round"/>')
    # tronco pulmonar
    b.append('<path d="M110,130 C110,112 114,98 124,90 C132,84 146,82 160,84 L176,84 L176,94 L160,94 C148,94 140,98 136,104 C130,112 128,122 128,130 Z" fill="url(#pulm)"/>')
    b.append('<path d="M124,92 C114,90 104,90 94,92" fill="none" stroke="#3e42a3" stroke-width="9" stroke-linecap="round" opacity=".75"/>')
    # ligamento arterioso
    b.append('<path d="M146,86 L148,70" stroke="#c9a27a" stroke-width="2.4" stroke-linecap="round"/>')
    # nervos vagos e laríngeo recorrente
    b.append('<path d="M166,4 C162,30 156,52 152,70 C150,80 150,100 152,130" fill="none" stroke="#f0b429" stroke-width="1.4"/>')
    b.append('<path d="M151,74 C148,82 144,84 140,80 C136,74 134,60 128,40 C124,26 116,16 108,6" fill="none" stroke="#f0b429" stroke-width="1.1" stroke-dasharray="2 0.8"/>')
    b.append('<path d="M64,4 C66,30 70,50 74,70" fill="none" stroke="#f0b429" stroke-width="1.4"/>')
    b.append('<path d="M72,22 C76,30 80,34 86,32 C92,28 96,20 100,8" fill="none" stroke="#f0b429" stroke-width="1.1" stroke-dasharray="2 0.8"/>')
    L = []
    leader(L, 86, 14, 50, 8, "A. subclávia D", "", "end")
    leader(L, 92, 26, 50, 22, "N. laríngeo recorrente D", "contorna a subclávia D", "end", "#b7791f")
    leader(L, 96, 34, 50, 38, "Tronco braquiocefálico", "1º ramo do arco", "end")
    leader(L, 70, 46, 50, 54, "N. vago D", "", "end", "#b7791f")
    leader(L, 98, 92, 50, 90, "A. pulmonar D", "passa sob o arco", "end")
    leader(L, 84, 104, 50, 106, "Aorta ascendente", "", "end")
    leader(L, 118, 16, 190, 6, "A. carótida comum E", "", "start")
    leader(L, 152, 16, 190, 20, "A. subclávia E", "", "start")
    leader(L, 164, 30, 190, 34, "N. vago E", "", "start", "#b7791f")
    leader(L, 147, 76, 190, 50, "Ligamento arterioso", "", "start")
    leader(L, 140, 80, 190, 66, "N. laríngeo recorrente E", "contorna o arco (lig. arterioso)", "start", "#b7791f")
    leader(L, 170, 89, 190, 84, "A. pulmonar E", "", "start")
    leader(L, 120, 120, 190, 104, "Tronco pulmonar", "", "start")
    leader(L, 152, 124, 190, 122, "Aorta descendente", "", "start")
    inner = "\n".join(b + L)
    return svg(292, 138, f'<g transform="translate(26,2)">{inner}</g>', title="Arco aórtico e relações")


def generate(out):
    os.makedirs(out, exist_ok=True)
    figs = {"anat-coracao-anterior.svg": fig_coracao_anterior(), "anat-coracao-posterior.svg": fig_coracao_posterior(),
            "anat-capa.svg": fig_capa(), "anat-torax.svg": fig_torax(), "anat-valvas.svg": fig_valvas(),
            "anat-17seg.svg": fig_17seg(), "anat-pericardio.svg": fig_pericardio(), "anat-seios.svg": fig_seios(), "anat-camaras.svg": fig_camaras(),
            "anat-koch.svg": fig_koch(), "anat-arco.svg": fig_arco()}
    for k, v in figs.items():
        open(os.path.join(out, k), "w").write(v)


if __name__ == "__main__":
    import sys
    generate(sys.argv[1])

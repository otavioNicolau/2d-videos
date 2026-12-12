"""Laurinha (muriçoca) e Luisinho (mosquito) no estilo oficial da BIBLIA_VISUAL.md.

Regras aplicadas (ver BIBLIA_VISUAL.md §3):
- preenchimento CHAPADO (sem gradiente, brilho, sombra interna ou desfoque);
- contorno = cor da peça escurecida, espessura UNIFORME ≈ 1,1 % da altura, pontas arredondadas;
- braços e pernas em TRAÇO, mãos de 3 dedos-traço; olho = elipse branca contornada + pupila-ponto;
  bochecha = círculo chapado; detalhes internos = traços soltos;
- asas chapadas brancas semitransparentes; batida de asa em 3 poses (sem borrão).
Canais de pose iguais aos da turma (coreografia, expressões e visemas funcionam igual) + `fly`, `wing_phase`, `dangle`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import skia

from ..drawing.ink import Brush, Ink, ellipse_pts
from .base import Character, View, lerp, rot
from .kit import ik2

H_REF = 470.0
LINE = H_REF * 0.0115            # ≈ 5,4 unidades — contorno padrão (BÍBLIA §3.1)
LIMB = LINE * 1.9                # braços/pernas em traço
ARM_A, ARM_B, ARM_K = 56, 52, 0.82   # braço e antebraço; escala dos alvos das mãos
PUPIL = "#000000"


def dark(hex_color: str, k: float = 0.82) -> str:
    """Cor de contorno: a própria cor escurecida (e levemente mais saturada)."""
    c = hex_color.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    m = max(r, g, b)
    r, g, b = (int(v * k - (m - v) * 0.12) for v in (r, g, b))
    return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, v)) for v in (r, g, b)))


def _rgba(h: str, a: float = 1.0):
    c = h.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


@dataclass
class FlatLook:
    body: str                  # cabeça + tórax
    belly_a: str               # listras do abdômen
    belly_b: str
    shoe: str
    sole: str
    pom: str                   # bolinha das antenas
    cheek: str
    lashes: bool = False
    bow: str = ""              # laço (Laurinha)
    curl: bool = False         # topetinho em espiral (Luisinho)
    extra: dict = field(default_factory=dict)



# ── olhos e boca no giro da cabeça (BIBLIA_VISUAL §4: desenho chapado, olhos sempre redondinhos) ──
OLHO_MAX = 0.9       # ângulo máximo (rad) do centro do olho: nunca encosta na borda da cabeça
PERFIL = 0.7         # giro a partir do qual o rosto está de perfil (só então o olho de trás some)
DESLOCA_MAX = 0.52   # quanto o rosto (olhos e boca) anda para o lado do giro antes do perfil
BOCA_MAX = 1.0


def _rosto(v) -> tuple[float, float, float]:
    """(sentido, deslocamento do rosto, abertura entre os olhos) para o giro da cabeça."""
    t = max(-1.0, min(1.0, v.turn))
    f = 1.0 if t >= 0 else -1.0
    s = abs(t)
    if s <= PERFIL:
        return f, f * min(s * (math.pi / 2) * 0.92, DESLOCA_MAX), 0.42 - 0.04 * s / PERFIL
    u = (s - PERFIL) / (1 - PERFIL)
    return f, f * (DESLOCA_MAX + (BOCA_MAX - DESLOCA_MAX) * u), 0.38


def _olho(v, cx: float, r: float, side: int):
    """(x, largura) do olho `side` com a cabeça girada, ou None se ele fica escondido.
    1ª versão: o olho seguia a esfera à risca (olho de trás espremido no contorno). 2ª (17/11 cedo): o de trás sumia a
    partir do giro 0,37 — rosto quase de frente com um olho só. Agora o rosto inteiro anda para o lado do giro, os
    dois olhos ficam visíveis e redondinhos até o perfil (giro 0,7) e só então o de trás some."""
    f, shift, spread = _rosto(v)
    s = abs(max(-1.0, min(1.0, v.turn)))
    if s <= PERFIL:
        a = side * spread + shift
    else:
        if side * f > 0:                                   # de perfil: só o olho da frente
            return None
        u = (s - PERFIL) / (1 - PERFIL)
        a = f * ((DESLOCA_MAX - spread) + (0.75 - (DESLOCA_MAX - spread)) * u)
    a = max(-OLHO_MAX, min(OLHO_MAX, a))
    return cx + r * 0.78 * math.sin(a), 0.75 + 0.25 * math.cos(a)


ESTILO_PALPEBRA = "classico"  # olho meio fechado: "classico" (o de sempre, sem a faixa branca — escolha do usuário 24/11) | "curva" | "reta" | "meia_lua"


class FlatMuri(Character):
    flies = True

    def __init__(self, cid: str, name: str, look: FlatLook):
        self.look = look
        super().__init__(
            id=cid, name=name, canvas=(820, 760), anchor=(410, 690), height=H_REF, palette=look.__dict__,
            defaults={
                "turn": 0.15, "back": False, "lean": 0.0, "squash": 1.0, "body_y": 0.0, "body_x": 0.0,
                "head_tilt": 0.0, "head_dx": 0.0, "head_dy": 0.0, "head_turn": 0.0,
                "hand_n_x": -55.0, "hand_n_y": 75.0, "hand_n_bend": 0.3, "paw_n": 0.0,
                "hand_f_x": 55.0, "hand_f_y": 75.0, "hand_f_bend": -0.3, "paw_f": 0.0,
                "foot_n_x": -14.0, "foot_n_y": 0.0, "foot_n_bend": 0.0, "foot_n_rot": 0.0,
                "foot_f_x": 16.0, "foot_f_y": 0.0, "foot_f_bend": 0.0, "foot_f_rot": 0.0,
                "mouth": "X", "smile": 0.8, "brow_y": 0.2, "blush": 1.0, "stars": 0.0, "speed": 0.0,
                "holding": "", "holding_f": "", "wing_phase": 0.0, "bank": 0.0, "dangle": 0.0, "hair_bounce": 0.0,
                "fly": 0.0, "rot_pivot": 0.55, "bigode": 0.0, "chocolate": 0.0, "lama": 0.0, "estufa": 0.0, "mumia": 0.0, "lingua": 0.0, "estrela": 0.0, "pisca": 0.0, "mochila_frente": 0.0, "mochila_mexe": 0.0, "gosma": 0.0, "cozinheiro": 0.0, "bochecha": 0.0, "ossinhos": 0.0, "brilho_osso": 0.0, "pijama": 0.0, "mochila": 0.0, "buzz": 0.0, "suor": 0.0,
                "despenteado": 0.0, "melado": 0.0, "frio": 0.0, "bafinho": 0.0, "espuma": 0.0, "brilho": 0.0, "cuspe": 0.0, "blusa": 0.0, "juba": 0.0, "tubarao": 0.0, "coroa": 0.0, "tutu": 0.0,
                "boca_o": 0.0, "oculos_grau": 0.0, "oculos_sol": 0.0, "nariz_vermelho": 0.0, "vestido": 0.0,
            })

    # ------------------------------------------------------------------ primitivas chapadas
    def _shape(self, k: Ink, pts, fill: str, line: str | None = None, alpha: float = 1.0, w: float = LINE, smooth=True):
        """Forma chapada com contorno uniforme na cor da peça escurecida."""
        br = Brush(width=w, vary=0.0, ink=_rgba(line or dark(fill)), jitter=0.0)
        return k.shape(pts, fill=_rgba(fill, alpha), brush=br, smooth=smooth, line=w)

    def _line(self, k: Ink, pts, col: str, w: float = LINE, alpha: float = 1.0):
        k.stroke(pts, w, taper=(0.0, 0.0), color_=_rgba(col, alpha))

    # ------------------------------------------------------------------ corpo
    def draw(self, ink: Ink, P: dict) -> None:
        L = self.look
        v = View(P["turn"], P["back"])
        f, s = v.f, v.side
        fly = max(0.0, min(1.0, P.get("fly", 0.0)))
        sq = P["squash"]
        hip = (P["body_x"] * f, -104 + P["body_y"] - 165 * fly)
        ang = (P["lean"] + P.get("bank", 0.0) * fly) * f

        def T(p):
            return rot((hip[0] + p[0] * sq ** -0.5, hip[1] + p[1] * sq), ang, hip)

        # sombra chapada no chão (BÍBLIA §3.6)
        ink.shape(ellipse_pts(hip[0] * 0.3, -4, 82 - 32 * fly, 12 - 4 * fly, 0, 16),
                  fill=(0, 0, 0, 0.13 - 0.06 * fly), line=0)
        C = T((f * s * 8 + P["head_dx"] * f, -196 + P["head_dy"]))
        hv = View(max(-1, min(1, P["turn"] + P["head_turn"])), P["back"])
        ht = ang * 0.5 + P["head_tilt"] * f

        # asas: as duas ATRÁS do corpo, saindo das costas (de frente abrem para os lados; de perfil vão para trás)
        if L.extra.get("asas", True):
            for side in (-1, 1):
                self._wing(ink, P, T((side * 10 * (1 - s) - f * 10 * s, -66)), f, fly, far=(side == f), side=side, s=s)
        if P.get("mochila", 0) > 0.5:          # mochila nas costas (atrás do tórax; aparece pelas bordas)
            self._mochila(ink, T, f, s)
        self._abdomen(ink, T, f)
        if L.extra.get("patas_meio"):        # formiga: o par do meio (6 patinhas)
            for side in (-1, 1):
                a0 = T((side * 34, -22))
                k1 = T((side * 92, -8))
                k2 = T((side * 112, 34))
                col = dark(L.body, 0.75)
                self._line(ink, [a0, k1, k2], col, w=LIMB * 0.9)
                self._line(ink, [k2, (k2[0] + side * 12, k2[1] + 4)], col, w=LIMB * 0.9)   # pezinho
        self._arm(ink, P, "f", T((lerp(38 * f, 8 * f, s), -62)), f, behind=True)
        self._leg(ink, P, "f", T((lerp(16 * f, 6 * f, s), -2)), f, s, fly, behind=True)
        self._leg(ink, P, "n", T((lerp(-16 * f, -4 * f, s), 0)), f, s, fly, behind=False)
        # tórax (gota) — mesma cor do corpo
        self._shape(ink, [T(p) for p in ((0, -80), (30, -74), (44, -44), (44, -10), (26, 10), (0, 14), (-26, 10), (-44, -10), (-44, -44), (-30, -74))], L.body)
        if L.extra.get("pintas"):             # casco de joaninha: risca do meio + pintinhas
            self._line(ink, [T((0, -78)), T((0, 12))], dark(L.body, 0.6), w=LINE)
            for dx, dy, r in ((-24, -52, 9), (22, -46, 10), (-28, -12, 8), (26, -10, 9)):
                q = T((dx, dy))
                ink.shape(ellipse_pts(q[0], q[1], r, r, 0, 12), fill=_rgba(L.extra["pintas"]), line=0)
        if P.get("tutu", 0) > 0.5:             # saia de bailarina (fantasia): babados cor-de-rosa na cintura
            self._shape(ink, [T(p_) for p_ in ((-58, -4), (58, -4), (104, 34), (60, 44), (0, 40), (-60, 44), (-104, 34))], "#FF9AC8", line="#E0609A")
            for j in range(7):                      # babados
                q = T((-84 + j * 28, 38))
                ink.shape(ellipse_pts(q[0], q[1], 20, 12, 0, 12), fill=_rgba("#FFC7E3"), line=0)
        if P.get("blusa", 0) > 0.5:            # blusinha de lã do carneirinho (Méé, Carneirinho!): fofa, gola e barra canelada
            la, gola = "#FFF7EC", ("#FF8CC0" if L.bow else "#7DB8FF")
            corpo = [T(p) for p in ((0, -84), (34, -78), (50, -46), (50, -8), (30, 16), (0, 20), (-30, 16), (-50, -8), (-50, -46), (-34, -78))]
            self._shape(ink, corpo, la, line="#C9B9A6")
            for j in range(7):                 # bolinhas de lã na borda (fofura)
                q = T((-44 + j * 14.6, 16 - 4 * math.sin(j * 0.9)))
                ink.shape(ellipse_pts(q[0], q[1], 9, 7, 0, 10), fill=_rgba(la), line=0)
            gp = [T(p) for p in ((-30, -86), (30, -86), (36, -70), (-36, -70))]
            self._shape(ink, gp, gola, smooth=False)
            bp = [T(p) for p in ((-48, 2), (48, 2), (40, 20), (-40, 20))]
            self._shape(ink, bp, gola, smooth=False)
            for dx in (-14, 0, 14):            # trancinha do tricô
                self._line(ink, [T((dx - 5, -58)), T((dx, -48)), T((dx + 5, -58))], "#D9C7B0", w=LINE * 0.7)
                self._line(ink, [T((dx - 5, -36)), T((dx, -26)), T((dx + 5, -36))], "#D9C7B0", w=LINE * 0.7)
        if P.get("vestido", 0) > 0.5:          # Laurinha 41: VESTIDO FLORIDO da vovó (a abelha sem óculos pousa nele achando que é flor)
            pano, borda = "#B9A2F5", "#8F72E0"
            corpo = [T(p) for p in ((0, -86), (34, -80), (48, -50), (52, -14), (78, 34), (40, 44), (0, 46), (-40, 44), (-78, 34),
                                    (-52, -14), (-48, -50), (-34, -80))]
            self._shape(ink, corpo, pano, line=borda)
            for j, (dx, dy) in enumerate(((-24, -60), (20, -44), (-16, -20), (30, -6), (-44, 22), (0, 18), (44, 26), (-6, -70))):
                q = T((dx, dy))
                cor = ("#FF6FA8", "#FFD23F", "#FF8A5B")[j % 3]
                for a_ in range(5):            # florzinha de 5 pétalas
                    an = a_ * 2 * math.pi / 5 + j
                    ink.shape(ellipse_pts(q[0] + 8 * math.cos(an), q[1] + 8 * math.sin(an), 6.5, 6.5, 0, 10), fill=_rgba(cor), line=0)
                ink.dot(q[0], q[1], 4.5, _rgba("#FFF6D6"))
            gp = [T(p) for p in ((-28, -88), (28, -88), (34, -74), (-34, -74))]
            self._shape(ink, gp, "#FFFFFF", line=borda, smooth=False)
        if P.get("mochila", 0) > 0.5:          # alças por cima dos ombros
            for side in (-1, 1):
                self._line(ink, [T((side * 26 - f * s * 10, -76)), T((side * 30, -20))], "#3E7BD6" if not L.bow else "#F0509A", w=LINE * 1.6)
        mf = P.get("mochila_frente", 0.0)
        if mf > 0.02:                          # Laurinha 37: a MOCHILA NA FRENTE (igual à bolsa da dona Canguru)
            cor = "#3E7BD6" if not L.bow else "#8F6BFF"  # roxinha na Laurinha (a rosa sumia no corpo rosa)
            for side in (-1, 1):               # alças subindo pros ombros
                self._line(ink, [T((side * 30, -78)), T((side * 30 + f * 10, -40))], dark(cor, 0.85), w=LINE * 1.6)
            ox = f * 14 + f * 8 * math.sin(P.get("mochila_mexe", 0.0) * math.pi * 6)
            pts = [T(p) for p in ((ox - 54, -70), (ox + 54, -70), (ox + 60, 8), (ox - 60, 8))]
            self._shape(ink, pts, cor, smooth=False)
            bol = [T(p) for p in ((ox - 36, -30), (ox + 36, -30), (ox + 38, 0), (ox - 38, 0))]
            self._shape(ink, bol, dark(cor, 0.9), smooth=False)
            self._line(ink, [T((ox - 44, -50)), T((ox + 44, -50))], "#FFFFFF", w=LINE * 1.2)
        if L.extra.get("colar"):               # colar de bolinhas (mamãe)
            for j in range(7):
                a = math.pi * (0.15 + 0.7 * j / 6)
                q = T((math.cos(a) * 30, -76 + math.sin(a) * 16))
                ink.dot(q[0], q[1], 6.5, _rgba(L.extra["colar"]))
        self._head(ink, P, C, hv, ht)
        self._arm(ink, P, "n", T((lerp(-38 * f, -6 * f, s), -62)), f, behind=False)

    def _oculos_rosto(self, k: Ink, P, C, v, r, ht):
        """Laurinha 41: óculos NO ROSTO — `oculos_grau` (armação roxa, lente clarinha, do Luisinho) e `oculos_sol`
        (os óculos de sol da Laurinha: armação rosa, lente escura com brilho)."""
        for canal, aro, lente, alfa in (("oculos_grau", "#8E44AD", "#CFEFFF", 0.45), ("oculos_sol", "#F0509A", "#2B2540", 0.96)):
            if P.get(canal, 0) <= 0.5 or v.back:
                continue
            lentes = []
            for side in (-1, 1):
                e = _olho(v, C[0], r, side)
                if e:
                    x, c = e
                    q = rot((x, C[1] - 8), ht, C)
                    lentes.append(q)
                    k.shape(ellipse_pts(q[0], q[1], 38 * c, 34, 0, 20), fill=_rgba(lente, alfa),
                            brush=Brush(LINE * 1.3, 0.0, _rgba(aro), 0.0), dense=True, line=LINE * 1.3)
                    if canal == "oculos_sol":   # brilho na lente escura
                        k.shape(ellipse_pts(q[0] - 12 * c, q[1] - 12, 9 * c, 5, -0.6, 10), fill=_rgba("#FFFFFF", 0.8), line=0)
            if len(lentes) == 2:
                self._line(k, [(lentes[0][0] + 34, lentes[0][1] - 4), (lentes[1][0] - 34, lentes[1][1] - 4)], aro, w=LINE * 1.3)

    def _mochila(self, k: Ink, T, f, s):
        cor = "#3E7BD6" if not self.look.bow else "#F0509A"
        pts = [T(p) for p in ((-f * 30 - 58, -96), (-f * 30 + 58, -96), (-f * 30 + 62, -6), (-f * 30 - 62, -6))]
        self._shape(k, pts, cor, smooth=False)
        a, b = T((-f * 30 - 40, -46)), T((-f * 30 + 40, -46))
        self._line(k, [a, b], "#FFFFFF", w=LINE * 1.2)

    def _abdomen(self, k: Ink, T, f):
        """Barriguinha listrada atrás (gota inclinada para trás/baixo), listras chapadas recortadas."""
        L = self.look
        pts = [T(p) for p in ((-f * 8, -50), (-f * 56, -64), (-f * 106, -48), (-f * 130, -16), (-f * 114, 14), (-f * 66, 18), (-f * 16, 2))]
        P_ = k.shape(pts, fill=_rgba(L.belly_a), line=0)
        if L.extra.get("abdomen_liso"):
            if L.extra.get("pintas"):
                for j, (dx, dy) in enumerate(((-60, -30), (-96, -10), (-70, 4))):
                    q = T((f * dx, dy))
                    k.shape(ellipse_pts(q[0], q[1], 9, 9, 0, 12), fill=_rgba(L.extra["pintas"]), line=0)
            k.shape(P_, fill=None, brush=Brush(LINE, 0.0, _rgba(dark(L.belly_a)), 0.0), dense=True, line=LINE)
            return
        path = skia.Path()
        path.addPoly([skia.Point(*p) for p in P_], True)
        k.c.save()
        k.c.clipPath(path, doAntiAlias=True)
        for j in range(3):
            a, b = T((-f * (48 + j * 26), -90)), T((-f * (44 + j * 26), 40))
            self._line(k, [a, b], L.belly_b, w=14)
        k.c.restore()
        k.shape(P_, fill=None, brush=Brush(LINE, 0.0, _rgba(dark(L.belly_a)), 0.0), dense=True, line=LINE)

    def _wing(self, k: Ink, P, A, f, fly, far: bool, side: int = 1, s: float = 0.0):
        """Asa chapada branca semitransparente. Batida em 3 poses (sem borrão); parada no chão."""
        ph = P.get("wing_phase", 0.0)
        if fly > 0.5 or P.get("buzz", 0.0) > 0.5:       # voando ou "batendo as asinhas" no chão
            beat = (0.0, 0.45, 0.9)[int(ph * 3) % 3]          # 3 poses discretas
        else:
            beat = 0.25 + 0.04 * math.sin(ph * 2 * math.pi)
        # direção: de frente cada asa vai para o seu lado; de perfil, ambas para trás
        dirx = lerp(float(side), -f * (1.0 if far else 0.8), s)
        base = math.atan2(-1.0, dirx * 1.15)                   # ângulo para cima/fora
        for (Lw, Ww, extra) in ((150, 52, 0.0), (104, 36, 0.55)):
            a = base + (beat + extra) * (1 if math.cos(base) >= 0 else -1)
            cx, cy = A[0] + math.cos(a) * Lw * 0.5, A[1] + math.sin(a) * Lw * 0.5
            self._shape(k, ellipse_pts(cx, cy, Lw * 0.55, Ww, a, 18), "#FFFFFF", line="#9CC9EA", alpha=0.6 if far else 0.8)
            self._line(k, [A, (cx, cy), (A[0] + (cx - A[0]) * 1.7, A[1] + (cy - A[1]) * 1.7)], "#9CC9EA", w=LINE * 0.6)

    def _arm(self, k: Ink, P, which, S, f, behind):
        # braços ~30% mais longos que no 1º modelo: os gestos precisam passar da cabeça grande (análise da referência)
        T_ = (S[0] + P[f"hand_{which}_x"] * f * ARM_K, S[1] + P[f"hand_{which}_y"] * ARM_K)
        bend = P[f"hand_{which}_bend"]
        E, H = ik2(S, T_, ARM_A, ARM_B, (-f if bend >= 0 else f, 0.4))
        col = dark(self.look.body, 0.72 if behind else 0.8)
        self._line(k, [S, E, H], col, w=LIMB)
        d = (H[0] - E[0], H[1] - E[1])
        a0 = math.atan2(d[1], d[0])
        spread = (-0.7, 0.0, 0.7) if P[f"paw_{which}"] >= 2.5 else (-0.35, 0.0, 0.35)
        ln = 15 if P[f"paw_{which}"] >= 2.5 else 10
        item = P.get("holding", "") if which == "n" else P.get("holding_f", "")      # 19/11: a mão de trás também segura (baqueta)
        if item:                              # objeto na mão (desenhado sob os dedos)
            from .flat_props import draw_item
            draw_item(k, item, (H[0] + math.cos(a0) * 8, H[1] + math.sin(a0) * 8), f, a0)
        for a in spread:                      # mão = 3 dedos-traço
            self._line(k, [H, (H[0] + math.cos(a0 + a) * ln, H[1] + math.sin(a0 + a) * ln)], col, w=LIMB * 0.75)

    def _leg(self, k: Ink, P, which, Hp, f, s, fly, behind):
        L = self.look
        if fly > 0.5:
            dg = P.get("dangle", 0.0)
            F = (Hp[0] - f * (16 + 36 * dg) + (8 if which == "n" else -8), Hp[1] + 92 - 10 * dg)
        else:
            F = (Hp[0] + P[f"foot_{which}_x"] * f * 0.7, P[f"foot_{which}_y"] * 0.7)
        ankle = (F[0], F[1] - 20)
        K, A = ik2(Hp, ankle, 44, 44, (f, 0.0))
        self._line(k, [Hp, K, A], dark(L.body, 0.72 if behind else 0.8), w=LIMB)
        # tênis chapado: cabedal + sola em faixa + 2 traços de cadarço
        cx, cy = A[0] + f * 10, A[1] + 6
        rotf = P[f"foot_{which}_rot"] * f + (0.35 * f if fly > 0.5 else 0.0)
        shoe = L.shoe if not behind else dark(L.shoe, 0.9)
        pts = [rot(p, rotf, (cx, cy)) for p in ((cx - 26, cy + 12), (cx - 24, cy - 8), (cx + 2, cy - 16), (cx + 30, cy - 4), (cx + 34, cy + 12))]
        pts = [(cx + (x - cx) * f, y) for x, y in pts]
        self._shape(k, pts, shoe)
        sole = [rot(p, rotf, (cx, cy)) for p in ((cx - 28, cy + 10), (cx + 36, cy + 10), (cx + 36, cy + 18), (cx - 28, cy + 18))]
        sole = [(cx + (x - cx) * f, y) for x, y in sole]
        self._shape(k, sole, L.sole, smooth=False)
        for j in (0, 1):
            x = cx + f * (2 + j * 10)
            self._line(k, [(x - 4, cy - 10 + j * 2), (x + 5, cy - 4 + j * 2)], "#FFFFFF", w=LINE * 0.7)

    # ------------------------------------------------------------------ cabeça
    def _head(self, k: Ink, P, C, v: View, ht):
        L = self.look
        f, s = v.f, v.side
        r = 112
        line = dark(L.body)
        for side in (-1, 1):                 # antenas = traço + bolinha
            b = rot((C[0] + side * 34 + f * s * 10, C[1] - r * 0.88), ht, C)
            sway = P.get("hair_bounce", 0.0) * 0.5 + P["head_tilt"] * 0.7
            tip = (b[0] + side * 30 + sway * 26, b[1] - 82)
            if L.extra.get("antena_cotovelo"):  # formiga: antena dobrada em "cotovelo"
                mid = (b[0] + side * 8, b[1] - 54)
                tip = (b[0] + side * 44 + sway * 20, b[1] - 66)
                self._line(k, [b, mid, tip], line, w=LINE * 1.2)
            elif P.get("careta", 0) > 0.5:     # 27: antenas ARREPIADAS de azedo — retas para cima, em ziguezague
                tip = (b[0] + side * 22, b[1] - 112)
                zz = [b, (b[0] + side * 22, b[1] - 22), (b[0] - side * 6, b[1] - 44), (b[0] + side * 26, b[1] - 66),
                      (b[0] - side * 2, b[1] - 88), tip]
                for q0, q1 in zip(zz, zz[1:]):                 # segmentos retos: ziguezague de verdade (sem suavizar)
                    self._line(k, [q0, q1], line, w=LINE * 1.2)
            elif P.get("despenteado", 0) > 0.5:   # acordou despenteado: antena em zigue-zague, ponta caída
                tip = (b[0] + side * (44 if side > 0 else 12) + sway * 26, b[1] - (58 if side > 0 else 86))
                self._line(k, [b, (b[0] + side * 22, b[1] - 26), (b[0] - side * 6, b[1] - 50), tip], line, w=LINE * 1.2)
            else:
                self._line(k, [b, (b[0] + side * 6, b[1] - 46), tip], line, w=LINE * 1.2)
            self._shape(k, ellipse_pts(tip[0], tip[1], 17, 17, 0, 16), L.pom)
        if P.get("despenteado", 0) > 0.5 and not v.back:   # tufinhos arrepiados no topo
            for j, (dx, ang) in enumerate(((-22, -2.0), (0, -1.55), (22, -1.1))):
                q = rot((C[0] + dx + f * s * 8, C[1] - r * 0.9), ht, C)
                ln_ = 34 if j == 1 else 28
                self._line(k, [q, (q[0] + math.cos(ang) * ln_ * 0.55 + 6, q[1] + math.sin(ang) * ln_ * 0.55),
                               (q[0] + math.cos(ang) * ln_, q[1] + math.sin(ang) * ln_)], line, w=LINE * 1.2)
        elif L.curl and not v.back:            # topetinho em espiral (traço)
            base = rot((C[0] - 6 + f * s * 8, C[1] - r * 0.98), ht, C)
            pts = []
            for i in range(26):
                u = i / 25
                a = u * 3.4 * math.pi
                pts.append((base[0] + (4 + 13 * u) * math.cos(a), base[1] - 40 * u - (4 + 13 * u) * math.sin(a) * 0.45))
            self._line(k, pts, line, w=LINE * 1.3)
        if L.extra.get("coque"):             # coque da vovó (atrás do topo da cabeça)
            q = rot((C[0] + f * s * 10, C[1] - r * 0.98), ht, C)
            self._shape(k, ellipse_pts(q[0], q[1], 46, 40, 0, 24), L.extra["coque"])
            self._line(k, [(q[0] - 30, q[1] + 18), (q[0] + 30, q[1] + 18)], dark(L.extra["coque"]), w=LINE)
        if P.get("juba", 0) > 0.5 and not v.back:   # fantasia de leão (Carnaval da Turminha): juba atrás da cabeça
            for j in range(18):                     # juba fofa: bolotas sobrepostas em dois tons
                a = j * 2 * math.pi / 18
                rr = r * (1.16 if j % 2 else 1.04)
                q = rot((C[0] + math.cos(a) * rr, C[1] + math.sin(a) * rr * 0.96), ht, C)
                self._shape(k, ellipse_pts(q[0], q[1], r * 0.3, r * 0.3, 0, 16), "#C9772E" if j % 2 else "#A85A1E", line="#7A3E12")
            for side in (-1, 1):                    # orelhinhas de leão
                q = rot((C[0] + side * r * 0.62, C[1] - r * 0.86), ht, C)
                self._shape(k, ellipse_pts(q[0], q[1], r * 0.2, r * 0.2, 0, 14), "#C9772E", line="#7A3E12")
                self._shape(k, ellipse_pts(q[0], q[1], r * 0.1, r * 0.1, 0, 12), "#F2B27A")
        if P.get("tubarao", 0) > 0.5:          # fantasia de tubarão: barbatana em cima da cabeça
            self._shape(k, [rot(p_, ht, C) for p_ in ((C[0] - 40, C[1] - r * 0.8), (C[0] + 6, C[1] - r * 1.75),
                                                      (C[0] + 46, C[1] - r * 1.5), (C[0] + 52, C[1] - r * 0.78))], "#8FA3B8", line="#5E7186")
        self._shape(k, ellipse_pts(C[0], C[1], r, r * 0.94, ht, 32), L.body)
        if L.extra.get("cabelo"):            # franjinha grisalha (vovó)
            for j in range(5):
                q = rot((C[0] - 60 + j * 30 + f * s * 10, C[1] - r * 0.82), ht, C)
                self._shape(k, ellipse_pts(q[0], q[1], 22, 16, 0, 14), L.extra["cabelo"])
        if L.bow:
            self._bow(k, rot((C[0] - 52 * f + f * s * 30, C[1] - r * 0.8), ht, C))
        if P.get("capa", 0) > 0.5:           # capuz da capa de chuva amarela (Pingo de Chuva): cobre o alto da cabeça
            arco = [rot((C[0] + math.cos(a) * r * 1.07, C[1] - math.sin(a) * r * 1.03), ht, C)
                    for a in [math.pi * (0.04 + 0.92 * u / 16) for u in range(17)]]
            borda = [rot((C[0] + math.cos(a) * r * 0.96, C[1] - r * 0.30 - math.sin(a) * r * 0.42), ht, C)
                     for a in [math.pi * (0.96 - 0.92 * u / 16) for u in range(17)]]
            self._shape(k, arco + borda, "#FFD21F")
            self._line(k, borda, "#E0A800", w=LINE * 1.6)
        if P.get("folha_cabeca", 0) > 0.5:   # folha carregada na cabeça (Dança da Formiguinha)
            base = rot((C[0], C[1] - r * 0.95), ht, C)
            pts = [(base[0] - 150, base[1] - 10), (base[0] - 60, base[1] - 120), (base[0] + 90, base[1] - 150),
                   (base[0] + 170, base[1] - 60), (base[0] + 120, base[1] + 10), (base[0], base[1] + 18)]
            self._shape(k, pts, "#4CC35E")
            self._line(k, [(base[0] - 130, base[1] - 4), (base[0] + 150, base[1] - 70)], "#2E8B3E", w=LINE * 1.1)
            for u in (0.3, 0.55, 0.8):
                mx, my = base[0] - 130 + 280 * u, base[1] - 4 - 66 * u
                self._line(k, [(mx, my), (mx - 20, my - 50)], "#2E8B3E", w=LINE * 0.8)
                self._line(k, [(mx, my), (mx + 30, my + 22)], "#2E8B3E", w=LINE * 0.8)
        if P.get("chapeu", 0) > 0.5:         # chapéu de sol (Passeio na Lagoa): aba larga + copa + fita
            cor_c = "#F5D67A"
            aba = [rot((C[0] + dx * r, C[1] - r * 0.62 + dy * r), ht, C) for dx, dy in
                   ((-1.45, 0.06), (-1.1, -0.12), (0.0, -0.2), (1.1, -0.12), (1.45, 0.06), (1.0, 0.12), (0.0, 0.08), (-1.0, 0.12))]
            self._shape(k, aba, cor_c)
            copa = [rot((C[0] + dx * r, C[1] - r * 0.62 + dy * r), ht, C) for dx, dy in
                    ((-0.72, -0.08), (-0.6, -0.62), (0.0, -0.78), (0.6, -0.62), (0.72, -0.08))]
            self._shape(k, copa, cor_c)
            fita = [rot((C[0] + dx * r, C[1] - r * 0.62 + dy * r), ht, C) for dx, dy in
                    ((-0.71, -0.12), (0.71, -0.12), (0.68, -0.3), (-0.68, -0.3))]
            self._shape(k, fita, "#E9545D" if L.bow else "#3C8BF0", smooth=False)
        if P.get("touca", 0) > 0.5:          # touca de pijama (Conta Comigo: "Pijama!") com pompom caído
            base_l, base_r = rot((C[0] - r * 0.86, C[1] - r * 0.42), ht, C), rot((C[0] + r * 0.86, C[1] - r * 0.42), ht, C)
            ponta = rot((C[0] + f * r * 1.15, C[1] - r * 1.05), ht, C)
            topo = rot((C[0] + f * r * 0.1, C[1] - r * 1.25), ht, C)
            cor_t = "#7FA8FF" if not L.bow else "#B98CFF"
            self._shape(k, [base_l, topo, ponta, base_r], cor_t)
            self._shape(k, [(base_l[0], base_l[1] - 4), (base_r[0], base_r[1] - 4), (base_r[0], base_r[1] + 22),
                            (base_l[0], base_l[1] + 22)], "#FFFFFF", smooth=False)
            self._shape(k, ellipse_pts(ponta[0], ponta[1], 22, 22, 0, 14), "#FFFFFF")
        fr_ = P.get("frio", 0.0)
        if fr_ > 0.05:                       # Laurinha 40 "CONGELOU!": montinho de NEVE no alto da cabeça + gotinhas de gelo
            sc_ = min(1.0, fr_)
            neve = [rot((C[0] + dx * r * sc_, C[1] - r * 0.86 + dy * r * sc_), ht, C) for dx, dy in
                    ((-0.62, 0.1), (-0.55, -0.12), (-0.3, -0.26), (-0.05, -0.2), (0.18, -0.32), (0.45, -0.18), (0.62, 0.08),
                     (0.3, 0.16), (0.0, 0.1), (-0.3, 0.17))]
            self._shape(k, neve, "#FFFFFF", line="#8DB8E8")
            for dx in (-0.4, -0.05, 0.32):   # pinguinhos de gelo escorrendo da neve
                q0 = rot((C[0] + dx * r, C[1] - r * 0.74), ht, C)
                self._shape(k, [(q0[0] - 9 * sc_, q0[1]), (q0[0] + 9 * sc_, q0[1]), (q0[0], q0[1] + 30 * sc_)], "#CFEFFF",
                            line="#8DB8E8", smooth=False)
        if L.extra.get("flor"):              # florzinha no lugar do laço (mamãe)
            q = rot((C[0] - 56 * f + f * s * 30, C[1] - r * 0.78), ht, C)
            for j in range(5):
                a = j * 2 * math.pi / 5
                self._shape(k, ellipse_pts(q[0] + math.cos(a) * 17, q[1] + math.sin(a) * 17, 14, 14, 0, 12), L.extra["flor"])
            self._shape(k, ellipse_pts(q[0], q[1], 10, 10, 0, 12), "#FFE066")
        if v.back:
            return
        for side in (-1, 1):                 # bochechas chapadas, sem contorno
            x, c = v.sphere(C[0], r * 0.9, side * 0.72)
            if c > 0.25:
                q = rot((x, C[1] + 34), ht, C)
                bo = P.get("bochecha", 0.0)
                if bo > 0.02:                        # Laurinha 39: BOCHECHA ESTUFADA (cheia de ar) — bolota saindo do rosto
                    q = rot((x + side * 14 * bo, C[1] + 30), ht, C)
                    k.shape(ellipse_pts(q[0], q[1], (22 + 26 * bo) * c, 20 + 22 * bo, 0, 18), fill=_rgba(L.cheek, 0.95), line=0)
                    k.shape(ellipse_pts(q[0] - 8 * c, q[1] - 10, 7 * bo, 5 * bo, -0.5, 10), fill=_rgba("#FFFFFF", 0.7), line=0)
                else:
                    cor_b = L.cheek
                    if P.get("frio", 0.0) > 0.05:     # frio: a bochecha fica AZULADA
                        t_ = min(1.0, P["frio"])
                        c1, c2 = L.cheek.lstrip("#"), "8FC8FF"
                        cor_b = "#" + "".join(f"{round(int(c1[i:i + 2], 16) * (1 - t_) + int(c2[i:i + 2], 16) * t_):02X}" for i in (0, 2, 4))
                    k.shape(ellipse_pts(q[0], q[1], 22 * c, 20, 0, 16), fill=_rgba(cor_b, 0.85 * P.get("blush", 1.0)), line=0)
        for side in (-1, 1):
            e = _olho(v, C[0], r, side)
            if e:
                self._eye(k, P, rot((e[0], C[1] - 8), ht, C), e[1], side, f, s, line)
        if L.extra.get("oculos"):            # óculos redondos (vovó)
            eyes = []
            for side in (-1, 1):
                e = _olho(v, C[0], r, side)
                if e:
                    x, c = e
                    q = rot((x, C[1] - 8), ht, C)
                    eyes.append(q)
                    k.shape(ellipse_pts(q[0], q[1], 34 * c, 34, 0, 20), fill=None,
                            brush=Brush(LINE * 0.9, 0.0, _rgba("#534946"), 0.0), dense=True, line=LINE * 0.9)
            if len(eyes) == 2:
                self._line(k, [(eyes[0][0] + 30, eyes[0][1] - 4), (eyes[1][0] - 30, eyes[1][1] - 4)], "#534946", w=LINE * 0.9)
        a_m = max(-BOCA_MAX, min(BOCA_MAX, _rosto(v)[1]))          # boca anda junto com os olhos
        nx_ = C[0] + r * 0.72 * math.sin(a_m)              # boca sempre dentro da cabeça, inclusive de perfil
        self._oculos_rosto(k, P, C, v, r, ht)
        self._mouth(k, P, rot((nx_, C[1] + 52), ht, C), f, s, line)
        self._boca_fx(k, P, rot((nx_, C[1] + 52), ht, C), f)
        if L.extra.get("bigodao_grande") and not v.back:   # BIGODÃO do vovô Ciço (Laurinha 32): enrolado nas pontas, cobre a boca
            cor = L.extra["bigodao_grande"]
            for side in (-1, 1):
                q = rot((nx_ + side * 40, C[1] + 40), ht, C)
                self._shape(k, ellipse_pts(q[0], q[1], 52, 24, side * 0.28, 20), cor, line="#A9A9B8")
                pc = rot((nx_ + side * 90, C[1] + 24), ht, C)               # pontinha virada pra cima (enrolada)
                self._shape(k, ellipse_pts(pc[0], pc[1], 24, 11, -side * 0.95, 14), cor, line="#A9A9B8")
                self._line(k, [rot((nx_ + side * 20, C[1] + 44), ht, C), rot((nx_ + side * 62, C[1] + 38), ht, C)], "#C4C4D2", w=LINE * 0.7)
        elif L.extra.get("bigodao") and not v.back:   # bigodão do vovô (papai: menor e mais alto, a boca aparece)
            bw, bh, bdy = L.extra.get("bigodao_tam", (30, 14, 34))
            for side in (-1, 1):
                q = rot((nx_ + side * (bw - 4), C[1] + bdy), ht, C)
                self._shape(k, ellipse_pts(q[0], q[1], bw, bh, side * 0.35, 14), L.extra["bigodao"], line=L.extra.get("bigodao_linha", "#B8B8C8"))
        if P.get("nariz_vermelho", 0) > 0.05 and not v.back:   # Laurinha 41: o NARIZ VERMELHO do vovô ("vermelho que nem flor!") — por cima do bigode
            q = rot((nx_, C[1] + 16), ht, C)
            a_ = min(1.0, P["nariz_vermelho"])
            self._shape(k, ellipse_pts(q[0], q[1], 28, 24, 0, 18), "#F2414F", line="#B8202E", alpha=a_)
            k.shape(ellipse_pts(q[0] - 7, q[1] - 7, 6, 4.5, -0.5, 10), fill=_rgba("#FFFFFF", 0.85 * a_), line=0)
        if P.get("oculos_cabeca", 0) > 0.5 and not v.back:   # óculos EM CIMA da cabeça (Laurinha 29: "tava na cabeça dela!")
            lentes = []
            for side in (-1, 1):
                e = _olho(v, C[0], r, side)
                if e:
                    x, c = e
                    q = rot((x, C[1] - r * 0.9), ht, C)
                    lentes.append(q)
                    k.shape(ellipse_pts(q[0], q[1], 32 * c, 26, 0, 20), fill=_rgba("#CFEFFF", 0.9),
                            brush=Brush(LINE * 1.3, 0.0, _rgba("#8E44AD"), 0.0), dense=True, line=LINE * 1.3)
            if len(lentes) == 2:
                self._line(k, [(lentes[0][0] + 28, lentes[0][1]), (lentes[1][0] - 28, lentes[1][1])], "#8E44AD", w=LINE * 1.3)
        if P.get("coroa", 0) > 0.5 and not v.back:   # coroa (fantasia de princesa)
            base = [rot((C[0] + x, C[1] - r * 0.92 + y), ht, C) for x, y in ((-48, 6), (-48, -34), (-24, -12), (0, -46), (24, -12), (48, -34), (48, 6))]
            self._shape(k, base, "#FFD23F", line="#D9A520", smooth=False)
        if P.get("protetor", 0) > 0.05:       # protetor solar: risquinhos brancos nas bochechas e no nariz
            a_ = min(1.0, P["protetor"])
            for side in (-1, 1):
                x, c = v.sphere(C[0], r * 0.9, side * 0.72)
                if c > 0.25:
                    q_ = rot((x, C[1] + 30), ht, C)
                    for j in (-1, 1):
                        k.shape(ellipse_pts(q_[0] + j * 10 * c, q_[1] + j * 4, 13 * c, 5, 0.3, 12), fill=_rgba("#FFFFFF", 0.95 * a_), line=0)
        if P.get("tinta", 0) > 0.05:          # sujo de tinta (Cadê a Cor?: "misturei tudo… marrom!")
            self._tinta(k, P["tinta"], C, r, ht)
        if P.get("suor", 0) > 0.5:            # gotinhas de suor (chegou correndo)
            for dx, dy, sc in ((r * 0.95, -r * 0.55, 1.0), (r * 1.12, -r * 0.2, 0.75)):
                q = rot((C[0] + dx * f, C[1] + dy), ht, C)
                pts = [(q[0], q[1] - 18 * sc), (q[0] + 10 * sc, q[1]), (q[0], q[1] + 10 * sc), (q[0] - 10 * sc, q[1])]
                self._shape(k, pts, "#9CCBFA", line="#5A8FD6")
        if P.get("capacete", 0) > 0.5:        # capacete de astronauta: bolha de vidro + aro (Foguete pra Lua)
            k.shape(ellipse_pts(C[0], C[1] + 10, r * 1.28, r * 1.24, 0, 36), fill=_rgba("#CFE8FA", 0.28),
                    brush=Brush(LINE * 1.2, 0.0, _rgba("#9FB3C8"), 0.0), line=LINE * 1.2)
            self._line(k, [(C[0] - r * 0.7, C[1] - r * 0.75), (C[0] - r * 0.35, C[1] - r * 0.98)], "#FFFFFF", w=LINE * 1.6)
            # aro do capacete no pescoço: só a borda de trás (não cobre a boca nem os braços)
        if P.get("chocolate", 0) > 0.05:      # boca suja de CHOCOLATE (33 Brigadeiro: quem comeu foi o Luisinho)
            ch = min(1.0, P["chocolate"])
            for dx, dy, R_ in ((-30, 46, 13), (26, 50, 11), (-6, 60, 9), (40, 38, 7)):
                q = rot((nx_ + dx, C[1] + dy), ht, C)
                k.shape(ellipse_pts(q[0], q[1], R_ * ch, R_ * 0.8 * ch, 0.3, 14), fill=_rgba("#6B3A1E"), line=0)
        if P.get("melado", 0) > 0.05:        # Laurinha 40: MELADO de suco de picolé de morango (manchas + pingos escorrendo)
            self._melado(k, P["melado"], C, r, ht)
        if P.get("bigode", 0) > 0.5:          # bigodinho de leite
            m = rot((nx_, C[1] + 40), ht, C)
            pts = [(m[0] - 34, m[1] + 4), (m[0] - 20, m[1] - 8), (m[0], m[1] - 4), (m[0] + 20, m[1] - 8), (m[0] + 34, m[1] + 4),
                   (m[0] + 18, m[1] + 10), (m[0], m[1] + 6), (m[0] - 18, m[1] + 10)]
            self._shape(k, pts, "#FFFFFF", line="#C9D6E0")

    def _melado(self, k: Ink, t: float, C, r: float, ht: float):
        """Suco de morango na cabeça: manchas cor-de-rosa com pingos compridos escorrendo (nunca em cima dos olhos)."""
        for j, (dx, dy, R, gota) in enumerate(((-0.35, -0.8, 36, 0.0), (0.42, -0.72, 30, 0.0), (0.88, 0.05, 20, 46),
                                               (-0.86, 0.15, 22, 52), (0.05, -0.95, 22, 0.0), (-0.5, 0.7, 16, 30))):
            if t <= j * 0.12:
                continue
            sc = min(1.0, (t - j * 0.12) / 0.3)
            q = rot((C[0] + dx * r, C[1] + dy * r), ht, C)
            pts = [(q[0] + math.cos(a) * R * sc * (1 + 0.22 * math.sin(4 * a + j)),
                    q[1] + math.sin(a) * R * sc * (1 + 0.22 * math.sin(4 * a + j))) for a in (i * 2 * math.pi / 21 for i in range(21))]
            k.shape(pts, fill=_rgba("#F2577A", 0.92), line=0)
            k.shape(ellipse_pts(q[0] - R * 0.3 * sc, q[1] - R * 0.3 * sc, R * 0.22 * sc, R * 0.14 * sc, -0.5, 10),
                    fill=_rgba("#FFFFFF", 0.6), line=0)
            if gota:                          # o pingo escorrendo para baixo
                g = gota * sc
                k.shape([(q[0] - 7 * sc, q[1]), (q[0] + 7 * sc, q[1]), (q[0] + 6 * sc, q[1] + g),
                         (q[0], q[1] + g + 10 * sc), (q[0] - 6 * sc, q[1] + g)], fill=_rgba("#F2577A", 0.92), line=0)

    def _tinta(self, k: Ink, t: float, C, r: float, ht: float):
        """Manchas de tinta na cabeça (topo, lateral e queixo; nunca em cima dos olhos). t 0→1 = quanto sujou."""
        for j, (dx, dy, R, cor) in enumerate(((-0.45, -0.72, 34, "#8A5A36"), (0.5, -0.62, 26, "#8A5A36"),
                                              (0.86, 0.1, 22, "#2DBE5A"), (-0.82, 0.25, 24, "#8E44EF"),
                                              (-0.05, -0.9, 18, "#FF8A1F"))):
            if t <= j * 0.14:
                continue
            q = rot((C[0] + dx * r, C[1] + dy * r), ht, C)
            sc = min(1.0, (t - j * 0.14) / 0.3)
            pts = [(q[0] + math.cos(a) * R * sc * (1 + 0.28 * math.sin(5 * a + j)),
                    q[1] + math.sin(a) * R * sc * (1 + 0.28 * math.sin(5 * a + j))) for a in (i * 2 * math.pi / 21 for i in range(21))]
            k.shape(pts, fill=_rgba(cor), line=0)

    def _boca_fx(self, k: Ink, P, M, f):
        """Efeitos da escovação em volta da boca: espuma, bafinho (nuvenzinha verde), brilho 'tim-tim' e cuspe."""
        mx, my = M
        e = P.get("espuma", 0.0)
        if e > 0.05:                          # espuminha branca nos cantos da boca
            for j, (dx, dy, r) in enumerate(((-30, 4, 11), (-18, 14, 9), (24, 6, 12), (34, -6, 8), (6, 18, 10), (-40, -6, 7))):
                if e > j * 0.12:
                    self._shape(k, ellipse_pts(mx + dx, my + dy, r, r, 0, 12), "#FFFFFF", line="#B9D7EE", w=LINE * 0.7)
        b = P.get("bafinho", 0.0)
        if 0.02 < b < 0.98:                   # nuvenzinha verde que sai da boca, cresce e some
            a = 0.85 * min(1.0, (1 - b) * 3.0)
            cx, cy = mx + f * (50 + 120 * b), my - 10 - 70 * b
            sc = 0.6 + 0.8 * b
            for dx, dy, r in ((-26, 6, 24), (0, -10, 30), (26, 4, 24), (8, 14, 20)):
                k.shape(ellipse_pts(cx + dx * sc, cy + dy * sc, r * sc, r * sc, 0, 16), fill=_rgba("#A8E07A", a),
                        brush=Brush(LINE * 0.7, 0.0, _rgba("#6FB33F", a), 0.0), line=LINE * 0.7)
            for j in (-1, 0, 1):              # risquinhos de "cheirinho"
                x0 = cx + j * 24 * sc
                self._line(k, [(x0, cy - 40 * sc), (x0 + 6, cy - 52 * sc), (x0 - 4, cy - 64 * sc)], "#6FB33F", w=LINE * 0.8,
                           alpha=a)
        g = P.get("brilho", 0.0)
        if g > 0.05:                          # brilho "tim-tim" no sorriso: estrela de 4 pontas
            cx, cy, R = mx + f * 30, my - 6, 34 * g
            pts = []
            for j in range(8):
                ang = -math.pi / 2 + j * math.pi / 4
                rr = R if j % 2 == 0 else R * 0.28
                pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
            self._shape(k, pts, "#FFFFFF", line="#FFC21A", smooth=False)
        c = P.get("cuspe", 0.0)
        if 0.02 < c < 0.98:                   # cuspe de espuma indo para a pia
            for j, (dx, dy, r) in enumerate(((40, 30, 10), (60, 50, 8), (30, 60, 7))):
                q = (mx + f * (dx + 90 * c), my + dy + 140 * c * c)
                self._shape(k, ellipse_pts(q[0], q[1], r, r, 0, 12), "#FFFFFF", line="#B9D7EE", w=LINE * 0.7)

    def _bow(self, k: Ink, B):
        L = self.look
        for wing in (-1, 1):
            self._shape(k, [(B[0], B[1]), (B[0] + wing * 44, B[1] - 26), (B[0] + wing * 50, B[1] + 12), (B[0] + wing * 30, B[1] + 22)], L.bow)
        self._shape(k, ellipse_pts(B[0], B[1], 13, 12, 0, 12), L.bow)
        pts = [(B[0] + math.cos(-math.pi / 2 + j * math.pi / 5) * (11 if j % 2 == 0 else 5),
                B[1] + math.sin(-math.pi / 2 + j * math.pi / 5) * (11 if j % 2 == 0 else 5)) for j in range(10)]
        k.shape(pts, fill=_rgba("#FFFFFF"), smooth=False, line=0)

    def _eye(self, k: Ink, P, E, c, side, f, s, line):
        """Olho da bíblia: elipse branca com contorno + pupila-ponto preta; cílios em 3 tracinhos; sobrancelha-traço."""
        L = self.look
        ex, ey = E
        es = P["eye_scale"]
        rx, ry = 22 * c * es, 27 * es
        if P.get("careta", 0) > 0.5:          # 27: espremido de azedo "> <" (a ponta aponta para o nariz)
            pt = -side
            self._line(k, [(ex - pt * rx, ey - ry * 0.55), (ex + pt * rx * 0.7, ey + 2), (ex - pt * rx, ey + ry * 0.55)], PUPIL, w=LINE * 1.2)
        elif P.get("eyes_happy", 0) > 0.5:
            self._line(k, [(ex - rx, ey + 6), (ex, ey - ry * 0.5), (ex + rx, ey + 6)], PUPIL, w=LINE * 1.15)
        elif P["lid"] >= 0.85:                 # olho FECHADO (piscada, dormindo): curvinha para baixo, sem fresta branca
            self._line(k, [(ex - rx, ey + 4), (ex, ey + ry * 0.42), (ex + rx, ey + 4)], PUPIL, w=LINE * 1.15)
            if L.lashes:                        # cílios caídos no canto de fora
                fora = -1 if side < 0 else 1
                for d in (0.0, 0.45):
                    p0 = (ex + fora * rx * (1 - d * 0.6), ey + 4 + d * ry * 0.22)
                    self._line(k, [p0, (p0[0] + fora * 11, p0[1] + 9)], PUPIL, w=LINE * 0.75)
        else:
            lid = P["lid"]
            fora = -1 if side < 0 else 1                 # canto de fora do olho
            self._shape(k, ellipse_pts(ex, ey, rx, ry, 0, 18), "#FFFFFF", line=line)
            est = ESTILO_PALPEBRA
            top = ey - ry + 2 * ry * lid
            w = rx * math.sqrt(max(0.0, 1 - ((top - ey) / ry) ** 2))
            sag = 5.0 * min(1.0, lid * 2.2) if est == "curva" else 0.0
            if lid < 0.8:                                # pupila POR BAIXO da pálpebra (recortada no olho)
                lx = (P["look_x"] * f * 0.5 + 0.2 * f * s) * rx        # 20/11: pupila acompanha mais o olhar (as duas juntas)
                ly = P["look_y"] * 0.42 * ry
                pr = 7.5 * P["pupil"] ** 0.5 * es ** 0.3
                py = ey + ly + 3
                if lid > 0.05 and est == "reta":
                    pr *= 1.15
                    py = max(py, top + pr + 1.5)         # pupila inteira, encostada logo abaixo da pálpebra
                elif lid > 0.05 and est == "classico":
                    py = max(py, top + pr * 0.5)         # a pupila desce com a pálpebra (sempre aparece metade)
                elif lid > 0.05 and est == "meia_lua":
                    pr *= 1.35
                    py = top + pr * 0.35                 # pupila meio escondida pela pálpebra (olhar desconfiado)
                k.c.save()
                pth = skia.Path()
                pth.addOval(skia.Rect(ex - rx, ey - ry, ex + rx, ey + ry))
                k.c.clipPath(pth, doAntiAlias=True)
                k.dot(ex + lx, py, pr, PUPIL)
                k.c.restore()
            if lid > 0.05 and est == "classico":
                # 24/11 (usuário): o olho de sempre, mas SEM a faixa branca entre o traço e a pálpebra (o preenchimento
                # com pincel encolhia e deixava um vão) e sem o traço passar da borda do olho. Pálpebra pintada direto no
                # canvas (sem encolher), descendo 3 px por baixo do traço; o contorno de cima do olho continua.
                k.c.save()
                pth = skia.Path()
                ins = LINE * 0.45                                          # por dentro do contorno (que fica liso)
                pth.addOval(skia.Rect(ex - rx + ins, ey - ry + ins, ex + rx - ins, ey + ry - ins))
                k.c.clipPath(pth, doAntiAlias=True)
                k.c.drawRect(skia.Rect(ex - rx - 2, ey - ry - 2, ex + rx + 2, top + 3),
                             skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*_rgba(L.body))))
                k.c.restore()
                self._line(k, [(ex - w, top), (ex + w, top)], line, w=LINE)
            elif lid > 0.05:
                # 24/11 (usuário: "melhorar o olho quando está meio fechado"): a pálpebra cobre o contorno de cima do
                # olho, a borda respeita a largura do olho naquela altura, e os cílios nascem NA BORDA da pálpebra.
                borda = [(ex + u * (w + 1), top + sag * (1 - u * u)) for u in [i / 8 - 1 for i in range(17)]]
                k.c.save()
                pth = skia.Path()
                pth.addOval(skia.Rect(ex - rx - 4, ey - ry - 4, ex + rx + 4, ey + ry + 4))
                k.c.clipPath(pth, doAntiAlias=True)
                k.shape([(ex - rx - 6, ey - ry - 8), (ex + rx + 6, ey - ry - 8), (ex + rx + 6, top)] + borda[::-1] + [(ex - rx - 6, top)],
                        fill=_rgba(L.body), smooth=False, line=0)
                k.c.restore()
                if est == "meia_lua":                    # delineado escuro, com a pontinha de fora levantada
                    ext = [(ex - fora * (w + 2), top), (ex + fora * (w + 3), top), (ex + fora * (w + 10), top - 6)]
                    self._line(k, ext, PUPIL, w=LINE * 1.35)
                elif est == "reta":
                    self._line(k, [(ex - w - 1, top), (ex + w + 1, top)], PUPIL, w=LINE * 1.1)
                else:
                    self._line(k, borda, line, w=LINE * 1.05)
            if L.lashes:
                if lid > 0.05 and est != "classico":     # cílios na borda da pálpebra, no canto de fora
                    for j, (t, a) in enumerate(((0.3, 0.12), (0.62, 0.5), (0.92, 0.95))):   # espalhados na metade de fora
                        u = fora * t
                        p0 = (ex + u * (w + 1), top + sag * (1 - u * u))
                        n = 11 + 2 * j
                        p1 = (p0[0] + fora * math.sin(a) * n, p0[1] - math.cos(a) * n)
                        self._line(k, [p0, p1], PUPIL, w=LINE * 0.75)
                else:
                    for j, a in enumerate((-2.2, -1.75, -1.3) if side < 0 else (-0.95, -1.4, -1.85)):
                        p0 = (ex + math.cos(a) * rx, ey + math.sin(a) * ry)
                        p1 = (ex + math.cos(a) * (rx + 13), ey + math.sin(a) * (ry + 13))
                        self._line(k, [p0, p1], PUPIL, w=LINE * 0.75)
        b = P["brow_l"] if side < 0 else P["brow_r"]
        if L.extra.get("sobrancelhona"):            # sobrancelhas GROSSAS do vovô Ciço: cara de bravo (abaixa por dentro),
            alegre = max(0.0, min(1.0, P["brow_y"] * 1.6))   # que some quando ele sorri (brow_y alto = alegre)
            ang = (0.42 + 0.25 * max(0.0, b)) * (1 - alegre) * (1 if side < 0 else -1)   # ponta de dentro ABAIXA
            bx, by_ = ex, ey - ry - 20 - P["brow_y"] * 10
            for dx, dy, rr in ((-10, 2, 1.0), (10, -3, 0.9)):                         # dois tufos: sobrancelha cheia
                k.shape(ellipse_pts(bx + dx * c * math.cos(ang), by_ + dy + dx * math.sin(ang), 24 * c * rr, 15 * rr, ang, 18),
                        fill=_rgba(L.extra["sobrancelhona"]), brush=Brush(LINE * 0.8, 0.0, _rgba("#A9A9B8"), 0.0), dense=True, line=LINE * 0.8)
        elif abs(b) > 0.15 or P["brow_y"] > 0.5 or L.extra.get("sobrancelha"):
            by = ey - ry - 14 - P["brow_y"] * 8
            inner = 1 if side < 0 else -1
            y_in, y_out = by + b * 10, by - b * 4
            xa, xb = ex - 16 * c, ex + 16 * c
            pts = [(xa, y_in if inner < 0 else y_out), (xb, y_in if inner > 0 else y_out)]
            self._line(k, pts, line if not L.extra.get("sobrancelha") else "#3A2A40", w=LINE * 1.1)

    def _mouth(self, k: Ink, P, M, f, s, line):
        """Boca de traço (fechada) ou forma escura com língua (aberta). 9 visemas + sorriso."""
        shapes = {"X": (1.0, 0), "A": (0.8, 0), "B": (1.0, 8), "C": (1.05, 18), "D": (1.15, 30), "E": (0.75, 22),
                  "F": (0.5, 10), "G": (0.95, 6), "H": (1.0, 20)}
        lg = max(0.0, min(1.0, P.get("lingua", 0.0)))
        if lg > 0.04:                                  # Laurinha 36: MOSTRA A LÍNGUA (boquinha aberta + língua rosa para fora)
            cx, cy = M
            w = 22 * (1 - 0.3 * s)
            P_ = k.shape([(cx - w, cy - 5), (cx + w, cy - 5), (cx + w * 0.55, cy + 9), (cx - w * 0.55, cy + 9)],
                         fill=_rgba("#5C1E2E"), line=0)
            k.shape(P_, fill=None, brush=Brush(LINE, 0.0, _rgba(line), 0.0), dense=True, line=LINE)
            ty = cy + 4 + 18 * lg
            Tg = k.shape(ellipse_pts(cx, ty, 15, 10 + 14 * lg, 0, 16), fill=_rgba("#F27A8E"), line=0)
            k.shape(Tg, fill=None, brush=Brush(LINE * 0.8, 0.0, _rgba(line), 0.0), dense=True, line=LINE * 0.8)
            self._line(k, [(cx, ty - 4), (cx, ty + 8 * lg)], "#D4536B", w=LINE * 0.7)
            return
        o = max(0.0, min(1.0, P.get("boca_o", 0.0)))
        if o > 0.04:                                   # boca redonda em "O" (espanto, "círculo!"): oval escuro com língua
            cx, cy = M
            rx, ry = 12 + 16 * o, 12 + 26 * o
            oc = (cx, cy + ry * 0.55)
            P_ = k.shape(ellipse_pts(oc[0], oc[1], rx, ry, 0, 24), fill=_rgba("#5C1E2E"), line=0)
            pth = skia.Path()
            pth.addPoly([skia.Point(*q) for q in P_], True)
            k.c.save()
            k.c.clipPath(pth, doAntiAlias=True)
            k.shape(ellipse_pts(oc[0], oc[1] + ry * 0.75, rx * 0.75, ry * 0.45, 0, 12), fill=_rgba("#F27A8E"), line=0)
            k.c.restore()
            k.shape(P_, fill=None, brush=Brush(LINE, 0.0, _rgba(line), 0.0), dense=True, line=LINE)
            return
        if P.get("careta", 0) > 0.5:                     # 27: boca torta de azedo (zigue-zague inclinado)
            cx, cy = M
            w = 30 * (1 - 0.3 * s)
            pts = [(cx - w + 2 * w * i / 6, cy + (7 if i % 2 else -7) + (i - 3) * 2.5) for i in range(7)]
            self._line(k, pts, line, w=LINE * 1.2)
            return
        wk, op = shapes.get(P["mouth"], shapes["X"])
        op += P["jaw"] * 26
        sm = P["smile"]
        w = 26 * wk * (1 - 0.3 * s)
        cx, cy = M
        if op < 3:
            pts = [(cx - w, cy - sm * 8), (cx, cy + sm * 8), (cx + w, cy - sm * 8)]
            if s > 0.6:
                pts = pts[1:] if f > 0 else pts[:-1]
            self._line(k, pts, line, w=LINE * 1.15)
            return
        pts = [(cx - w, cy - sm * 6), (cx - w * 0.5, cy - 2), (cx + w * 0.5, cy - 2), (cx + w, cy - sm * 6),
               (cx + w * 0.6, cy + op * 0.8), (cx, cy + op), (cx - w * 0.6, cy + op * 0.8)]
        P_ = k.shape(pts, fill=_rgba("#5C1E2E"), line=0)
        pth = skia.Path()
        pth.addPoly([skia.Point(*p) for p in P_], True)
        k.c.save()
        k.c.clipPath(pth, doAntiAlias=True)
        k.shape(ellipse_pts(cx, cy + op * 0.95, w * 0.6, op * 0.42 + 4, 0, 12), fill=_rgba("#F27A8E"), line=0)
        k.c.restore()
        k.shape(P_, fill=None, brush=Brush(LINE, 0.0, _rgba(line), 0.0), dense=True, line=LINE)


def _poses():
    from .base import expression
    return [("andando", {"turn": 0.8, **expression("happy"), "foot_n_x": 50, "foot_f_x": -40, "foot_f_y": -20,
                         "hand_n_x": -70, "hand_f_x": 70}),
            ("acenando", {"turn": 0.15, **expression("happy"), "mouth": "C", "hand_f_x": 110, "hand_f_y": -90,
                          "paw_f": 3, "hand_f_bend": -0.5}),
            ("voando", {"turn": 0.35, **expression("joy"), "mouth": "D", "fly": 1, "wing_phase": 0.4,
                        "hand_n_x": -110, "hand_n_y": -40, "paw_n": 3, "hand_f_x": 110, "hand_f_y": -40, "paw_f": 3})]


FlatMuri.reference_poses = lambda self: _poses()

LAURINHA = FlatLook(body="#F7A8D8", belly_a="#FFE066", belly_b="#F27AB8", shoe="#F0509A", sole="#FFD23F",
                    pom="#F0509A", cheek="#FF7FBF", lashes=True, bow="#FFD23F")
LUISINHO = FlatLook(body="#7CC2F2", belly_a="#FFE066", belly_b="#3E7BD6", shoe="#3E7BD6", sole="#FFA53E",
                    pom="#3E7BD6", cheek="#FF9AAE", curl=True, extra={"sobrancelha": True})
# família: mamãe e vovó muriçoca (mesmo modelo; acessórios próprios)
MAMAE = FlatLook(body="#C9A6F2", belly_a="#FFE066", belly_b="#9B6BD9", shoe="#9B6BD9", sole="#FFD23F",
                 pom="#9B6BD9", cheek="#FF8FC4", lashes=True, extra={"colar": "#FFFFFF", "flor": "#FF7FBF"})
VOVO = FlatLook(body="#8FD9C4", belly_a="#FFE066", belly_b="#3FA98C", shoe="#E9545D", sole="#FFFFFF",
                pom="#3FA98C", cheek="#FF9AAE", lashes=True, extra={"oculos": True, "coque": "#E4E4EE", "cabelo": "#E4E4EE"})
VOVOZINHO = FlatLook(body="#9CC3E6", belly_a="#FFE066", belly_b="#4F7FB0", shoe="#4F7FB0", sole="#FFFFFF",
                     pom="#4F7FB0", cheek="#FF9AAE", extra={"oculos": True, "bigodao": "#E4E4EE", "cabelo": "#E4E4EE"})
# papai (Laurinha 42, aprovado pelo usuário 11/12 — opção A): verde, topete do Luisinho e bigode castanho pequeno e alto
# (a boca aparece); adulto = 1,3× (canal.json tamanho_personagens)
PAPAI = FlatLook(body="#9BD46E", belly_a="#FFE066", belly_b="#4E9E3A", shoe="#4E9E3A", sole="#FFD23F",
                 pom="#4E9E3A", cheek="#FF9AAE", curl=True,
                 extra={"sobrancelha": True, "bigodao": "#8A5A34", "bigodao_linha": "#6A4222", "bigodao_tam": (24, 11, 20)})
# vovô Ciço (Laurinha 32, usuário 23/11): o mesmo vovô do canal com BIGODÃO enrolado e sobrancelhas grossas — cara de
# bravo, mas é um amor (sorrindo, as sobrancelhas sobem)
VOVO_CICO = FlatLook(body="#9CC3E6", belly_a="#FFE066", belly_b="#4F7FB0", shoe="#4F7FB0", sole="#FFFFFF",
                     pom="#4F7FB0", cheek="#FF9AAE", extra={"oculos": True, "bigodao_grande": "#F2F2F7", "sobrancelhona": "#F2F2F7",
                                                            "cabelo": "#E4E4EE"})
# amigas da turma (música 02): mesmo modelo, detalhes próprios
JOANINHA = FlatLook(body="#F2545B", belly_a="#F2545B", belly_b="#2B2B33", shoe="#2B2B33", sole="#FFD23F",
                    pom="#2B2B33", cheek="#FF9AAE", lashes=True, extra={"pintas": "#2B2B33", "abdomen_liso": True})
FORMIGA_MAE = FlatLook(body="#B86A3A", belly_a="#8E4C26", belly_b="#8E4C26", shoe="#E9545D", sole="#FFE066",
                       pom="#8E4C26", cheek="#FF8FA0", lashes=True,
                       extra={"asas": False, "abdomen_liso": True, "patas_meio": True, "antena_cotovelo": True, "flor": "#FFD23F"})
FORMIGUINHA = FlatLook(body="#E08A4F", belly_a="#B9652E", belly_b="#B9652E", shoe="#9B6BD9", sole="#FFE066",
                       pom="#B9652E", cheek="#FF8FA0", lashes=True,
                       extra={"asas": False, "abdomen_liso": True, "patas_meio": True, "antena_cotovelo": True})

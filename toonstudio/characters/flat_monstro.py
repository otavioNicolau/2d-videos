"""Monstrinhos do canal "Fofolucos" (2º canal, 20/11/2026) — estilo próprio do canal (canais/fofolucos/BIBLIA_VISUAL.md):
- chapado SEM CONTORNO (formas de cor pura; separação por tons do mesmo corpo);
- CABEÇÃO (≈ 55 % da altura) e corpinho curto; braços e pernas grossinhos com mão de luva redonda e pé redondo;
- olho de bolinha preta com brilho branco (o Bilu tem UM olhão; o Teco, três olhinhos); boca simples escura com língua;
- cores saturadas; bochecha rosada suave.
Mesmo ESQUELETO DE POSES da turma (FlatMuri): todas as danças, ações, expressões e visemas funcionam igual.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from ..drawing.ink import Ink, ellipse_pts
from .base import View, lerp, rot
from .flat_muri import ARM_A, ARM_B, ARM_K, FlatMuri, _olho, _rgba, _rosto, dark
from .kit import ik2

ESCURO = "#2A1630"          # olho, boca fechada, sobrancelha (nunca preto puro de contorno: não há contorno)
BRILHO = "#FFFFFF"
FOFO_REFLEXO = "#6A4C9C"     # carinha fofinho: reflexo lilás no fundo do olho (olho "brilhando")
LIMB_M = 26.0               # braço/perna grossinhos
R_CAB = 132.0               # raio da cabeça


@dataclass
class MonstroLook:
    body: str                  # corpo e cabeça
    belly: str                 # barriguinha (mancha clara)
    feet: str                  # pés
    cheek: str = "#FF8FB8"
    olhos: int = 2             # 1 = olhão (Bilu); 2 = olhinhos (Teco)
    chifres: str = ""          # cor dos chifrinhos (Bilu)
    antenas: str = ""          # cor das bolinhas das antenas (Teco)
    pelo: bool = False         # tufinhos de pelo no alto da cabeça (Bilu)
    presas: bool = False       # dois dentinhos de baixo (Bilu)
    dente: bool = False        # um dentinho de cima (Teco)
    extra: dict = field(default_factory=dict)


class FlatMonstro(FlatMuri):
    flies = False

    def __init__(self, cid: str, name: str, look: MonstroLook):
        super().__init__(cid, name, look)          # mesmos canais de pose (ver FlatMuri.defaults)

    # sem contorno: só preenchimento
    def _shape(self, k: Ink, pts, fill: str, line: str | None = None, alpha: float = 1.0, w: float = 0.0, smooth=True):
        return k.shape(pts, fill=_rgba(fill, alpha), line=0, smooth=smooth)

    def _blob(self, k: Ink, x, y, rx, ry, cor, ang=0.0, alpha=1.0):
        return k.shape(ellipse_pts(x, y, rx, ry, ang, 28), fill=_rgba(cor, alpha), line=0)

    PIJAMA = "#2E2B55"                                       # Fofolucos 14: pijama azul-noite com OSSINHOS brancos
    PIJAMA_LISTRA = ("#7FB2FF", "#EAF3FF")                  # Fofolucos 17: pijama azul-céu de listras (contrasta com o laranja do Zuzu)

    def _osso(self, k: Ink, a, b, P, w=9.0):
        """um ossinho branco de a até b (pontas arredondadas em dupla, como osso de desenho); brilha no escuro (`brilho_osso`)."""
        ox = P.get("ossinhos", 0.0)
        if ox < 0.5:
            return
        enc = 0.18
        p0 = (a[0] + (b[0] - a[0]) * enc, a[1] + (b[1] - a[1]) * enc)
        p1 = (a[0] + (b[0] - a[0]) * (1 - enc), a[1] + (b[1] - a[1]) * (1 - enc))
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        n = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / n * w * 0.62, dx / n * w * 0.62
        gl = P.get("brilho_osso", 0.0)
        if gl > 0.01:
            self._line(k, [p0, p1], "#BFFFD6", w=w * 1.9, alpha=0.45 * gl)
            for q in (p0, p1):
                self._blob(k, q[0], q[1], w * 1.3, w * 1.3, "#BFFFD6", alpha=0.4 * gl)
        self._line(k, [p0, p1], "#F6F7EE", w=w)
        for q in (p0, p1):
            for sd in (-1, 1):
                self._blob(k, q[0] + nx * sd, q[1] + ny * sd, w * 0.72, w * 0.72, "#F6F7EE")

    # ------------------------------------------------------------------ corpo
    def draw(self, ink: Ink, P: dict) -> None:
        L = self.look
        v = View(P["turn"], P["back"])
        f, s = v.f, v.side
        sq = P["squash"]
        # perna curta: o agachar desce menos e o corpo inclina menos (senão o monstrinho senta no chão)
        hip = (P["body_x"] * f, -78 + P["body_y"] * 0.5)
        ang = max(-0.28, min(0.28, P["lean"])) * f

        def T(p):
            return rot((hip[0] + p[0] * sq ** -0.5, hip[1] + p[1] * sq), ang, hip)

        ink.shape(ellipse_pts(hip[0] * 0.3, -4, 92, 13, 0, 16), fill=(0, 0, 0, 0.13), line=0)     # sombra chapada
        C = T((f * s * 10 + P["head_dx"] * f, -192 + P["head_dy"]))
        hv = View(max(-1, min(1, P["turn"] + P["head_turn"])), P["back"])
        ht = ang * 0.5 + P["head_tilt"] * f

        if L.extra.get("cauda"):                                # rabinho com POMPOM na ponta (20/11: nada de ponta de flecha — não lembrar diabinho)
            fase = P.get("hair_bounce", 0.0) * 0.6 + P["body_x"] * 0.01
            b0 = T((-f * 30, -6))
            pts = [b0, T((-f * 80, 4)), T((-f * 112, -26 + 10 * fase)), T((-f * 120, -58 + 10 * fase))]
            self._line(ink, pts, dark(L.body, 0.85), w=16)
            tip = pts[-1]
            for dx, dy, rr in ((-9, 4, 13), (9, 4, 13), (0, -9, 14), (0, 3, 15)):        # pompom peludinho
                self._blob(ink, tip[0] + dx, tip[1] + dy, rr, rr, L.extra["cauda"])
        frente = P.get("maos_frente", 0.0) >= 0.5 or P.get("lencol", 0.0) >= 0.98   # Fofolucos 16: as DUAS mãos na frente (esconde o rostinho; mangas do lençol)
        if not frente:
            self._arm(ink, P, "f", T((lerp(42 * f, 10 * f, s), -64)), f, behind=True)
        self._leg(ink, P, "f", T((lerp(22 * f, 8 * f, s), -4)), f, s, 0.0, behind=True)
        self._leg(ink, P, "n", T((lerp(-22 * f, -6 * f, s), -2)), f, s, 0.0, behind=False)
        # corpinho (gota arredondada) + barriguinha clara
        corpo = [T(p) for p in ((0, -86), (34, -82), (52, -54), (56, -18), (44, 8), (0, 16), (-44, 8), (-56, -18), (-52, -54), (-34, -82))]
        self._shape(ink, corpo, L.body)
        if not v.back:
            bx = T((f * s * 14, -30))
            self._blob(ink, bx[0], bx[1], 34 * (1 - 0.35 * s), 36, L.belly, ang)
        if L.extra.get("manchas"):                              # manchas de monstro no corpinho
            for dx, dy, r in ((-40, -60, 9), (44, -40, 11), (-46, -10, 7)):
                q = T((dx * (1 - 0.4 * s), dy))
                self._blob(ink, q[0], q[1], r, r, L.extra["manchas"])
        if P.get("ossinhos", 0.0) >= 0.5:                      # Fofolucos 14: PIJAMA DE OSSINHOS (brilha no escuro)
            self._shape(ink, corpo, self.PIJAMA)
            if not v.back:
                self._osso(ink, T((f * s * 8, -82)), T((f * s * 8, 10)), P, w=12)          # coluninha
                for dy, lg in ((-64, 40), (-44, 44), (-24, 40)):                        # costelinhas
                    c0 = T((f * s * 8, dy))
                    for sd in (-1, 1):
                        self._osso(ink, c0, T((f * s * 8 + sd * lg * (1 - 0.35 * s), dy + 10)), P, w=10)
                self._osso(ink, T((f * s * 8 - 26, 0)), T((f * s * 8 + 26, 0)), P, w=10)     # bacia
        pj = P.get("pijama", 0.0) >= 0.5
        if pj:                                                  # Fofolucos 17: PIJAMA azul-céu de listras brancas
            self._shape(ink, corpo, self.PIJAMA_LISTRA[0])
            for dy, hw in ((-70, 40), (-50, 52), (-30, 56), (-10, 52)):
                self._line(ink, [T((-hw * 0.96, dy)), T((hw * 0.96, dy))], self.PIJAMA_LISTRA[1], w=7)
            if not v.back:
                for dy in (-62, -40, -18):                        # botõezinhos
                    q = T((f * s * 10, dy + 9))
                    self._blob(ink, q[0], q[1], 5, 5, "#FFD23F")
        est = P.get("estufa", 0.0)
        if est > 0.01 and L.extra.get("pelagem"):          # Fofolucos 10: o pelo SECA e ESTUFA — vira uma nuvem fofa redondinha
            cc = T((0, -122))
            rb = 70 + 140 * est
            n = 26
            pts = []
            for j in range(n * 2):
                a_ = math.pi * 2 * j / (n * 2)
                rr = rb * (1.08 if j % 2 == 0 else 0.94)
                pts.append((cc[0] + math.cos(a_) * rr, cc[1] + math.sin(a_) * rr * 0.92))
            self._shape(ink, pts, L.extra["pelagem"], smooth=False)
            self._blob(ink, cc[0] - rb * 0.25, cc[1] - rb * 0.3, rb * 0.35, rb * 0.22, "#FFFFFF", alpha=0.25 * est)
        if P.get("cozinheiro", 0.0) >= 0.5 and not v.back:     # Fofolucos 15: AVENTAL de cozinheiro (antes da cabeça)
            av = [T(p) for p in ((-40, -70), (40, -70), (46, 4), (-46, 4))]
            self._shape(ink, av, "#FFFFFF", smooth=False)
            bq = T((f * s * 6, -24))
            self._blob(ink, bq[0], bq[1], 16, 12, "#FF6B6B")                      # bolsinho vermelho
        self._barra_lencol = (T((-92, 44)), T((92, 44)))          # Fofolucos 16: a barra do lençol, acima dos pés
        self._head(ink, P, C, hv, ht)
        if P.get("cozinheiro", 0.0) >= 0.5:                      # CHAPÉU de cozinheiro (por cima, no alto da cabeça)
            topo = rot((C[0], C[1] - R_CAB * 0.82), ht, C)
            faixa = [rot((C[0] + x, C[1] - R_CAB * 0.82 + y), ht, C) for x, y in ((-70, 0), (70, 0), (66, -40), (-66, -40))]
            self._shape(ink, faixa, "#F2F2F2", smooth=False)
            for dx, dy, rr in ((-50, -80, 48), (0, -100, 56), (50, -80, 48), (-25, -125, 40), (25, -125, 40)):
                q = rot((C[0] + dx, C[1] - R_CAB * 0.82 + dy), ht, C)
                self._blob(ink, q[0], q[1], rr, rr * 0.9, "#FFFFFF")
        lam = P.get("lama", 0.0)
        if lam > 0.01:                                      # Fofolucos 10: manchas de LAMA (somem com o banho)
            for dx, dy, rx, ry in ((-30, -40, 22, 16), (36, -66, 16, 12), (14, -8, 18, 12), (-44, -78, 12, 9)):
                q = T((dx, dy))
                self._blob(ink, q[0], q[1], rx, ry, "#7A4E2D", alpha=0.9 * lam)
            for ax, ay, rr in ((-0.5, -0.35, 20), (0.45, 0.25, 16), (0.1, -0.6, 13), (-0.25, 0.45, 11)):
                q = rot((C[0] + ax * R_CAB, C[1] + ay * R_CAB), ht, C)
                self._blob(ink, q[0], q[1], rr, rr * 0.8, "#7A4E2D", alpha=0.9 * lam)
        gm = P.get("gosma", 0.0)
        if gm > 0.01:                                       # Fofolucos 13: a GOSMA grudada (verde-água escorrendo)
            for dx, dy, rx, ry in ((-34, -50, 26, 18), (30, -70, 20, 14), (10, -14, 24, 14), (-46, -86, 14, 10), (44, -30, 16, 12)):
                q = T((dx, dy))
                self._blob(ink, q[0], q[1], rx, ry, "#3DDBC6", alpha=0.92 * gm)
                self._blob(ink, q[0], q[1] + ry * 0.9, rx * 0.35, ry * 0.8, "#3DDBC6", alpha=0.92 * gm)   # pingo escorrendo
            for ax, ay, rr in ((-0.55, -0.45, 26), (0.5, -0.1, 20), (0.05, -0.75, 18), (-0.2, 0.35, 14)):
                q = rot((C[0] + ax * R_CAB, C[1] + ay * R_CAB), ht, C)
                self._blob(ink, q[0], q[1], rr, rr * 0.8, "#3DDBC6", alpha=0.92 * gm)
                self._blob(ink, q[0] - rr * 0.3, q[1] - rr * 0.3, rr * 0.3, rr * 0.22, "#FFFFFF", alpha=0.5 * gm)
        mu = P.get("mumia", 0.0)
        if mu > 0.01:                                       # Fofolucos 11: enrolado de PAPEL HIGIÊNICO (faixas brancas)
            alpha = min(1.0, mu * 1.4)
            for j, (dy, inc) in enumerate(((-72, 0.10), (-50, -0.08), (-28, 0.09), (-6, -0.07))):
                a_ = T((-58, dy)); b_ = T((58, dy + 30 * inc))
                self._line(ink, [a_, b_], "#F4F1E6", w=17)
                self._line(ink, [a_, b_], "#D9D3C0", w=3, alpha=alpha) if False else None
            # cabeça: testa e queixo inteiros; no meio só as PONTAS dos lados — o rosto (olhos e boca) fica sempre à mostra (28/11)
            for j, (dy, inc, x_in) in enumerate(((-0.68, 0.10, 0.0), (-0.22, -0.08, 0.66), (0.22, 0.08, 0.66), (0.74, -0.05, 0.0))):
                if mu < 0.25 * (j + 1) - 0.05:              # desenrola de baixo pra cima… enrola de cima pra baixo
                    continue
                y0 = C[1] + dy * R_CAB
                w0 = R_CAB * (1 - abs(dy) * 0.42)
                if x_in <= 0.0:
                    pa = rot((C[0] - w0, y0), ht, C); pb = rot((C[0] + w0, y0 + inc * R_CAB), ht, C)
                    self._line(ink, [pa, pb], "#F4F1E6", w=18)
                    continue
                xi = R_CAB * x_in
                for sd in (-1, 1):
                    pa = rot((C[0] + sd * w0, y0 + (inc * R_CAB if sd > 0 else 0.0)), ht, C)
                    pb = rot((C[0] + sd * xi, y0 + inc * R_CAB * 0.5), ht, C)
                    self._line(ink, [pa, pb], "#F4F1E6", w=18)
            for side in (-1, 1):                            # pontinha solta do papel
                q = T((side * 50, -30))
                self._line(ink, [q, (q[0] + side * 22, q[1] + 26)], "#F4F1E6", w=12)
        self._arm(ink, P, "n", T((lerp(-42 * f, -8 * f, s), -64)), f, behind=False)
        if frente:
            self._arm(ink, P, "f", T((lerp(42 * f, 10 * f, s), -64)), f, behind=False)
        lc = P.get("lencol", 0.0)
        if 0.02 < lc < 0.98:                                 # o lençol CAINDO por cima / VOANDO com o vento (sobe e vai pro lado)
            self._lencol(ink, P, C, ht, lc)

    LENCOL = "#F6F7FF"
    LENCOL_SOMBRA = "#DCE1F2"
    LENCOIS = (("#F6F7FF", "#DCE1F2", "#C9D0E8"), ("#C9E8FF", "#A6D2F5", "#8EC0EA"), ("#FFD9EA", "#F5B9D3", "#E8A2C2"))  # branco · azul · rosa

    def _cores_lencol(self, P):
        return self.LENCOIS[int(round(P.get("lencol_cor", 0.0))) % 3]

    def _lencol(self, k: Ink, P, C, ht, lc=1.0):
        """Fofolucos 16 (Dança do Fantasminha): o LENÇOL branco do varal cobrindo o monstrinho — cúpula sobre a cabeça,
        caindo até acima dos pés, barra ondulada que balança. `lencol` 1 = vestido; entre 0 e 1 = no ar (sobe
        (1-lc)·320 px e anda `lencol_vento`·380 px pro lado), para o "se cobriu" e o "o lençol foi pelo ar"."""
        r = R_CAB * 1.1
        hl, hr = self._barra_lencol
        dx = (1 - lc) * P.get("lencol_vento", 0.0) * 380
        dy = -(1 - lc) * 320
        onda = P.get("hair_bounce", 0.0) * 0.7 + P.get("lencol_onda", 0.0)
        cupula = [rot((C[0] + math.cos(a) * r, C[1] + math.sin(a) * r * 0.98), ht, C)
                  for a in [math.pi * (0.92 + 0.04 * j) for j in range(30)]]          # de baixo-esquerda, por cima, até baixo-direita
        dir_ = [(lerp(cupula[-1][0], hr[0], t) + 18 * t * t, lerp(cupula[-1][1], hr[1], t)) for t in (0.35, 0.7)]
        esq = [(lerp(hl[0], cupula[0][0], t) - 18 * (1 - t) ** 2, lerp(hl[1], cupula[0][1], t)) for t in (0.3, 0.65)]
        barra = []
        n = 9
        for j in range(n + 1):                              # barra recortada em ondinhas (vai da direita pra esquerda)
            t = j / n
            x = lerp(hr[0] + 10, hl[0] - 10, t)
            y = lerp(hr[1], hl[1], t) + (14 if j % 2 == 0 else -8) + 7 * math.sin(onda * 5 + j)
            barra.append((x, y))
        pts = [(x + dx, y + dy) for x, y in cupula + dir_ + barra + esq]
        cor, cor2, _ = self._cores_lencol(P)
        self._shape(k, pts, cor)
        faixa = [(hr[0] + 8, hr[1] - 30), (hl[0] - 8, hl[1] - 30)] + barra[::-1]      # sombrinha do pano perto da barra
        self._shape(k, [(x + dx, y + dy) for x, y in faixa], cor2, alpha=0.8)
        q = rot((C[0] - r * 0.45, C[1] - r * 0.55), ht, C)              # brilho do tecido no alto
        self._blob(k, q[0] + dx, q[1] + dy, 26, 16, "#FFFFFF", ang=-0.5)

    def _arm(self, k: Ink, P, which, S, f, behind):
        T_ = (S[0] + P[f"hand_{which}_x"] * f * ARM_K, S[1] + P[f"hand_{which}_y"] * ARM_K)
        bend = P[f"hand_{which}_bend"]
        E, H = ik2(S, T_, ARM_A, ARM_B, (-f if bend >= 0 else f, 0.4))
        col = dark(self.look.body, 0.8 if behind else 0.9)
        if P.get("lencol", 0.0) >= 0.98:                      # Fofolucos 16: braço por baixo do lençol (manguinha branca)
            col = self._cores_lencol(P)[2 if behind else 1]
        if P.get("ossinhos", 0.0) >= 0.5:
            self._line(k, [S, E, H], dark(self.PIJAMA, 0.85 if behind else 1.0), w=LIMB_M)
            self._osso(k, S, E, P, w=7)
            self._osso(k, E, H, P, w=7)
        elif P.get("pijama", 0.0) >= 0.5:                      # manga do pijama até o punho; a mãozinha continua do monstrinho
            manga = dark(self.PIJAMA_LISTRA[0], 0.85 if behind else 1.0)
            pu = (lerp(E[0], H[0], 0.78), lerp(E[1], H[1], 0.78))
            self._line(k, [S, E, H], col, w=LIMB_M)
            self._line(k, [S, E, pu], manga, w=LIMB_M + 2)
            self._blob(k, pu[0], pu[1], LIMB_M * 0.62, LIMB_M * 0.62, self.PIJAMA_LISTRA[1])
        else:
            self._line(k, [S, E, H], col, w=LIMB_M)
        item = P.get("holding", "") if which == "n" else P.get("holding_f", "")
        if item:
            from .flat_props import draw_item
            a0 = math.atan2(H[1] - E[1], H[0] - E[0])
            draw_item(k, item, (H[0] + math.cos(a0) * 8, H[1] + math.sin(a0) * 8), f, a0)
        aberta = P[f"paw_{which}"] >= 2.5
        if self.look.extra.get("garras") and P.get("lencol", 0.0) < 0.98:   # garrinhas brancas pontudas
            a0 = math.atan2(H[1] - E[1], H[0] - E[0])
            for da in ((-0.55, 0.0, 0.55) if aberta else (-0.35, 0.35)):
                a = a0 + da
                b = (H[0] + math.cos(a) * 14, H[1] + math.sin(a) * 14)
                pn = (H[0] + math.cos(a) * 30, H[1] + math.sin(a) * 30)
                nrm = (-math.sin(a) * 5, math.cos(a) * 5)
                self._shape(k, [(b[0] + nrm[0], b[1] + nrm[1]), pn, (b[0] - nrm[0], b[1] - nrm[1])], "#FFF7E8", smooth=False)
        self._blob(k, H[0], H[1], 19 if aberta else 16, 19 if aberta else 16, col)          # mão de luva redonda
        if aberta:                                                                            # polegarzinho
            a0 = math.atan2(H[1] - E[1], H[0] - E[0])
            q = (H[0] + math.cos(a0 - 1.2) * 16, H[1] + math.sin(a0 - 1.2) * 16)
            self._blob(k, q[0], q[1], 8, 8, col)

    def _leg(self, k: Ink, P, which, Hp, f, s, fly, behind):
        L = self.look
        F = (Hp[0] + P[f"foot_{which}_x"] * f * 0.7, P[f"foot_{which}_y"] * 0.7)
        ankle = (F[0], F[1] - 16)
        K, A = ik2(Hp, ankle, 36, 34, (f, 0.0))
        if P.get("ossinhos", 0.0) >= 0.5:
            self._line(k, [Hp, K, A], dark(self.PIJAMA, 0.85 if behind else 1.0), w=LIMB_M)
            self._osso(k, Hp, K, P, w=7)
            self._osso(k, K, A, P, w=7)
        elif P.get("pijama", 0.0) >= 0.5:                      # calça do pijama
            self._line(k, [Hp, K, A], dark(self.PIJAMA_LISTRA[0], 0.85 if behind else 1.0), w=LIMB_M + 2)
            self._blob(k, A[0], A[1], LIMB_M * 0.6, LIMB_M * 0.45, self.PIJAMA_LISTRA[1])
        else:
            self._line(k, [Hp, K, A], dark(L.body, 0.8 if behind else 0.9), w=LIMB_M)
        cx, cy = A[0] + f * 8, A[1] + 6
        rotf = P[f"foot_{which}_rot"] * f
        pe = L.feet if not behind else dark(L.feet, 0.88)
        pts = [rot((cx + x * f, cy + y), rotf, (cx, cy)) for x, y in
               ((-24, 8), (-26, -4), (-12, -14), (14, -14), (32, -4), (34, 8), (20, 12), (-16, 12))]
        self._shape(k, pts, pe)
        if L.extra.get("tenis"):                               # 5–8 anos: tênis com sola branca e faixa
            sola = [rot((cx + x * f, cy + y), rotf, (cx, cy)) for x, y in ((-26, 5), (34, 5), (34, 12), (-26, 12))]
            self._shape(k, sola, "#FFFFFF", smooth=False)
            fx_ = [rot((cx + x * f, cy + y), rotf, (cx, cy)) for x, y in ((-4, -12), (6, -12), (14, 3), (4, 3))]
            self._shape(k, fx_, L.extra["tenis"], smooth=False)

    # ------------------------------------------------------------------ cabeça
    def _head(self, k: Ink, P, C, v: View, ht):
        L = self.look
        f, s = v.f, v.side
        r = R_CAB
        vestido = P.get("lencol", 0.0) >= 0.98
        if vestido:                                          # Fofolucos 16: FANTASMINHA — o lençol cobre tudo; chifre/antena/
            self._lencol(k, P, C, ht)                        # orelha furam o pano (desenhados depois) e os olhos ficam de fora
        if L.chifres:                                        # chifrinhos atrás do alto da cabeça
            for side in (-1, 1):
                b = rot((C[0] + side * r * 0.5 + f * s * 12, C[1] - r * 0.78), ht, C)
                forma = ((-24, 12), (-6, -40), (18, -86), (44, -104), (34, -70), (26, 10)) if L.extra.get("chifre_grande") \
                    else ((-22, 10), (8, -62), (28, -74), (24, 8))
                pts = [(b[0] + side * x, b[1] + y) for x, y in forma]      # espelhado
                self._shape(k, pts, L.chifres)
                est = P.get("estrela", 0.0)
                if est > 0.02 and side == 1:                 # Fofolucos 12: a ESTRELA de Natal na pontinha do chifrinho
                    tx, ty = (b[0] + 44, b[1] - 104) if L.extra.get("chifre_grande") else (b[0] + 28, b[1] - 74)
                    ty -= 30 * est
                    self._blob(k, tx, ty, 62 * est, 62 * est, "#FFF3A0", alpha=0.45)
                    re_, ri_ = 46 * est, 20 * est
                    pts_e = [(tx + math.cos(-math.pi / 2 + j * math.pi / 5) * (re_ if j % 2 == 0 else ri_),
                              ty + math.sin(-math.pi / 2 + j * math.pi / 5) * (re_ if j % 2 == 0 else ri_)) for j in range(10)]
                    self._shape(k, pts_e, "#FFD21F", line="#C99A1A", smooth=False)
        if L.antenas:                                        # anteninhas com bolinha
            for side in (-1, 1):
                b = rot((C[0] + side * 30 + f * s * 10, C[1] - r * 0.9), ht, C)
                sway = P.get("hair_bounce", 0.0) * 0.5 + P["head_tilt"] * 0.7
                tip = (b[0] + side * 26 + sway * 24, b[1] - 86)
                self._line(k, [b, (b[0] + side * 4, b[1] - 46), tip], dark(L.body, 0.8), w=11)
                if L.extra.get("olhos_haste") and not v.back:     # olhinho na ponta da haste
                    pl = P.get("pisca", 0.0)
                    if pl > 0.02:                            # Fofolucos 12: o olhão vira PISCA-PISCA (halo colorido que troca de cor)
                        cor_ = ("#FF4A5E", "#FFD23F", "#46D677", "#3AA6FF", "#FF6AB2")[(int(pl * 4) + (side > 0)) % 5]
                        self._blob(k, tip[0], tip[1], 58, 58, cor_, alpha=0.55)
                        self._blob(k, tip[0], tip[1], 40, 40, cor_, alpha=0.8)
                    self._blob(k, tip[0], tip[1], 26, 26, "#FFFFFF")
                    if P["lid"] >= 0.85 or P.get("eyes_happy", 0) > 0.5:
                        self._line(k, [(tip[0] - 16, tip[1] + 2), (tip[0], tip[1] - 8), (tip[0] + 16, tip[1] + 2)], ESCURO, w=7)
                    else:
                        self._blob(k, tip[0] + P["look_x"] * f * 6 + 3 * f * s, tip[1] + 3, 14, 14, ESCURO)
                        self._blob(k, tip[0] - 2, tip[1] - 4, 5, 5, BRILHO)
                else:
                    self._blob(k, tip[0], tip[1], 20, 20, L.antenas)
        if L.extra.get("orelhas_redondas"):                 # orelhas redondas de bichinho (atrás da cabeça)
            for side in (-1, 1):
                b = rot((C[0] + side * r * 0.82 + f * s * 10, C[1] - r * 0.62), ht, C)
                self._blob(k, b[0], b[1], 40, 40, L.body)
                self._blob(k, b[0] + side * 3, b[1] + 3, 24, 24, L.extra["orelhas_redondas"])
        if L.extra.get("orelhas"):                          # orelhas pontudas de morcego (atrás da cabeça)
            for side in (-1, 1):
                b = rot((C[0] + side * r * 0.78 + f * s * 10, C[1] - r * 0.45), ht, C)
                pts = [(b[0] - side * 30, b[1] + 30), (b[0] + side * 70, b[1] - 70), (b[0] + side * 40, b[1] + 40)]
                self._shape(k, pts, L.body, smooth=False)
                self._shape(k, [(b[0] - side * 8, b[1] + 22), (b[0] + side * 52, b[1] - 46), (b[0] + side * 32, b[1] + 30)], L.extra["orelhas"], smooth=False)
        if L.extra.get("chifre_unico"):                     # um chifre no meio (espiral de duas cores)
            b = rot((C[0] + f * s * 12, C[1] - r * 0.92), ht, C)
            self._shape(k, [(b[0] - 36, b[1] + 22), (b[0] + 6, b[1] - 128), (b[0] + 36, b[1] + 22)], L.extra["chifre_unico"], smooth=False)
            for j in (0.25, 0.5, 0.72):
                y = b[1] + 22 - 150 * j
                wj = 36 * (1 - j)
                self._line(k, [(b[0] - wj + 3, y + 7), (b[0] + wj - 1, y - 7)], dark(L.extra["chifre_unico"], 0.8), w=7)
        if L.extra.get("pelagem") and not vestido:          # pelagem fofa em volta da cabeça (bico a bico)
            n = 22
            pts = []
            for j in range(n * 2):
                a = math.pi * 2 * j / (n * 2)
                rr = r * (1.13 if j % 2 == 0 else 0.97)
                pts.append(rot((C[0] + math.cos(a) * rr, C[1] + math.sin(a) * rr * 0.95), ht, C))
            self._shape(k, pts, L.extra["pelagem"], smooth=False)
        if not vestido:
            self._shape(k, ellipse_pts(C[0], C[1], r, r * 0.95, ht, 40), L.body)
        if L.pelo and not vestido:                                           # tufinhos de pelo no alto (mesma cor: silhueta)
            esp = 1.35 if L.extra.get("espetado") else 1.0      # 5–8 anos: pelo mais espetado
            for j, dx in enumerate((-0.42, -0.14, 0.14, 0.42)):
                b = rot((C[0] + dx * r + f * s * 10, C[1] - r * 0.86 + abs(dx) * 22), ht, C)
                h = (46 if j in (1, 2) else 36) * esp
                self._shape(k, [(b[0] - 24, b[1] + 14), (b[0] - 4 + (8 if dx > 0 else -8), b[1] - h), (b[0] + 24, b[1] + 14)], L.body, smooth=False)
        if L.extra.get("manchas") and not vestido:           # manchas de monstro na cabeça (só no alto/lateral)
            for ang_, rr, rm in ((-2.4, 0.8, 16), (-0.75, 0.82, 12), (-1.9, 0.55, 9)):
                q = rot((C[0] + math.cos(ang_) * r * rr + f * s * 10, C[1] + math.sin(ang_) * r * rr), ht, C)
                self._blob(k, q[0], q[1], rm, rm, L.extra["manchas"])
        if v.back:
            return
        for side in (-1, 1):                                 # bochechas suaves
            x, c = v.sphere(C[0], r * 0.86, side * 0.78)
            if c > 0.25 and not vestido:
                q = rot((x, C[1] + 50), ht, C)
                fo = 1.0 + 0.45 * max(0.0, min(1.0, P.get("fofo", 0.0)))          # fofinho: bochecha maior e mais corada
                k.shape(ellipse_pts(q[0], q[1], 22 * c * fo, 15 * fo, 0, 16), fill=_rgba(L.cheek, 0.8 + 0.2 * P.get("blush", 1.0)), line=0)
        if L.olhos == 0:                                     # olhos só nas hastes (Gogo)
            pass
        elif L.olhos == 1:                                     # Bilu: UM olhão no meio
            sh = _rosto(v)[1]
            x = C[0] + r * 0.74 * math.sin(max(-0.9, min(0.9, sh)))
            self._eye(k, P, rot((x, C[1] - 4), ht, C), 0.8 + 0.2 * math.cos(sh), 0, f, s, ESCURO)
        else:
            for side in (-1, 1):
                e = _olho(v, C[0], r, side)
                if e:
                    self._eye(k, P, rot((e[0], C[1] + 8), ht, C), e[1], side, f, s, ESCURO)       # olhos abaixo do meio (referência)
        if L.extra.get("olho3") and L.olhos == 2:          # terceiro olhinho na testa (assustador-fofo)
            sh = _rosto(v)[1]
            x3 = C[0] + r * 0.6 * math.sin(max(-0.9, min(0.9, sh)))
            self._eye(k, {**P, "eye_scale": P["eye_scale"] * 0.72, "_sem_sobrancelha": True}, rot((x3, C[1] - 50), ht, C),
                      0.8 + 0.2 * math.cos(sh), 0, f, s, ESCURO)
        a_m = max(-1.0, min(1.0, _rosto(v)[1]))
        nx_ = C[0] + r * 0.7 * math.sin(a_m)
        self._mouth(k, P, rot((nx_, C[1] + 66), ht, C), f, s, ESCURO)

    def _eye(self, k: Ink, P, E, c, side, f, s, line):
        ex, ey = E
        big = self.look.olhos == 1
        R = (40 if big else 19) * P["eye_scale"]
        rx = R * c
        if P.get("careta", 0) > 0.5:                     # "> <" (no olhão: "x" espremido)
            pt = -side if side else 1
            if big:
                for sgn in (-1, 1):
                    self._line(k, [(ex - sgn * R, ey - R * 0.5), (ex, ey), (ex - sgn * R, ey + R * 0.5)], ESCURO, w=9)
            else:
                self._line(k, [(ex - pt * rx, ey - R * 0.6), (ex + pt * rx * 0.7, ey + 1), (ex - pt * rx, ey + R * 0.6)], ESCURO, w=8)
        elif P.get("eyes_happy", 0) > 0.5:
            self._line(k, [(ex - rx, ey + 6), (ex, ey - R * 0.55), (ex + rx, ey + 6)], ESCURO, w=9 if big else 8)
        elif P["lid"] >= 0.85:
            self._line(k, [(ex - rx, ey + 2), (ex, ey + R * 0.4), (ex + rx, ey + 2)], ESCURO, w=9 if big else 8)
        else:
            lx = (P["look_x"] * f * 0.35 + 0.15 * f * s) * rx
            ly = P["look_y"] * 0.3 * R
            ry = R * (1.0 - 0.75 * max(0.0, P["lid"]))
            if self.look.extra.get("iris"):                    # anel colorido em volta (olho que "brilha")
                self._blob(k, ex + lx, ey + ly + (R - ry) * 0.5, rx + 7, ry + 7, self.look.extra["iris"])
            self._blob(k, ex + lx, ey + ly + (R - ry) * 0.5, rx, ry, ESCURO)
            if ry > R * 0.4 and P.get("fofo", 0) > 0.5:       # CARINHA FOFINHO: olho "brilhando" (reflexo lilás embaixo,
                self._blob(k, ex + lx, ey + ly + R * 0.42, rx * 0.62, R * 0.3, FOFO_REFLEXO)   # brilho grande + 2 estrelinhas)
                self._blob(k, ex + lx - rx * 0.28, ey + ly - R * 0.3, R * 0.42, R * 0.4, BRILHO)
                self._blob(k, ex + lx + rx * 0.36, ey + ly + R * 0.2, R * 0.17, R * 0.17, BRILHO)
                self._blob(k, ex + lx + rx * 0.05, ey + ly + R * 0.5, R * 0.09, R * 0.09, BRILHO)
            elif ry > R * 0.4:                                 # brilho branco (duas bolinhas)
                self._blob(k, ex + lx - rx * 0.32, ey + ly - R * 0.32, R * 0.32, R * 0.32, BRILHO)
                self._blob(k, ex + lx + rx * 0.3, ey + ly + R * 0.28, R * 0.13, R * 0.13, BRILHO)
        b = P["brow_l"] if side <= 0 else P["brow_r"]
        if P.get("_sem_sobrancelha"):
            pass
        elif self.look.extra.get("sobrancelha") and not P.get("careta", 0) > 0.5:   # 5–8 anos: sobrancelha SEMPRE (atitude)
            by = ey - R - (26 if big else 22) - P["brow_y"] * 8
            wb = 28 if big else 15
            arco = 6 + max(0.0, P["brow_y"]) * 5                # arquinho (alegre); o "b" inclina (bravo/triste)
            def arco_pts(xa, ya, xb, yb, h):                   # arco suave (curva de 2º grau amostrada)
                return [(xa + (xb - xa) * u, ya + (yb - ya) * u - h * 4 * u * (1 - u)) for u in (i / 8 for i in range(9))]
            if big:                                            # Bilu: uma sobrancelha só, grossa
                self._line(k, arco_pts(ex - wb, by + 3 - b * 4, ex + wb, by + 3 - b * 4, arco - b * 18), ESCURO, w=10)   # bravo: "V"
            else:
                inner = 1 if side < 0 else -1                  # ponta de dentro (perto do nariz)
                xi, xo = ex + inner * wb, ex - inner * wb
                self._line(k, arco_pts(xo, by + 2 - b * 3, xi, by + 2 + b * 9, (arco - abs(b) * 5) * 0.6), ESCURO, w=7)
        elif abs(b) > 0.3:                                       # sobrancelha só quando expressiva (bravo / triste)
            by = ey - R - 16 - P["brow_y"] * 6
            inner = 1 if side <= 0 else -1
            self._line(k, [(ex - 16, by + (b * 9 if inner < 0 else -b * 4)), (ex + 16, by + (b * 9 if inner > 0 else -b * 4))], ESCURO, w=7)

    def _mouth(self, k: Ink, P, M, f, s, line):
        L = self.look
        cx, cy = M
        if P.get("careta", 0) > 0.5:
            w = 30
            self._line(k, [(cx - w + 2 * w * i / 6, cy + (7 if i % 2 else -7) + (i - 3) * 2.5) for i in range(7)], ESCURO, w=8)
            return
        o = max(0.0, min(1.0, P.get("boca_o", 0.0)))
        shapes = {"X": (1.0, 0), "A": (0.8, 0), "B": (1.0, 8), "C": (1.05, 18), "D": (1.15, 30), "E": (0.75, 22),
                  "F": (0.5, 10), "G": (0.95, 6), "H": (1.0, 20)}
        wk, op = shapes.get(P["mouth"], shapes["X"])
        op += P["jaw"] * 26
        if o > 0.04:
            wk, op = 0.6, 20 + 30 * o
        sm = P["smile"]
        w = 30 * wk * (1 - 0.3 * s) * (1.6 if L.extra.get("bocao") else 1.0)
        if op < 3:                                             # fechada: sorriso grossinho
            pts = [(cx - w, cy - sm * 9), (cx, cy + sm * 9), (cx + w, cy - sm * 9)]
            self._line(k, pts, ESCURO, w=9)
            if L.extra.get("presas_grandes"):                   # presas pontudas pra BAIXO, sempre aparecendo
                for side in (-1, 1):
                    x = cx + side * w * 0.5
                    y0 = cy - sm * 9 + abs(side * w * 0.5) / w * sm * 9 * 0.0 + sm * 4
                    self._shape(k, [(x - 8, y0 - 2), (x + 8, y0 - 2), (x, y0 + 17)], BRILHO, smooth=False)
            elif L.extra.get("serrinha"):                       # dentinhos em serrinha (sorriso de monstro)
                for j in range(4):
                    x = cx - w * 0.6 + j * w * 0.4
                    y0 = cy + sm * 9 * (1 - abs(x - cx) / w) - 2
                    self._shape(k, [(x - 6, y0), (x + 6, y0), (x, y0 + 10)], BRILHO, smooth=False)
            elif L.presas and sm > 0.2:
                for side in (-1, 1):
                    x = cx + side * w * 0.45
                    self._shape(k, [(x - 6, cy - sm * 2), (x + 6, cy - sm * 2), (x, cy - sm * 2 - 13)], BRILHO, smooth=False)
            return
        pts = [(cx - w, cy - sm * 6), (cx - w * 0.5, cy - 2), (cx + w * 0.5, cy - 2), (cx + w, cy - sm * 6),
               (cx + w * 0.6, cy + op * 0.8), (cx, cy + op), (cx - w * 0.6, cy + op * 0.8)]
        self._shape(k, pts, "#7A1E3A")
        self._blob(k, cx, cy + op * 0.78, w * 0.55, op * 0.3 + 3, "#FF7A9A")              # língua
        if L.extra.get("serrinha") or L.extra.get("presas_grandes"):   # boca aberta: fileira de dentes pontudos em cima
            n = 5
            for j in range(n):
                x = cx - w * 0.7 + j * w * 1.4 / (n - 1)
                self._shape(k, [(x - 7, cy - 3), (x + 7, cy - 3), (x, cy + 12)], BRILHO, smooth=False)
        elif L.dente:                                            # Teco: um dentinho em cima
            self._shape(k, [(cx - 8, cy - 2), (cx + 8, cy - 2), (cx + 7, cy + 11), (cx - 7, cy + 11)], BRILHO, smooth=False)
        if L.presas:                                           # Bilu: presinhas em baixo
            for side in (-1, 1):
                x = cx + side * w * 0.42
                yb = cy + op * 0.86
                self._shape(k, [(x - 6, yb), (x + 6, yb), (x, yb - 12)], BRILHO, smooth=False)


# canal FOFOLUCOS (20/11) — a turma da Vila Monstrinha, "fofinhos e assustadores" (versão aprovada para o canal: 5 a 8 anos).
# Bilu (azul, olhão com anel amarelo, chifres curvos, presas) e Teco (roxo, três olhinhos, anteninhas, dentes em serrinha)
BILU = MonstroLook(body="#2F9BF0", belly="#9AD8FF", feet="#E9433F", olhos=1, chifres="#FFC93C", pelo=True, presas=True,
                      cheek="#FF8FB3", extra={"sobrancelha": True, "tenis": "#FFD23F", "espetado": True, "chifre_grande": True,
                                              "iris": "#FFD23F", "presas_grandes": True, "garras": True, "cauda": "#FFC93C",
                                              "manchas": "#1F7FD6"})
TECO = MonstroLook(body="#A66BFF", belly="#E6CCFF", feet="#19B7A6", olhos=2, antenas="#FF4FA3", dente=True, cheek="#FF9AD0",
                      extra={"sobrancelha": True, "tenis": "#FFFFFF", "olho3": True, "serrinha": True, "garras": True,
                             "cauda": "#FF4FA3", "manchas": "#8A4BEA"})
# a turma da Vila Monstrinha (20/11): mais 4 amigos, cada um com um "jeito de monstro" próprio
GOGO = MonstroLook(body="#38C44F", belly="#BDF2A6", feet="#7B45D1", olhos=0, antenas="#FFFFFF", cheek="#FF9CB8",       # verde: olhos em hastes
                   extra={"olhos_haste": True, "bocao": True, "serrinha": True, "garras": True, "cauda": "#7B45D1",
                          "manchas": "#2AA33F", "tenis": "#FFD23F"})
MIMI = MonstroLook(body="#FF6FB1", belly="#FFD3E7", feet="#2E9BFF", olhos=2, chifres="#FFFFFF", cheek="#FF3D8E",          # rosa: peluda
                   extra={"pelagem": "#E8488F", "sobrancelha": True, "presas_grandes": True, "garras": True, "cauda": "#FFFFFF",
                          "tenis": "#FFFFFF"})
ZUZU = MonstroLook(body="#FF8A2B", belly="#FFD7AE", feet="#2E9BFF", olhos=2, cheek="#FF5A7A",                              # laranja: chifre único
                   extra={"chifre_unico": "#FFE14D", "iris": "#9BFF5A", "sobrancelha": True, "serrinha": True, "garras": True,
                          "cauda": "#FFE14D", "manchas": "#E8661A", "tenis": "#FFFFFF"})
NHOQUE = MonstroLook(body="#FF5A5F", belly="#FFC7CB", feet="#2E9BFF", olhos=2, cheek="#FF9AA6",                              # coral: bocão comilão, orelhas redondas
                   extra={"orelhas_redondas": "#FFB3BA", "bocao": True, "presas_grandes": True, "sobrancelha": True, "garras": True,
                          "cauda": "#FFD23F", "manchas": "#E8434B", "tenis": "#FFFFFF"})

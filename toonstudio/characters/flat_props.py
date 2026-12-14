"""Objetos de cena no estilo oficial (BIBLIA_VISUAL.md): chapados, contorno = cor da peça escurecida, linha uniforme.

Dois tipos:
- **objetos de mão** (`draw_item`): desenhados na mão do personagem pelo canal `holding` (copo de leite, banana, pente…);
- **objetos de cena** (classes `Character`): entram no episódio como `props` com canais próprios animáveis
  (a janela abre, o lençol se arruma, o sol pisca e acena…).
Unidades iguais às dos personagens (Laurinha ≈ 470 de altura). Origem = base do objeto, no chão/apoio.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from ..drawing.ink import Brush, Ink, ellipse_pts
from .base import Character, lerp, rot
from .flat_muri import LINE, _rgba, dark

PAL = {"leite": "#FFFFFF", "vidro": "#CFE8FA", "banana": "#FFD84A", "banana_ponta": "#7A5A2E", "pente": "#F0509A",
       "garrafa": "#36C2A8", "tampa": "#FF8A1F", "carro": "#E9545D", "roda": "#4A4A55", "escova": "#3E7BD6",
       "madeira": "#C98A4E", "folha_janela": "#F7A8D8", "moldura": "#FFFFFF", "ceu": "#87B8F6", "luz": "#FFF3B0",
       "colchao": "#FFFFFF", "travesseiro": "#FFF6D6", "lencol": "#FFB3D9", "lencol2": "#FF8CC6", "mesa": "#E9545D",
       "toalha": "#FFFFFF", "espelho": "#CFE8FA", "caixa": "#FFC21A", "bola": "#3E7BD6", "sol": "#FFD23F",
       "sol_raio": "#FFB23F", "bochecha": "#FF9A7A"}
SOMBRINHA = ["#E9545D", "#FFD23F", "#2DB34A", "#3C8BF0", "#B865E6", "#FF8A1F"]


SEM_CONTORNO = False      # multicanal: objetos do canal Fofolucos são chapados sem contorno (liga em _Prop.draw)


def shape(k: Ink, pts, fill: str, line: str | None = None, alpha: float = 1.0, w: float = LINE, smooth: bool = True):
    if SEM_CONTORNO:
        w = 0.0
    br = Brush(width=w, vary=0.0, ink=_rgba(line or dark(fill)), jitter=0.0)
    if not smooth:                       # polígono reto: amostra as arestas (cantos vivos, contorno uniforme)
        dense = []
        n = len(pts)
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
            steps = max(2, int(math.hypot(bx - ax, by - ay) / 10))
            dense += [(ax + (bx - ax) * j / steps, ay + (by - ay) * j / steps) for j in range(steps)]
        return k.shape(dense, fill=_rgba(fill, alpha), brush=br, dense=True, line=w)
    return k.shape(pts, fill=_rgba(fill, alpha), brush=br, smooth=smooth, line=w)


def box(k: Ink, x0, y0, x1, y1, fill, line=None, r=10.0):
    """Retângulo de cantos levemente arredondados (amostrado: contorno uniforme sem defeito)."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(5):
            a = math.radians(a0 + i * 22.5)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return shape(k, pts, fill, line, smooth=False)


def ln(k: Ink, pts, col: str, w: float = LINE, alpha: float = 1.0):
    k.stroke(pts, w, taper=(0.0, 0.0), color_=_rgba(col, alpha))


# ───────────────────────── objetos de mão ─────────────────────────

ITEMS = ("copo_leite", "copo_vazio", "banana", "banana_mordida", "pente", "garrafinha", "carrinho", "sombrinha", "escova",
         "suco", "fatia_bolo", "fatia_grande", "escova_pasta", "escova_guitarra", "apito", "sapato", "estrela_natal", "sorvete",
         "baqueta", "saxofone", "pao_queijo", "pao_queijo_mordido", "baqueta_a4", "limao", "limao_mordido", "limonada",
         "biscoito", "biscoito_mordido", "lupa", "brigadeiro", "brigadeiro_mordido", "copo_agua", "ursinho", "livrinho",
         "piao", "sanduiche", "meia")


ITEM_SCALE = 1.6


def draw_item(k: Ink, name: str, H: tuple[float, float], f: float = 1.0, ang: float | None = None) -> None:
    """Desenha o objeto SEGURO na mão H. Coordenadas do desenho relativas à mão, ampliadas por ITEM_SCALE
    (a espessura do contorno NÃO muda: linha uniforme da bíblia)."""
    S = ITEM_SCALE
    hx, hy = H

    def q(px, py):
        return (hx + px * f * S, hy + py * S)

    def Q(pts):
        return [q(*p) for p in pts]

    if name in ("copo_leite", "copo_vazio"):
        shape(k, Q([(-24, -64), (24, -64), (18, 18), (-18, 18)]), PAL["vidro"], line="#7FB6DB", alpha=0.9, smooth=False)
        if name == "copo_leite":
            shape(k, Q([(-21, -48), (21, -48), (17, 14), (-17, 14)]), PAL["leite"], line="#C9D6E0", smooth=False)
        ln(k, Q([(-12, -54), (-9, 6)]), "#FFFFFF", w=LINE * 0.8)
    elif name == "copo_agua":                                          # Fofolucos 17: "eu quero um copo d'água!"
        shape(k, Q([(-24, -64), (24, -64), (18, 18), (-18, 18)]), PAL["vidro"], line="#7FB6DB", alpha=0.9, smooth=False)
        shape(k, Q([(-21, -40), (21, -40), (17, 14), (-17, 14)]), "#7CC8FF", line="#4FA3E0", alpha=0.9, smooth=False)
        ln(k, Q([(-12, -54), (-9, 6)]), "#FFFFFF", w=LINE * 0.8)
    elif name == "chave_inglesa":                                      # Laurinha 42: o papai conserta a bicicleta
        u = S * 0.6
        hx0, hy0 = q(0, 0)
        _capsula(k, (hx0, hy0 + 8 * u), (hx0, hy0 - 70 * u), 9 * u, "#A9B4BF", "#5E6A76")          # cabo
        cx, cy = hx0, hy0 - 86 * u
        shape(k, [(cx - 22 * u, cy + 14 * u), (cx - 22 * u, cy - 30 * u), (cx - 6 * u, cy - 30 * u), (cx - 6 * u, cy - 8 * u),
                  (cx + 6 * u, cy - 8 * u), (cx + 6 * u, cy - 30 * u), (cx + 22 * u, cy - 30 * u), (cx + 22 * u, cy + 14 * u)],
              "#A9B4BF", line="#5E6A76", smooth=False)                                    # boca aberta da chave
    elif name == "livrinho":                                           # Fofolucos 17: "só mais uma historinha!"
        x, y = q(0, -44)
        u = S * 1.1
        for sx, cor in ((-1, "#FF6FB1"), (1, "#FF8FC4")):                 # livro aberto: duas capas
            shape(k, [(x, y - 26 * u), (x + sx * 46 * u, y - 34 * u), (x + sx * 46 * u, y + 24 * u), (x, y + 30 * u)], cor, smooth=False)
            shape(k, [(x + sx * 3 * u, y - 22 * u), (x + sx * 41 * u, y - 29 * u), (x + sx * 41 * u, y + 19 * u), (x + sx * 3 * u, y + 25 * u)],
                  "#FFFDF4", smooth=False)
        shape(k, ellipse_pts(x - 22 * u, y - 4 * u, 9 * u, 9 * u, 0, 14), "#FFD23F", line=None)        # desenho: estrelinha/lua
        shape(k, ellipse_pts(x + 22 * u, y - 4 * u, 10 * u, 10 * u, 0, 14), "#FFE88A", line=None)
        shape(k, ellipse_pts(x + 26 * u, y - 7 * u, 8 * u, 8 * u, 0, 14), "#FFFDF4", line=None)
    elif name == "ursinho":                                            # Fofolucos 17: o ursinho de pelúcia do Zuzu
        x, y = q(0, -40)
        u = S * 1.15
        mar, mar2, foc = "#B9824F", "#9C6A3C", "#F1D3AE"
        for sx in (-1, 1):                                             # perninhas e bracinhos
            shape(k, ellipse_pts(x + sx * 15 * u, y + 30 * u, 11 * u, 9 * u, 0, 16), mar2)
            shape(k, ellipse_pts(x + sx * 24 * u, y + 4 * u, 8 * u, 12 * u, sx * 0.5, 16), mar2)
        shape(k, ellipse_pts(x, y + 12 * u, 22 * u, 24 * u, 0, 24), mar)                       # barriga
        shape(k, ellipse_pts(x, y + 15 * u, 12 * u, 13 * u, 0, 20), foc)
        for sx in (-1, 1):                                             # orelhas
            shape(k, ellipse_pts(x + sx * 17 * u, y - 34 * u, 9 * u, 9 * u, 0, 16), mar)
            shape(k, ellipse_pts(x + sx * 17 * u, y - 34 * u, 5 * u, 5 * u, 0, 12), foc)
        shape(k, ellipse_pts(x, y - 20 * u, 22 * u, 19 * u, 0, 24), mar)                       # cabeça
        shape(k, ellipse_pts(x, y - 14 * u, 10 * u, 7 * u, 0, 16), foc)                        # focinho
        shape(k, ellipse_pts(x, y - 17 * u, 3.6 * u, 2.6 * u, 0, 10), "#3A2418", line=None)
        for sx in (-1, 1):
            shape(k, ellipse_pts(x + sx * 8 * u, y - 25 * u, 2.8 * u, 3.2 * u, 0, 10), "#3A2418", line=None)
        ln(k, [(x - 7 * u, y + 2 * u), (x, y + 5 * u), (x + 7 * u, y + 2 * u)], "#E85A7A", w=LINE * 1.6)   # lacinho
    elif name in ("banana", "banana_mordida"):
        _banana(k, Q, q, name == "banana_mordida")
    elif name in ("pao_queijo", "pao_queijo_mordido"):                 # pãozinho de queijo na mão (24)
        x, y = q(0, -34)
        _paozinho(k, x, y, 0.62 * S, 1.0 if name.endswith("mordido") else 0.0)
    elif name in ("biscoito", "biscoito_mordido"):                    # biscoito com gotas de chocolate (Fofolucos 04)
        x, y = q(0, -34)
        r = 26 * S
        if name == "biscoito_mordido":                                 # a mordida: falta um pedaço redondo em cima à direita
            pts = [(x + r * math.cos(t / 40 * 2 * math.pi), y + r * math.sin(t / 40 * 2 * math.pi)) for t in range(40)]
            pts = [p_ for p_ in pts if math.hypot(p_[0] - (x + r * 0.75), p_[1] - (y - r * 0.6)) > r * 0.5]
            shape(k, pts, "#D9A15B", line="#A8713A")
        else:
            shape(k, ellipse_pts(x, y, r, r * 0.95, 0, 28), "#D9A15B", line="#A8713A")
        for dx, dy in ((-0.4, -0.3), (0.2, -0.45), (0.35, 0.2), (-0.2, 0.35), (-0.05, -0.02)):
            shape(k, ellipse_pts(x + dx * r, y + dy * r, r * 0.13, r * 0.11, 0, 10), "#5B3A22", line=None)
    elif name == "lupa":                                               # lupa de detetive (33 Brigadeiro)
        box(k, *q(-7, -20), *q(7, 26), "#8A5A36", r=6)
        cx, cy = q(0, -52)
        shape(k, ellipse_pts(cx, cy, 34 * S, 34 * S, 0, 32), "#FFC93C", line="#C98A1E")
        shape(k, ellipse_pts(cx, cy, 25 * S, 25 * S, 0, 32), "#CFEFFF", line="#9FC8E0", alpha=0.95)
        shape(k, ellipse_pts(cx - 9 * S, cy - 9 * S, 7 * S, 4 * S, -0.7, 12), "#FFFFFF", line=None, alpha=0.9)
    elif name in ("brigadeiro", "brigadeiro_mordido"):                 # docinho de chocolate com granulado
        x, y = q(0, -30)
        r = 17 * S
        if name == "brigadeiro_mordido":
            pts = [(x + r * math.cos(t / 30 * 2 * math.pi), y + r * math.sin(t / 30 * 2 * math.pi)) for t in range(30)]
            pts = [p_ for p_ in pts if math.hypot(p_[0] - (x + r * 0.7), p_[1] - (y - r * 0.6)) > r * 0.55]
            shape(k, pts, "#6B3A1E", line="#3E2010")
        else:
            shape(k, ellipse_pts(x, y + r * 0.75, r * 1.25, r * 0.45, 0, 20), "#8A5A36", line="#5E3A1E")     # forminha
            shape(k, ellipse_pts(x, y, r, r, 0, 24), "#6B3A1E", line="#3E2010")
        for j in range(9):
            a_ = j * 2.39
            rr = r * 0.62 * math.sqrt((j + 0.5) / 9)
            px, py = x + rr * math.cos(a_), y + rr * math.sin(a_)
            ln(k, [(px - 3, py), (px + 3, py + 1)], ("#FFE14D", "#FF6FB1", "#7FE3FF", "#FFFFFF")[j % 4], w=LINE * 0.9)
    elif name == "pente":
        box(k, *q(-10, -70), *q(10, 10), PAL["pente"], r=6) if f > 0 else box(k, *q(10, -70), *q(-10, 10), PAL["pente"], r=6)
        for j in range(6):
            yy = -62 + j * 12
            ln(k, Q([(10, yy), (26, yy)]), PAL["pente"], w=LINE * 0.9)
    elif name == "minhoca_gelatina":                          # Fofolucos 15: minhoca de gelatina (de mentirinha) pendurada
        pts = [q(6 * math.sin(j * 0.9) * (1 + j * 0.1), -10 - j * 9) for j in range(10)]
        for j in range(len(pts) - 1):
            ln(k, [pts[j], pts[j + 1]], ("#7CE06A", "#FF8FC8")[j // 5], w=LINE * 3.2)
        x, y = pts[-1]
        k.dot(x - 4, y - 2, 3.5, _rgba("#1F1F1F")); k.dot(x + 4, y - 2, 3.5, _rgba("#1F1F1F"))
    elif name == "olho_bala":                                 # Fofolucos 15: bala de olho (de mentirinha)
        x, y = q(0, -32)
        r = 22 * S
        shape(k, ellipse_pts(x, y, r, r, 0, 24), "#FFFFFF", line="#C9D6E0")
        shape(k, ellipse_pts(x + r * 0.15, y, r * 0.5, r * 0.5, 0, 20), "#46B4FF", line=None)
        shape(k, ellipse_pts(x + r * 0.2, y, r * 0.25, r * 0.25, 0, 14), "#1F1F1F", line=None)
        shape(k, ellipse_pts(x - r * 0.05, y - r * 0.2, r * 0.12, r * 0.1, 0, 10), "#FFFFFF", line=None)
    elif name == "colher":                                    # 35 Banda da Turminha: colher de pau (baqueta da panela)
        ln(k, Q([(0, 18), (0, -70)]), "#B9803F", w=LINE * 2.2)
        shape(k, ellipse_pts(*q(0, -86), 16 * S, 24 * S, 0, 18), "#D39A55", line="#8E5E33")
    elif name == "peneira":                                   # 35: peneira de cozinha (o chique-chique do vovô)
        cx, cy = q(0, -60)
        shape(k, ellipse_pts(cx, cy, 58 * S, 58 * S, 0, 30), "#E9EEF2", line="#8FA1B0")
        for j in (-2, -1, 0, 1, 2):
            ln(k, [(cx + j * 20 * S, cy - 50 * S), (cx + j * 20 * S, cy + 50 * S)], "#B8C6D2", w=LINE * 0.6)
            ln(k, [(cx - 50 * S, cy + j * 20 * S), (cx + 50 * S, cy + j * 20 * S)], "#B8C6D2", w=LINE * 0.6)
        ln(k, Q([(0, 18), (0, -4)]), "#8FA1B0", w=LINE * 1.8)
    elif name == "rolo_papel":                                # Fofolucos 11: rolo de papel higiênico (a fantasia de múmia)
        shape(k, ellipse_pts(*q(0, -30), 34 * S, 40 * S, 0, 20), "#F7F5EE", line="#CFC8B2")
        shape(k, ellipse_pts(*q(0, -30), 11 * S, 14 * S, 0, 14), "#C9A27A", line="#9C7A55")
        ln(k, Q([(30, -10), (44, 26), (34, 60)]), "#F7F5EE", w=LINE * 3)
    elif name == "garrafinha":
        x0, y0 = q(-20 * f, -76)
        x1, y1 = q(20 * f, 22)
        box(k, min(x0, x1), y0, max(x0, x1), y1, PAL["garrafa"], r=12)
        a0, b0 = q(-13 * f, -96)
        a1, b1 = q(13 * f, -74)
        box(k, min(a0, a1), b0, max(a0, a1), b1, PAL["tampa"], r=6)
        ln(k, Q([(-20, -30), (20, -30)]), "#FFFFFF", w=LINE * 1.4)
    elif name == "piao":                                               # Laurinha 43: "voou meia e pião!"
        x, y = q(0, -40)
        _piao(k, x, y, S * 1.0, 0.0)
    elif name == "meia":                                               # Laurinha 43: "abaixa! pega a meia!"
        x, y = q(0, -10)
        _meia_mini(k, x, y, S * 0.55, -0.4)
    elif name == "sanduiche":                                          # Laurinha 43: "e lanche no colchão!"
        x, y = q(0, -30)
        _sanduiche(k, x, y, S * 1.0)
    elif name == "carrinho":
        shape(k, Q([(-46, 4), (-46, -18), (-22, -22), (-12, -42), (20, -42), (32, -22), (46, -18), (46, 4)]), PAL["carro"], smooth=False)
        shape(k, Q([(-6, -38), (16, -38), (24, -24), (-10, -24)]), PAL["ceu"], smooth=False)
        for wx in (-26, 26):
            c = q(wx, 6)
            shape(k, ellipse_pts(c[0], c[1], 12 * S, 12 * S, 0, 14), PAL["roda"])
            k.dot(c[0], c[1], 4 * S, _rgba("#FFFFFF"))
    elif name in ("escova", "escova_pasta"):
        # deitada, apontando para TRÁS do punho (para a boca quando a mão está ao lado do rosto); cerdas para cima
        shape(k, Q([(22, -6), (-38, -6), (-38, 6), (22, 6)]), PAL["escova"], smooth=False)
        shape(k, Q([(-40, -6), (-64, -6), (-64, -24), (-40, -24)]), "#FFFFFF", line="#B8C4D0", smooth=False)
        if name == "escova_pasta":                          # pasta do tamanho de um grão de feijão em cima das cerdas
            shape(k, Q([(-62, -24), (-57, -34), (-47, -34), (-42, -24)]), "#7FD3F7", line="#3E9FD6")
    elif name == "escova_guitarra":                         # escova gigante segurada como guitarra (cabo na diagonal)
        def g(px, py):
            a = -0.62                                       # cabo sobe para a frente
            return q(px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a))
        shape(k, [g(-40, -12), g(150, -12), g(150, 12), g(-40, 12)], PAL["escova"], smooth=False)
        shape(k, [g(150, -16), g(196, -16), g(196, 10), g(150, 10)], "#FFFFFF", line="#B8C4D0", smooth=False)
        for j in range(4):                                  # "cordas" (listrinhas brancas no cabo)
            ln(k, [g(-30 + j * 8, -3), g(140, -3 + j * 2)], "#FFFFFF", w=LINE * 0.45)
        shape(k, ellipse_pts(*g(-30, 0), 26 * S, 22 * S, -0.62, 18), "#FF8A1F")     # corpo da "guitarra" (adesivo de estrela)
        _estrela(k, *g(-30, 0), 16 * S, "#FFD23F")
    elif name == "baqueta":                                # baqueta de bateria: madeira clara, pontinha redonda, apontando para a frente/baixo
        a = 0.55
        def g(px, py):
            return q(px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a))
        shape(k, [g(-14, -5), g(70, -4), g(70, 4), g(-14, 5)], "#E8C49A", line="#B8874E", smooth=False)
        shape(k, ellipse_pts(*g(74, 0), 7 * S, 7 * S, 0, 12), "#F4D9B4", line="#B8874E")
    elif name == "baqueta_a4":                             # A4: baqueta na DIREÇÃO do antebraço (cada mão aponta para o seu tambor)
        a = (ang if ang is not None else 0.55) + 0.25 * (1 if math.cos(ang or 0) >= 0 else -1)
        ca, sa = math.cos(a), math.sin(a)
        def g(px, py):
            return (hx + (px * ca - py * sa) * S, hy + (px * sa + py * ca) * S)
        shape(k, [g(-12, -5), g(78, -4), g(78, 4), g(-12, 5)], "#E8C49A", line="#B8874E", smooth=False)
        shape(k, ellipse_pts(*g(82, 0), 7 * S, 7 * S, 0, 12), "#F4D9B4", line="#B8874E")
    elif name == "saxofone":                               # saxofone dourado: boquilha na boca, corpo descendo, campana virada para cima
        ouro, ol = "#FFC93C", "#C9921E"
        ln(k, Q([(14, -58), (6, -46), (0, -30)]), "#2E2E3A", w=LINE * 2.2)                    # boquilha
        _capsula(k, q(0, -30), q(-4, 40), 9 * S, ouro, ol)                                      # corpo
        _capsula(k, q(-4, 40), q(14, 58), 10 * S, ouro, ol)                                     # curva de baixo
        _capsula(k, q(14, 58), q(30, 30), 11 * S, ouro, ol)                                     # sobe para a campana
        shape(k, ellipse_pts(*q(33, 18), 16 * S, 9 * S, -0.5, 18), ouro, line=ol)               # campana
        k.shape(ellipse_pts(*q(33, 18), 10 * S, 5 * S, -0.5, 14), fill=_rgba("#8A5A12"), line=0)
        for j in range(4):                                                                       # chaves
            shape(k, ellipse_pts(*q(-2 + j * 0.3, -14 + j * 13), 3.5 * S, 3.5 * S, 0, 10), "#FFF1B0", line=ol)
    elif name in ("limao", "limao_mordido"):              # 27: limãozinho (oval verde-limão com biquinhos e folhinha)
        x, y = q(0, -40)
        r = 30 * S
        shape(k, [(x - r * 1.25, y), (x - r * 1.05, y - r * 0.45), (x - r * 0.4, y - r * 0.92), (x + r * 0.4, y - r * 0.92),
                  (x + r * 1.05, y - r * 0.45), (x + r * 1.25, y), (x + r * 1.05, y + r * 0.45), (x + r * 0.4, y + r * 0.92),
                  (x - r * 0.4, y + r * 0.92), (x - r * 1.05, y + r * 0.45)], "#B8E04A", line="#6E9A1E")
        shape(k, ellipse_pts(x + r * 0.35 * f, y - r * 1.05, r * 0.5, r * 0.22, -0.5 * f, 12), "#3FAE3A", line="#2A7A28")
        k.shape(ellipse_pts(x - r * 0.45, y - r * 0.35, r * 0.28, r * 0.14, -0.4, 10), fill=_rgba("#FFFFFF", 0.7), line=0)
        if name == "limao_mordido":                         # mordida: meia-lua clara com gominhos
            bx = x + r * 0.95 * f
            shape(k, ellipse_pts(bx, y, r * 0.55, r * 0.62, 0, 16), "#F4F7C0", line="#C9D46A")
            for a_ in (-0.9, 0.0, 0.9):
                ln(k, [(bx, y), (bx + math.cos(a_ + (0 if f > 0 else math.pi)) * r * 0.45, y + math.sin(a_) * r * 0.5)], "#D7DF8A", w=LINE * 0.6)
    elif name == "limonada":                               # 27: copo de limonada com canudinho e rodela de limão
        shape(k, Q([(-24, -64), (24, -64), (18, 16), (-18, 16)]), PAL["vidro"], line="#7FB6DB", alpha=0.9, smooth=False)
        shape(k, Q([(-21, -44), (21, -44), (17, 12), (-17, 12)]), "#F2F58A", line="#C9CC4A", smooth=False)
        for dx, dy in ((-8, -20), (7, -6), (-3, 4)):
            k.dot(*q(dx, dy), 3.5, _rgba("#FFFFFF", 0.8))
        ln(k, Q([(6, -44), (14, -92), (28, -100)]), "#3FAE3A", w=LINE * 1.3)
        cx_, cy_ = q(-22, -62)
        shape(k, ellipse_pts(cx_, cy_, 17 * S, 17 * S, 0, 18), "#D5F07A", line="#6E9A1E")
        for a_ in range(0, 360, 60):
            ln(k, [(cx_, cy_), (cx_ + math.cos(math.radians(a_)) * 13 * S, cy_ + math.sin(math.radians(a_)) * 13 * S)], "#9CC43A", w=LINE * 0.5)
    elif name == "suco":                                   # copinho de suco de uva com canudinho
        shape(k, Q([(-22, -60), (22, -60), (17, 16), (-17, 16)]), PAL["vidro"], line="#7FB6DB", alpha=0.9, smooth=False)
        shape(k, Q([(-19, -40), (19, -40), (16, 12), (-16, 12)]), "#9B4FD1", line="#7A3AAE", smooth=False)
        ln(k, Q([(8, -40), (14, -84), (26, -92)]), "#FF5A8A", w=LINE * 1.2)
    elif name in ("fatia_bolo", "fatia_grande"):           # fatia de bolo vista de lado: base reta, topo inclinado com casquinha
        g = 1.45 if name == "fatia_grande" else 1.0
        shape(k, Q([(-40 * g, 6), (40 * g, 6), (40 * g, -54 * g), (-40 * g, -26 * g)]), "#F7C948", line="#C99A2A", smooth=False)
        shape(k, Q([(-40 * g, -26 * g), (40 * g, -54 * g), (40 * g, -64 * g), (-40 * g, -36 * g)]), "#D9902E", line="#B5741F", smooth=False)
        for dx, dy in ((-20, -10), (6, -24), (22, -12), (-4, -4)):
            k.dot(*q(dx * g, dy * g), 3, _rgba("#E0A93A"))
    elif name == "sombrinha":
        ln(k, Q([(0, 20), (0, -110)]), "#534946", w=LINE * 1.1)
        cx, cy = q(0, -110)
        R = 70 * S
        n = len(SOMBRINHA)
        for j in range(n):
            a0, a1 = math.pi + j * math.pi / n, math.pi + (j + 1) * math.pi / n
            pts = [(cx, cy)] + [(cx + R * math.cos(a0 + (a1 - a0) * u / 6), cy + R * 0.62 * math.sin(a0 + (a1 - a0) * u / 6))
                                for u in range(7)]
            shape(k, pts, SOMBRINHA[j], smooth=False)
        k.dot(cx, cy - R * 0.62, 7, _rgba("#534946"))
    elif name == "apito":                                   # apito de escola de samba (amarelo) com cordinha
        shape(k, Q([(-6, -26), (30, -26), (34, -10), (30, 6), (-6, 6)]), "#FFD21F", line="#C99A1A", smooth=False)
        shape(k, Q([(-30, -20), (-6, -20), (-6, 0), (-30, 0)]), "#FFD21F", line="#C99A1A", smooth=False)
        k.dot(*q(14, -10), 7, _rgba("#534946"))
        ln(k, Q([(30, -8), (52, 12), (40, 36)]), "#E9545D", w=LINE * 0.9)
    elif name == "estrela_natal":                           # estrela da ponta da árvore, segura no alto
        cx, cy = q(0, -46)
        pts = [(cx + math.cos(-math.pi / 2 + j * math.pi / 5) * (44 if j % 2 == 0 else 19) * S,
                cy + math.sin(-math.pi / 2 + j * math.pi / 5) * (44 if j % 2 == 0 else 19) * S) for j in range(10)]
        shape(k, pts, "#FFD21F", line="#C99A1A", smooth=False)
    elif name == "presente":                                # Fofolucos 12: caixinha de presente com fita e laço
        shape(k, Q([(-40, -78), (40, -78), (40, -4), (-40, -4)]), "#E9545D", line="#A82E36", smooth=False)
        shape(k, Q([(-8, -78), (8, -78), (8, -4), (-8, -4)]), "#FFD23F", line="#C99A1A", smooth=False)
        shape(k, Q([(-40, -48), (40, -48), (40, -34), (-40, -34)]), "#FFD23F", line="#C99A1A", smooth=False)
        for sx in (-1, 1):
            shape(k, ellipse_pts(*q(sx * 18, -88), 18 * S, 11 * S, 0, 14), "#FFD23F", line="#C99A1A")
    elif name in ("picole", "palito_melado"):               # Laurinha 40: PICOLÉ DE MORANGO no palito / só o palito melado
        def q(px, py, _q=q):                                  # 3/4 do tamanho: na mão ele não cobre a carinha
            return _q(px * 0.75, py * 0.75)

        def Q(pts):
            return [q(*p) for p in pts]
        box(k, *q(-7, -36), *q(7, 26), "#E8C27A", line="#B98A3E", r=5)
        if name == "picole":
            shape(k, Q([(-30, -130), (-22, -142), (22, -142), (30, -130), (30, -30), (-30, -30)]), "#FF6F91", line="#C93D62")
            shape(k, Q([(-30, -130), (-22, -142), (22, -142), (30, -130), (30, -110), (-30, -110)]), "#FFB3C6", line="#C93D62")
            for dx, dy in ((-12, -80), (10, -64), (-4, -50)):              # sementinhas de morango
                k.dot(*q(dx, dy), 2.4 * S, _rgba("#FFE3EA"))
        else:
            shape(k, Q([(-9, -40), (9, -40), (8, -26), (2, -12), (-2, -26)]), "#F2577A", line="#C93D62")   # um pingo de suco
    elif name == "sininho":                                 # Fofolucos 12: sininho dourado de Natal (plim, plim!)
        shape(k, Q([(-30, -14), (-24, -50), (-12, -72), (12, -72), (24, -50), (30, -14), (36, -4), (-36, -4)]), "#FFC83D",
              line="#C99A1A")
        shape(k, ellipse_pts(*q(0, 4), 10 * S, 10 * S, 0, 12), "#C99A1A", line="#8A6A10")
        shape(k, ellipse_pts(*q(0, -80), 8 * S, 8 * S, 0, 12), "#E9545D", line="#A82E36")
    elif name in ("pamonha", "pamonha_aberta", "pamonha_chocolate"):   # Laurinha 38: a pamonha na palha do milho
        palha, esc_ = "#8CCB5E", "#5E9A3A"
        shape(k, Q([(-34, -60), (34, -60), (40, -10), (0, 6), (-40, -10)]), palha, line=esc_)
        for dx in (-14, 14):
            ln(k, Q([(dx, -58), (dx * 1.2, -6)]), esc_, w=LINE * 0.7)
        if name == "pamonha":
            ln(k, Q([(-36, -34), (36, -34)]), "#E8D9A8", w=LINE * 1.4)                       # amarradinha de palha
        else:
            recheio = "#FFE07A" if name == "pamonha_aberta" else "#8A5A3C"
            shape(k, Q([(-22, -84), (22, -84), (28, -46), (-28, -46)]), recheio, line=dark(recheio, 0.8))
            for dx in (-30, 30):                                                               # a palha aberta pros lados
                shape(k, Q([(dx * 0.6, -50), (dx * 1.5, -92), (dx * 1.1, -40)]), palha, line=esc_, smooth=False)
            if name == "pamonha_chocolate":
                for dx, dy in ((-8, -74), (10, -64)):
                    shape(k, ellipse_pts(*q(dx, dy), 5 * S, 4 * S, 0, 8), "#5C3A24", line=None)
    elif name == "jilo":                                    # Laurinha 38: jiló (verde, amargo… "dessa eu não quero!")
        shape(k, ellipse_pts(*q(0, -34), 24 * S, 30 * S, 0, 16), "#7DBA4A", line="#4E8A2A")
        shape(k, Q([(-8, -64), (8, -64), (0, -74)]), "#4E8A2A", line=None, smooth=False)
    elif name == "milho":                                   # Laurinha 38: espiga de milho com folhas
        shape(k, ellipse_pts(*q(0, -60), 20 * S, 52 * S, 0, 18), "#FFD84A", line="#D9A520")
        for j in range(4):
            ln(k, Q([(-14, -96 + j * 22), (14, -96 + j * 22)]), "#E6B532", w=LINE * 0.6)
        for sx in (-1, 1):
            shape(k, Q([(sx * 4, -10), (sx * 30, -70), (sx * 20, -110), (sx * 10, -60)]), "#6DBE4A", line="#4E8A2A")
    elif name == "sorvete":                                 # casquinha com bola de morango
        shape(k, Q([(-22, -40), (22, -40), (0, 30)]), "#E8B27A", line="#B5741F", smooth=False)
        shape(k, [q(x, y) for x, y in [(-30, -40), (-26, -70), (0, -86), (26, -70), (30, -40)]], "#FF9AC8", line="#E0609A")
    elif name == "sapato":                                  # tênis seguro pela mão (para calçar)
        shape(k, Q([(-40, -10), (-6, -34), (14, -30), (24, -6), (44, 0), (46, 14), (-40, 14)]), "#3C8BF0", line="#1F5FB8", smooth=False)
        box(k, *q(-42, 10), *q(48, 22), "#FFFFFF", line="#9FB3C8", r=6) if f > 0 else box(k, *q(48, 10), *q(-42, 22), "#FFFFFF", line="#9FB3C8", r=6)
        ln(k, Q([(-14, -22), (6, -18)]), "#FFFFFF", w=LINE * 0.9)
        ln(k, Q([(-6, -14), (12, -10)]), "#FFFFFF", w=LINE * 0.9)


def _banana_lado(u0, u1, n, w0=22.0, comp=118.0, curva=30.0, k_w=1.0):
    """Contorno de uma banana entre as frações u0..u1 do comprimento: linha central curva + largura que afina nas pontas."""
    import math as _m
    esq, dir_ = [], []
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        cx, cy = curva * _m.sin(_m.pi * u), -comp * u
        dx, dy = curva * _m.pi * _m.cos(_m.pi * u), -comp
        L = _m.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        w = (w0 * max(0.0, _m.sin(_m.pi * u)) ** 0.6 + 3) * k_w
        esq.append((cx + nx * w, cy + ny * w))
        dir_.append((cx - nx * w, cy - ny * w))
    return esq, dir_


def _banana(k: Ink, Q, q, descascada: bool) -> None:
    """Banana clássica de desenho: comprida, curvada, cabinho embaixo (na mão) e pontinha marrom em cima.
    Mordida = descascada: fruta creme com mordida + 3 cascas caindo para os lados."""
    if not descascada:
        esq, dir_ = _banana_lado(0.0, 1.0, 20, w0=17)
        shape(k, Q(esq + dir_[::-1]), PAL["banana"], line="#D8A21E")
        c_esq, c_dir = _banana_lado(0.12, 0.9, 14, k_w=0.0)
        ln(k, Q([((a[0] + b[0]) / 2 + 6, (a[1] + b[1]) / 2) for a, b in zip(c_esq, c_dir)]), "#E8B92E", w=LINE * 0.8)
        shape(k, Q([(-5, 2), (5, 2), (4, 18), (-4, 18)]), PAL["banana_ponta"], smooth=False)       # cabinho
        tip = q(*_banana_lado(1.0, 1.0, 1)[0][0])
        k.dot(tip[0], tip[1], 5, _rgba(PAL["banana_ponta"]))
        return
    # fruta (creme) com mordida no alto
    esq, dir_ = _banana_lado(0.3, 0.86, 12, k_w=0.72)
    fruta = esq + dir_[::-1]
    shape(k, Q(fruta), "#FFF3C4", line="#E2C77A")
    topo = ((esq[-1][0] + dir_[-1][0]) / 2, (esq[-1][1] + dir_[-1][1]) / 2)
    for dx in (-7, 7):                                                     # topo arredondado da mordida
        k.dot(*q(topo[0] + dx, topo[1] + 2), 9 * ITEM_SCALE, _rgba("#FFF3C4"))
    ln(k, Q([(topo[0] - 14, topo[1] + 6), (topo[0] - 7, topo[1] - 2), (topo[0], topo[1] + 6), (topo[0] + 7, topo[1] - 2),
             (topo[0] + 14, topo[1] + 6)]), "#E2C77A", w=LINE * 0.8)
    # casca de baixo + 3 abas caindo
    esq, dir_ = _banana_lado(0.0, 0.42, 8)
    shape(k, Q(esq + dir_[::-1]), PAL["banana"], line="#D8A21E")
    base_y = esq[-1][1]
    cx = (esq[-1][0] + dir_[-1][0]) / 2
    for lado, ang in ((-1, 0.9), (0, 0.0), (1, 0.9)):
        if lado == 0:
            pts = [(cx - 8, base_y + 2), (cx + 8, base_y + 2), (cx + 6, base_y - 30), (cx, base_y - 40), (cx - 6, base_y - 30)]
        else:
            pts = [(cx + lado * 6, base_y + 2), (cx + lado * 20, base_y - 4), (cx + lado * 40, base_y + 22),
                   (cx + lado * 44, base_y + 40), (cx + lado * 30, base_y + 30), (cx + lado * 14, base_y + 12)]
        shape(k, Q(pts), PAL["banana"], line="#D8A21E")
    shape(k, Q([(-5, 2), (5, 2), (4, 18), (-4, 18)]), PAL["banana_ponta"], smooth=False)


# ───────────────────────── objetos de cena ─────────────────────────

class _Prop(Character):
    def __init__(self, cid, name, canvas, anchor, height, defaults):
        super().__init__(id=cid, name=name, canvas=canvas, anchor=anchor, height=height,
                         defaults={"turn": 0.0, "hidden": 0.0, **defaults})

    def draw(self, ink: Ink, P: dict) -> None:
        global SEM_CONTORNO
        if P.get("hidden", 0) > 0.5:
            return
        SEM_CONTORNO = P.get("sem_contorno", 0.0) > 0.5
        try:
            self.paint(ink, P)
        finally:
            SEM_CONTORNO = False


class Janela(_Prop):
    """Janela de parede com duas folhas que ABREM (canal `abre` 0→1) e faixa de luz entrando."""

    def __init__(self):
        super().__init__("janela", "Janela", (900, 560), (450, 520), 400, {"abre": 0.0, "luz": 0.0, "noite": 0.0})

    def paint(self, k, P):
        W2, Hh = 170, 340
        shape(k, [(-W2 - 22, 22), (W2 + 22, 22), (W2 + 22, -Hh - 22), (-W2 - 22, -Hh - 22)], PAL["moldura"], line="#C9D6E0", smooth=False)
        noite = P.get("noite", 0.0) > 0.5
        shape(k, [(-W2, 0), (W2, 0), (W2, -Hh), (-W2, -Hh)], "#2B3A78" if noite else PAL["ceu"], smooth=False)
        if noite:                                                  # céu de noite: lua e estrelinhas
            shape(k, ellipse_pts(60, -240, 56, 56, 0, 28), "#FFF3B0", line="#E0C860")
            shape(k, ellipse_pts(84, -258, 48, 48, 0, 28), "#2B3A78", line="#2B3A78")
            for sx, sy, r in ((-100, -280, 12), (-40, -120, 9), (110, -90, 10), (-120, -60, 8)):
                _estrela(k, sx, sy, r, "#FFF3B0")
        for cx, cy, s in (() if noite else ((-70, -250, 0.9), (80, -150, 0.7))):      # nuvens vistas pela janela
            p = skia.Path()
            for dx, dy, r in ((-40, 6, 28), (-10, -10, 36), (24, -4, 32), (46, 8, 24)):
                p.addCircle(cx + dx * s, cy + dy * s, r * s)
            k.c.drawPath(p, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, 1)))
        a = max(0.0, min(1.0, P["abre"]))
        th = a * math.pi * 0.92
        for side in (-1, 1):                                       # folhas: giram nas dobradiças das laterais
            hx = side * W2
            far = hx - side * W2 * math.cos(th)
            dh = 18 * math.sin(th)
            pts = [(hx, 0), (hx, -Hh), (far, -Hh - dh * (1 if side > 0 else 1)), (far, dh)]
            shape(k, pts, P.get("cor", PAL["folha_janela"]), smooth=False)
            mx = (hx + far) / 2
            if abs(far - hx) > 30:
                ln(k, [(mx, -Hh * 0.2), (mx, -Hh * 0.8)], dark(PAL["folha_janela"]), w=LINE * 0.8)
        box(k, -W2 - 40, 8, W2 + 40, 32, PAL["moldura"], line="#C9D6E0", r=8)       # peitoril
        luz = max(0.0, min(1.0, P["luz"]))
        if luz > 0.02:
            k.shape([(-W2, 0), (W2, 0), (W2 + 220, 420), (-W2 + 60, 420)], fill=_rgba(PAL["luz"], 0.35 * luz), line=0)


class Cama(_Prop):
    """Cama vista de frente: cabeceira, colchão e travesseiro (fica ATRÁS do personagem; o lençol vem na frente).
    Laurinha 43 ("Arruma o Quarto!"): `bagunca` 0→1 = brinquedos escondidos debaixo da cama aparecendo pelas bordas;
    `sobe` 0→1 = a pilha de brinquedos escondidos LEVANTA a cama (até ~330 u); `treme` = fase do tremelique;
    `lanche` 1 = sanduíche esquecido em cima do colchão."""

    def __init__(self):
        super().__init__("cama", "Cama", (1000, 940), (500, 900), 420,
                         {"pula": 0.0, "bagunca": 0.0, "sobe": 0.0, "treme": 0.0, "lanche": 0.0})

    def paint(self, k, P):
        cor = P.get("cor", PAL["madeira"])
        pula = max(-0.5, min(1.0, P.get("pula", 0.0)))           # Fofolucos 17: o colchão AFUNDA quando o Zuzu pula (−: estufa)
        sobe = max(0.0, min(1.0, P.get("sobe", 0.0)))
        bag = max(0.0, min(1.0, P.get("bagunca", 0.0)))
        tr = P.get("treme", 0.0)
        L = 330.0 * sobe
        if L > 4:                                                  # a pilha de brinquedos que levanta a cama
            _pilha_brinquedos(k, L)
        elif bag > 0.02:                                           # escondidos, mas aparecendo pelas bordas
            _bagunca_bordas(k, bag)
        k.c.save()
        k.c.translate(6.0 * math.sin(tr * 2 * math.pi) * (sobe > 0.02 or bag > 0.5), -L)
        shape(k, [(-300, 0), (-300, -330), (-220, -400), (220, -400), (300, -330), (300, 0)], cor)
        box(k, -320, -150 + 24 * pula, 320, -40, PAL["colchao"], line="#C9D6E0", r=24)
        box(k, -200, -230 + 30 * pula, 40, -140 + 24 * pula, PAL["travesseiro"], line="#E2D3A6", r=40)
        if P.get("lanche", 0.0) > 0.5:
            _sanduiche(k, 170, -176 + 24 * pula, 1.9)
        for x in (-280, 280):
            box(k, x - 18, -40, x + 18, 0, cor, r=6)
        k.c.restore()


def _piao(k: Ink, x: float, y: float, u: float, fase: float) -> None:
    """Pião de madeira listrado (corpo de gota de ponta pra baixo); `fase` desliza as listras (girando)."""
    corpo = [(x - 30 * u, y - 14 * u), (x - 24 * u, y - 30 * u), (x, y - 36 * u), (x + 24 * u, y - 30 * u),
             (x + 30 * u, y - 14 * u), (x + 16 * u, y + 14 * u), (x + 3 * u, y + 30 * u), (x - 3 * u, y + 30 * u),
             (x - 16 * u, y + 14 * u)]
    shape(k, corpo, "#E9545D")
    off = (fase % 1.0) * 24 * u
    for j in range(-2, 3):                                         # listras verticais que andam (giro)
        sx = x - 30 * u + off + j * 24 * u + 12 * u
        if x - 26 * u < sx < x + 26 * u:
            ln(k, [(sx, y - 28 * u), (sx * 0.55 + x * 0.45, y + 18 * u)], "#FFD23F", w=LINE * 1.8)
    ln(k, [(x - 29 * u, y - 14 * u), (x + 29 * u, y - 14 * u)], "#3E7BD6", w=LINE * 2.2)
    box(k, x - 5 * u, y - 50 * u, x + 5 * u, y - 34 * u, "#C98A4E", r=3 * u)                       # cabinho
    ln(k, [(x + 2 * u, y + 30 * u), (x, y + 40 * u)], "#5E6A76", w=LINE * 1.4)                    # ponta


def _sanduiche(k: Ink, x: float, y: float, u: float) -> None:
    """Sanduíche (pão, alface, queijo, tomate, pão) visto de lado."""
    shape(k, [(x - 34 * u, y + 10 * u), (x + 34 * u, y + 10 * u), (x + 32 * u, y + 20 * u), (x - 32 * u, y + 20 * u)],
          "#F2B95E", smooth=False)                                                                  # pão de baixo
    shape(k, [(x - 30 * u, y + 2 * u), (x + 30 * u, y + 2 * u), (x + 30 * u, y + 10 * u), (x - 30 * u, y + 10 * u)],
          "#E9545D", smooth=False)                                                                  # tomate
    shape(k, [(x - 34 * u, y - 4 * u), (x + 34 * u, y - 4 * u), (x + 26 * u, y + 8 * u), (x + 4 * u, y + 4 * u),
              (x - 22 * u, y + 9 * u)], "#FFD23F", smooth=False)                                    # queijo pingando
    pts = [(x - 38 * u + 76 * u * i / 8, y - 6 * u + (5 * u if i % 2 else -1 * u)) for i in range(9)]
    shape(k, pts + [(x + 36 * u, y - 10 * u), (x - 36 * u, y - 10 * u)], "#6CC24A", smooth=False)  # alface
    shape(k, [(x - 34 * u, y - 10 * u), (x - 32 * u, y - 26 * u), (x - 14 * u, y - 34 * u), (x + 14 * u, y - 34 * u),
              (x + 32 * u, y - 26 * u), (x + 34 * u, y - 10 * u)], "#F2B95E")                       # pão de cima
    for gx, gy in ((-14, -24), (2, -28), (16, -22)):                                                # gergelim
        shape(k, ellipse_pts(x + gx * u, y + gy * u, 3 * u, 1.8 * u, 0.3, 8), "#FFF6D6", line=None)


def _item_grande(k: Ink, nome: str, x: float, y: float, tam: float, ang: float = 0.0) -> None:
    """um objeto de mão desenhado SOLTO e maior (linha do contorno igual: só a escala do desenho muda)."""
    global ITEM_SCALE
    velho = ITEM_SCALE
    ITEM_SCALE = velho * tam
    try:
        if ang:
            k.c.save()
            k.c.rotate(math.degrees(ang), x, y - 30 * tam)
        draw_item(k, nome, (x, y))
        if ang:
            k.c.restore()
    finally:
        ITEM_SCALE = velho


def _pilha_brinquedos(k: Ink, L: float) -> None:
    """o monte de tudo que foi escondido debaixo da cama, da altura L (a cama fica em cima)."""
    t = L / 330.0
    for cx, cy, rx, ry, cor in ((-230, 0.30, 120, 0.34, "#FF8CC6"), (210, 0.32, 130, 0.36, "#9FDCCB"),
                                (-40, 0.55, 170, 0.46, "#FFD23F"), (-170, 0.72, 110, 0.28, "#B98CFF"),
                                (140, 0.74, 120, 0.28, "#FF9F5A"), (0, 0.86, 150, 0.16, "#7FC8F8"),
                                (-10, 0.16, 300, 0.18, "#C5A3FF")):                             # roupas amontoadas
        shape(k, ellipse_pts(cx, -L * cy, rx, max(14.0, L * ry), 0, 26), cor, line=dark(cor))
    _item_grande(k, "ursinho", -210, -L * 0.30 + 40, 1.5 * max(0.5, t), -0.3)
    _item_grande(k, "carrinho", 150, -L * 0.18 + 20, 1.4 * max(0.5, t), 0.2)
    _item_grande(k, "livrinho", 40, -L * 0.55 + 30, 1.3 * max(0.5, t), 0.15)
    _item_grande(k, "piao", -60, -L * 0.15 + 30, 1.3 * max(0.5, t), -0.4)
    shape(k, ellipse_pts(250, -L * 0.45, 46 * max(0.5, t), 46 * max(0.5, t), 0, 24), PAL["bola"])
    ln(k, [(250 - 46 * max(0.5, t), -L * 0.45), (250 + 46 * max(0.5, t), -L * 0.45)], "#FFFFFF", w=LINE * 1.4)
    _meia_mini(k, -120, -L * 0.62, 0.9 * max(0.5, t), 0.5)


def _meia_mini(k: Ink, x: float, y: float, u: float, ang: float) -> None:
    k.c.save()
    k.c.rotate(math.degrees(ang), x, y)
    pts = [(-30, -80), (14, -80), (14, -30), (60, -18), (68, 0), (60, 10), (-22, 10), (-34, -10)]
    shape(k, [(x + px * u, y + py * u) for px, py in pts], "#FFFFFF", line="#C9D6E0")
    shape(k, [(x - 31 * u, y - 72 * u), (x + 15 * u, y - 72 * u), (x + 15 * u, y - 62 * u), (x - 31 * u, y - 62 * u)],
          "#3C8BF0", smooth=False)
    k.c.restore()


def _bagunca_bordas(k: Ink, b: float) -> None:
    """escondido debaixo da cama… mas aparecendo: meia pendurada na esquerda, carrinho e bola saindo pela direita."""
    _meia_mini(k, -330 - 40 * b, -20, 1.1, -1.2)
    _item_grande(k, "carrinho", 330 + 50 * b, 4, 1.25)
    if b > 0.5:
        shape(k, ellipse_pts(-330 - 10 * b, -36, 40, 40, 0, 20), PAL["bola"])
        _item_grande(k, "piao", 250 + 120 * b, 8, 1.1, 0.5)


class Lencol(_Prop):
    """Lençol na frente do personagem deitado/sentado. `arrumado` 0 = amarrotado → 1 = esticado."""

    def __init__(self):
        super().__init__("lencol", "Lençol", (900, 400), (450, 360), 200, {"arrumado": 1.0})

    def paint(self, k, P):
        a = max(0.0, min(1.0, P["arrumado"]))
        top = []
        for i in range(17):
            u = i / 16
            x = -330 + 660 * u
            onda = (1 - a) * 26 * math.sin(u * math.pi * 5.0) + (1 - a) * 18 * math.sin(u * math.pi * 2.3 + 1)
            top.append((x, -190 + onda))
        pts = top + [(340, -40), (300, 0), (-300, 0), (-340, -40)]
        shape(k, pts, P.get("cor", PAL["lencol"]))
        for j in range(3):                                         # listras do lençol
            y = -140 + j * 46
            ln(k, [(-300, y + (1 - a) * 10 * math.sin(j)), (300, y - (1 - a) * 10 * math.sin(j + 1))], PAL["lencol2"], w=LINE * 1.6)
        ln(k, [(-320, -170 + (1 - a) * 10), (320, -170 - (1 - a) * 6)], "#FFFFFF", w=LINE * 2.4)    # dobra branca


class Mesa(_Prop):
    """Mesa com toalha (fica NA FRENTE do personagem; esconde as pernas)."""

    def __init__(self):
        super().__init__("mesa", "Mesa", (900, 360), (450, 330), 260, {"tom": 0.0})

    TONS = (None, "#FFC93C", "#B98CFF")       # `tom` 0 vermelho (padrão) · 1 amarelo (Fofolucos 09: o Nhoque coral some no vermelho) · 2 lilás

    def paint(self, k, P):
        t = int(round(max(0, min(len(self.TONS) - 1, P.get("tom", 0.0)))))
        cor = P.get("cor", self.TONS[t] or PAL["mesa"])
        for x in (-250, 250):
            box(k, x - 16, -200, x + 16, 0, PAL["madeira"], r=6)
        box(k, -320, -240, 320, -190, PAL["toalha"], line="#C9D6E0", r=10)
        shape(k, [(-320, -200), (320, -200), (300, -110), (-300, -110)], cor, smooth=False)
        for x in range(-280, 300, 70):                             # barrado da toalha
            k.dot(x, -150, 9, _rgba("#FFFFFF"))


class Espelho(_Prop):
    def __init__(self):
        super().__init__("espelho", "Espelho", (500, 640), (250, 600), 520, {"brilho": 0.0})

    def paint(self, k, P):
        shape(k, ellipse_pts(0, -300, 170, 230, 0, 32), P.get("cor", "#FFD23F"))
        shape(k, ellipse_pts(0, -300, 140, 200, 0, 32), PAL["espelho"], line="#7FB6DB")
        ln(k, [(-70, -400), (-30, -440)], "#FFFFFF", w=LINE * 1.6)
        ln(k, [(-90, -350), (-30, -410)], "#FFFFFF", w=LINE * 1.6)
        if P["brilho"] > 0.05:
            _estrela(k, 90, -420, 30 * P["brilho"], "#FFFFFF")


class CaixaBrinquedos(_Prop):
    """Caixa de brinquedos; `carrinho` 1 = o carrinho aparece guardado lá dentro."""

    def __init__(self):
        super().__init__("caixa_brinquedos", "Caixa de brinquedos", (600, 400), (300, 360), 220, {"carrinho": 0.0})

    def paint(self, k, P):
        shape(k, ellipse_pts(-80, -210, 54, 54, 0, 24), PAL["bola"])
        ln(k, [(-130, -210), (-30, -210)], "#FFFFFF", w=LINE * 1.4)
        if P["carrinho"] > 0.5:
            draw_item(k, "carrinho", (70, -200))
        box(k, -200, -190, 200, 0, PAL["caixa"], r=14)
        box(k, -214, -206, 214, -170, dark(PAL["caixa"], 0.92), r=10)
        _estrela(k, 0, -90, 44, "#FFFFFF")


class Sol(_Prop):
    """Sol com carinha (personagem-objeto): raios giram (`giro`), pisca (`lid`), acena com a mãozinha (`aceno`)."""

    def __init__(self):
        super().__init__("sol", "Sol", (760, 760), (380, 720), 600,
                         {"giro": 0.0, "aceno": 0.0, "boca": 0.0, "lid": 0.0})

    def paint(self, k, P):
        cx, cy, R = 0, -340, 190
        g = P["giro"]
        for j in range(12):
            a = g + j * math.pi / 6
            b1, b2 = a - 0.16, a + 0.16
            pts = [(cx + R * 1.08 * math.cos(b1), cy + R * 1.08 * math.sin(b1)), (cx + R * 1.55 * math.cos(a), cy + R * 1.55 * math.sin(a)),
                   (cx + R * 1.08 * math.cos(b2), cy + R * 1.08 * math.sin(b2))]
            shape(k, pts, PAL["sol_raio"], smooth=False)
        shape(k, ellipse_pts(cx, cy, R, R, 0, 40), PAL["sol"])
        for s in (-1, 1):                                          # bochechas
            k.shape(ellipse_pts(cx + s * 110, cy + 40, 32, 26, 0, 16), fill=_rgba(PAL["bochecha"], 0.8), line=0)
        lid = P["lid"]
        for s in (-1, 1):                                          # olhos
            ex, ey = cx + s * 62, cy - 30
            if lid > 0.5:
                ln(k, [(ex - 22, ey), (ex, ey - 14), (ex + 22, ey)], "#5C3A10", w=LINE * 1.2)
            else:
                shape(k, ellipse_pts(ex, ey, 24, 30, 0, 18), "#FFFFFF", line="#5C3A10")
                k.dot(ex + 4, ey + 6, 10, _rgba("#000000"))
        b = P["boca"]
        if b < 0.15:
            ln(k, [(cx - 50, cy + 50), (cx, cy + 82), (cx + 50, cy + 50)], "#5C3A10", w=LINE * 1.3)
        else:
            shape(k, [(cx - 54, cy + 48), (cx + 54, cy + 48), (cx + 30, cy + 48 + 60 * b), (cx - 30, cy + 48 + 60 * b)],
                  "#8A2E2E", line="#5C3A10")
        ac = P["aceno"]
        if ac > 0.01:                                              # mãozinha acenando ao lado
            sh = (cx + R * 0.95, cy + 30)
            ang = -0.6 - 0.5 * math.sin(ac * math.pi * 4)
            hand = (sh[0] + 120 * math.cos(ang), sh[1] + 120 * math.sin(ang))
            ln(k, [sh, hand], "#D9A11E", w=LINE * 2.2)
            for d in (-0.6, 0.0, 0.6):
                ln(k, [hand, (hand[0] + 22 * math.cos(ang + d), hand[1] + 22 * math.sin(ang + d))], "#D9A11E", w=LINE * 1.6)


def _estrela(k: Ink, x, y, r, col):
    pts = [(x + math.cos(-math.pi / 2 + j * math.pi / 5) * (r if j % 2 == 0 else r * 0.45),
            y + math.sin(-math.pi / 2 + j * math.pi / 5) * (r if j % 2 == 0 else r * 0.45)) for j in range(10)]
    shape(k, pts, col, line=dark("#FFD23F"), smooth=False)


PROPS = {"janela": Janela, "cama": Cama, "lencol": Lencol, "mesa": Mesa, "espelho": Espelho,
         "caixa_brinquedos": CaixaBrinquedos, "sol": Sol}


# ───────────────────────── marca: logo, botão de inscrição, joinha ─────────────────────────

def _texto(k: Ink, txt: str, x: float, y: float, size: float, cor, contorno=(1, 1, 1, 1), borda: float = 0.16):
    from ..core.config import LIBRARY
    tf = skia.Typeface.MakeFromFile(str(LIBRARY / "fonts" / "Poppins-ExtraBold.ttf"))
    font = skia.Font(tf, size)
    w = font.measureText(txt)
    blob = skia.TextBlob.MakeFromString(txt, font)
    k.c.drawTextBlob(blob, x - w / 2, y, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*contorno), Style=skia.Paint.kStroke_Style,
                                                    StrokeWidth=size * borda, StrokeJoin=skia.Paint.kRound_Join))
    k.c.drawTextBlob(blob, x - w / 2, y, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*cor)))


class Logo(_Prop):
    """Selo do canal em tamanho de vinheta (mesmo desenho do logo do canto): nuvem amarela, borda vermelha,
    LAURINHA (rosa) e 'e Luisinho' (azul). Canais: `escala` (entra pulando), `giro` (balanço leve)."""

    def __init__(self):
        super().__init__("logo", "Logo do canal", (1300, 700), (650, 640), 520, {"escala": 1.0, "giro": 0.0})

    def paint(self, k, P):
        s = max(0.0, P["escala"])
        if s < 0.02:
            return
        k.c.save()
        k.c.translate(0, -300)
        k.c.rotate(math.degrees(P["giro"]))
        k.c.scale(s, s)
        W, H = 1000.0, 380.0
        path = skia.Path()
        r = H * 0.42
        path.addRRect(skia.RRect.MakeRectXY(skia.Rect(-W / 2, -H / 2 + 10, W / 2, H / 2 - 8), r, r))
        for fx, fy, rr in ((-0.32, -0.30, 0.22), (-0.05, -0.38, 0.26), (0.25, -0.30, 0.22)):
            path.addCircle(W * fx, H * fy + 10, H * rr)
        path.setFillType(skia.PathFillType.kWinding)
        k.c.drawPath(path, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*_rgba("#E0342E")), Style=skia.Paint.kStroke_Style,
                                      StrokeWidth=30, StrokeJoin=skia.Paint.kRound_Join))
        k.c.drawPath(path, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*_rgba("#FFD640"))))
        _texto(k, "LAURINHA", 0, H * 0.10, H * 0.40, _rgba("#E83E78"))
        _texto(k, "e Luisinho", 0, H * 0.36, H * 0.25, _rgba("#2E70D2"))
        k.c.restore()


class BotaoInscrever(_Prop):
    """Botão vermelho 'INSCREVA-SE' (canal infantil: sem sininho). `aperta` 0→1 afunda o botão (clique)."""

    def __init__(self):
        super().__init__("botao_inscrever", "Botão inscreva-se", (900, 340), (450, 300), 220, {"aperta": 0.0, "escala": 1.0})

    def paint(self, k, P):
        s = max(0.0, P["escala"]) * (1 - 0.08 * P["aperta"])
        if s < 0.02:
            return
        k.c.save()
        k.c.translate(0, -120)
        k.c.scale(s, s)
        pressed = P["aperta"] > 0.5
        cor = "#9E9E9E" if pressed else "#E0342E"
        box(k, -330, -90, 330, 90, cor, line=dark(cor, 0.75), r=60)
        if pressed:                          # a fonte não tem "✓": o visto é desenhado
            _texto(k, "INSCRITO", -40, 32, 92, _rgba("#FFFFFF"), contorno=_rgba(dark(cor, 0.7)), borda=0.12)
            ln(k, [(215, -4), (240, 26), (285, -34)], "#FFFFFF", w=LINE * 3)
        else:
            _texto(k, "INSCREVA-SE", 0, 32, 92, _rgba("#FFFFFF"), contorno=_rgba(dark(cor, 0.7)), borda=0.12)
        k.c.restore()


class Joinha(_Prop):
    """Joinha (polegar para cima) dentro de um círculo azul. `escala` faz ele 'pular' na tela."""

    def __init__(self):
        super().__init__("joinha", "Joinha", (420, 420), (210, 400), 360, {"escala": 1.0})

    def paint(self, k, P):
        s = max(0.0, P["escala"])
        if s < 0.02:
            return
        k.c.save()
        k.c.translate(0, -180)
        k.c.scale(s, s)
        shape(k, ellipse_pts(0, 0, 160, 160, 0, 40), "#3C8BF0")
        box(k, -70, -10, 40, 90, "#FFFFFF", line="#C9D6E0", r=24)                     # mão
        box(k, -100, -6, -66, 92, "#FFFFFF", line="#C9D6E0", r=12)                    # punho
        shape(k, [(-30, -10), (-36, -88), (-14, -100), (6, -84), (10, -10)], "#FFFFFF", line="#C9D6E0")   # polegar
        for y in (16, 42, 68):
            ln(k, [(-10, y), (36, y)], "#C9D6E0", w=LINE * 0.8)
        k.c.restore()


class Sabonete(_Prop):
    """Sabonete com carinha (objeto-personagem): `pulo` 0→1 faz ele saltar; `bolhas` solta bolhinhas."""

    def __init__(self):
        super().__init__("sabonete", "Sabonete", (420, 420), (210, 380), 200, {"pulo": 0.0, "bolhas": 0.0, "lid": 0.0})

    def paint(self, k, P):
        y0 = -60 - 120 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        box(k, -90, y0 - 70, 90, y0 + 50, "#FF9EC7", line="#E0679F", r=46)
        ln(k, [(-56, y0 - 46), (-20, y0 - 56)], "#FFFFFF", w=LINE * 1.6)
        for s in (-1, 1):
            ex, ey = s * 32, y0 - 12
            if P["lid"] > 0.5:
                ln(k, [(ex - 14, ey), (ex, ey - 9), (ex + 14, ey)], "#5C1E2E", w=LINE)
            else:
                shape(k, ellipse_pts(ex, ey, 14, 18, 0, 14), "#FFFFFF", line="#C2557F")
                k.dot(ex + 2, ey + 4, 6, _rgba("#000000"))
        ln(k, [(-20, y0 + 18), (0, y0 + 30), (20, y0 + 18)], "#5C1E2E", w=LINE * 1.1)
        k.shape(ellipse_pts(-58, y0 + 10, 14, 10, 0, 12), fill=_rgba("#FF6FA8", 0.7), line=0)
        k.shape(ellipse_pts(58, y0 + 10, 14, 10, 0, 12), fill=_rgba("#FF6FA8", 0.7), line=0)
        b = P["bolhas"]
        for j, (bx, by, r) in enumerate(((-110, -120, 26), (100, -150, 20), (-40, -190, 16), (60, -230, 24), (-120, -260, 14))):
            if b > j * 0.15:
                yy = by - 60 * b
                shape(k, ellipse_pts(bx, y0 + yy, r, r, 0, 18), "#E8F6FF", line="#9CCBFA", alpha=0.8)
                ln(k, [(bx - r * 0.4, y0 + yy - r * 0.4), (bx - r * 0.1, y0 + yy - r * 0.6)], "#FFFFFF", w=LINE * 0.8)


class Bolo(_Prop):
    """Bolo de fubá (tipo pudim, com furo) num prato. `fatias` 0→1 tira um pedaço; `vapor` mostra o calorzinho."""

    def __init__(self):
        super().__init__("bolo", "Bolo de fubá", (620, 520), (310, 480), 300, {"fatias": 0.0, "vapor": 1.0})

    def paint(self, k, P):
        shape(k, ellipse_pts(0, -10, 250, 40, 0, 32), "#FFFFFF", line="#C9D6E0")
        shape(k, [(-190, -30), (190, -30), (160, -200), (-160, -200)], "#F7C948", line="#C99A2A", smooth=False)
        shape(k, ellipse_pts(0, -200, 160, 36, 0, 32), "#E9A93A", line="#C99A2A")
        shape(k, ellipse_pts(0, -200, 40, 10, 0, 20), "#B5741F", line="#8E5A18")
        for x in (-120, -40, 40, 120):
            ln(k, [(x, -60), (x * 0.86, -180)], "#E0A93A", w=LINE * 0.8)
        if P["fatias"] > 0.5:                                   # pedaço tirado (frente direita)
            shape(k, [(60, -32), (150, -32), (140, -196), (50, -200)], "#FFF4C9", line="#C99A2A", smooth=False)
        if P["vapor"] > 0.05:
            for x in (-60, 0, 60):
                pts = [(x + 14 * math.sin(i / 2.0), -250 - i * 14) for i in range(8)]
                ln(k, pts, "#FFFFFF", w=LINE * 1.2, alpha=0.8 * P["vapor"])


class MochilaChao(_Prop):
    """Mochila largada no chão (rosa da Laurinha; `azul` 1 = a azul do Luisinho). `cai` 0→1 = caindo até o chão (ploft).
    `cor` 0 = cinza → 1 a cor acende (Cadê a Cor?)."""

    def __init__(self):
        super().__init__("mochila", "Mochila", (360, 360), (180, 330), 180, {"cai": 1.0, "azul": 0.0, "cor": 1.0})

    def paint(self, k, P):
        dy = -220 * (1 - max(0.0, min(1.0, P["cai"])))
        az = P.get("azul", 0) > 0.5
        c1, c2, c3 = ("#2F86F0", "#6FB2FF", "#1F5FB8") if az else ("#F0509A", "#FF7FBF", "#C2357A")
        c1, c2, c3 = (_mix(CINZA, c, P.get("cor", 1.0)) for c in (c1, c2, c3))
        box(k, -80, dy - 150, 80, dy, c1, r=30)
        box(k, -54, dy - 70, 54, dy - 16, c2, r=14)
        ln(k, [(-50, dy - 150), (-30, dy - 196), (30, dy - 196), (50, dy - 150)], c3, w=LINE * 1.4)
        _estrela(k, 0, dy - 110, 18, "#FFD23F")


PROPS.update({"logo": Logo, "botao_inscrever": BotaoInscrever, "joinha": Joinha, "sabonete": Sabonete, "bolo": Bolo,
              "mochila": MochilaChao})


# ───────────────────────── 03 Sorriso Brilhante ─────────────────────────

def _carinha(k: Ink, cx: float, cy: float, P: dict, linha: str, bochecha: str, esc: float = 1.0) -> None:
    """Carinha de objeto-personagem (mesmo desenho do sabonete): olhos, boca e bochechas."""
    for s_ in (-1, 1):
        ex, ey = cx + s_ * 30 * esc, cy - 10 * esc
        if P.get("lid", 0) > 0.5:
            ln(k, [(ex - 13 * esc, ey), (ex, ey - 9 * esc), (ex + 13 * esc, ey)], linha, w=LINE)
        else:
            shape(k, ellipse_pts(ex, ey, 13 * esc, 17 * esc, 0, 14), "#FFFFFF", line=linha)
            k.dot(ex + 2 * esc, ey + 4 * esc, 6 * esc, _rgba("#000000"))
    b = P.get("boca", 0.0)
    if b < 0.15:
        ln(k, [(cx - 18 * esc, cy + 18 * esc), (cx, cy + 30 * esc), (cx + 18 * esc, cy + 18 * esc)], linha, w=LINE * 1.1)
    else:
        shape(k, [(cx - 20 * esc, cy + 16 * esc), (cx + 20 * esc, cy + 16 * esc), (cx + 10 * esc, cy + (16 + 30 * b) * esc),
                  (cx - 10 * esc, cy + (16 + 30 * b) * esc)], "#8A2E2E", line=linha)
    for s_ in (-1, 1):
        k.shape(ellipse_pts(cx + s_ * 54 * esc, cy + 12 * esc, 13 * esc, 9 * esc, 0, 12), fill=_rgba(bochecha, 0.7), line=0)


class PastaDente(_Prop):
    """Tubo de pasta de dente deitado. `aperta` 0→1 amassa o tubo e sai uma bolinha de pasta (do tamanho de um feijão)."""

    def __init__(self):
        super().__init__("pasta", "Pasta de dente", (640, 320), (320, 290), 150, {"aperta": 0.0})

    def paint(self, k, P):
        a = max(0.0, min(1.0, P["aperta"]))
        p_ = 18 * a                                                          # amassado no meio
        corpo = [(-230, -150), (60, -140 + p_ * 0.4), (130, -128), (170, -105), (170, -45), (130, -22), (60, -10 - p_ * 0.4),
                 (-230, 0)]
        shape(k, corpo, "#FFFFFF", line="#9FB3C8", smooth=False)
        shape(k, [(-250, -156), (-226, -156), (-226, 6), (-250, 6)], "#E9545D", smooth=False)     # fundo dobrado (crimpado)
        for y in (-128, -96, -64, -32):
            ln(k, [(-246, y), (-230, y)], "#FFFFFF", w=LINE * 0.6)
        shape(k, [(-170, -128 + 3), (40, -120 + p_ * 0.3), (40, -30 - p_ * 0.3), (-170, -22)], "#3C8BF0", smooth=False)  # rótulo
        _estrela(k, -65, -75, 30, "#FFFFFF")
        ln(k, [(-150, -112), (20, -106)], "#FFFFFF", w=LINE * 1.2)
        box(k, 170, -100, 222, -50, "#E9545D", r=10)                                            # tampinha
        if a > 0.4:
            u = min(1.0, (a - 0.4) / 0.6)
            for dx, dy, r in ((0, 6, 26), (0, -12, 20), (4, -26, 11)):
                shape(k, ellipse_pts(254 + 22 * u + dx, -75 + dy, r * (0.6 + 0.4 * u), r * 0.7 * (0.6 + 0.4 * u), 0, 16),
                      "#7FD3F7", line="#3E9FD6")


class Feijao(_Prop):
    """Grão de feijão gigante (destaque 'do tamanho de um grão de feijão'). `pasta` 1 = a bolinha de pasta igual ao lado."""

    def __init__(self):
        super().__init__("feijao", "Grão de feijão", (760, 460), (380, 420), 260, {"pasta": 0.0, "pulo": 0.0})

    def paint(self, k, P):
        y0 = -130 - 60 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        x0 = -130 if P["pasta"] > 0.05 else 0
        pts = []
        for j in range(40):                                        # contorno de feijão (rim)
            t = j / 40 * 2 * math.pi
            r = 1.0 - 0.3 * max(0.0, math.cos(t - math.pi / 2)) ** 2      # entalhe do "rim" embaixo
            pts.append((x0 + 150 * math.cos(t) * r, y0 + 100 * math.sin(t) * r))
        shape(k, pts, "#8E3B2E", line="#5E2219")
        ln(k, [(x0 - 80, y0 - 50), (x0 - 30, y0 - 70)], "#C46A57", w=LINE * 2.0)                    # brilho
        k.shape(ellipse_pts(x0 + 60, y0 + 70, 26, 8, 0, 12), fill=_rgba("#F2E6D8"), line=0)          # olhinho do feijão
        if P["pasta"] > 0.05:
            sc = P["pasta"]
            cx, cy = 190, y0
            for dx, dy, r in ((0, 30, 132), (0, -12, 98), (6, -48, 54)):                            # bolinha de pasta (casquinha),
                shape(k, ellipse_pts(cx + dx * sc, cy + dy * sc, r * sc, r * 0.5 * sc, 0, 24), "#7FD3F7", line="#3E9FD6")  # mesmo tamanho
            ln(k, [(cx - 70 * sc, cy - 10 * sc), (cx - 30 * sc, cy - 26 * sc)], "#FFFFFF", w=LINE * 1.6)
            for yy in (-18, 18):                                                                     # sinal de igual
                box(k, 4, y0 + yy - 9, 56, y0 + yy + 9, "#FFFFFF", line="#5E2219", r=6)


class Ampulheta(_Prop):
    """Ampulheta dos 'dois minutinhos'. `areia` 0→1 escorre de cima para baixo; `vira` 0→1 gira meia volta."""

    def __init__(self):
        super().__init__("ampulheta", "Ampulheta", (520, 640), (260, 600), 330, {"areia": 0.0, "vira": 0.0, "brilho": 0.0})

    def paint(self, k, P):
        cy = -260
        k.c.save()
        k.c.rotate(math.degrees(math.pi * max(0.0, min(1.0, P["vira"]))), 0, cy)
        for y in (-240, 240):                                      # tampas de madeira
            box(k, -150, cy + y - 22 if y < 0 else cy + y - 6, 150, cy + y + 6 if y < 0 else cy + y + 22, PAL["madeira"], r=8)
        glass = [(-110, cy - 230), (110, cy - 230), (20, cy - 10), (110, cy + 230), (-110, cy + 230), (-20, cy - 10)]
        a = max(0.0, min(1.0, P["areia"]))
        top_h = 170 * (1 - a)                                      # areia de cima diminui, a de baixo cresce
        if top_h > 4:
            yt = cy - 30 - top_h
            w = 20 + (110 - 20) * (top_h / 220)
            shape(k, [(-w, yt), (w, yt), (16, cy - 24), (-16, cy - 24)], "#FFC93A", line="#D99A1E", smooth=False)
        bot_h = 30 + 150 * a
        shape(k, [(-104, cy + 226), (104, cy + 226), (104 - bot_h * 0.25, cy + 226 - bot_h * 0.6),
                  (0, cy + 226 - bot_h), (-104 + bot_h * 0.25, cy + 226 - bot_h * 0.6)], "#FFC93A", line="#D99A1E", smooth=False)
        if 0.0 < a < 1.0:
            ln(k, [(0, cy - 24), (0, cy + 226 - bot_h)], "#FFC93A", w=LINE * 1.2)
        shape(k, glass, PAL["vidro"], line="#7FB6DB", alpha=0.45, smooth=False)
        ln(k, [(-80, cy - 200), (-40, cy - 120)], "#FFFFFF", w=LINE * 1.4)
        for x in (-150, 150):
            box(k, x - 10, cy - 230, x + 10, cy + 230, PAL["madeira"], r=6)
        k.c.restore()
        if P["brilho"] > 0.05:
            _estrela(k, 160, cy - 260, 30 * P["brilho"], "#FFFFFF")


class Gotinha(_Prop):
    """Gotinha d'água com carinha (objeto-personagem): agradece fazendo reverência (`reverencia` 0→1), pula, fala (`boca`)."""

    def __init__(self):
        super().__init__("gotinha", "Gotinha d'água", (460, 560), (230, 520), 260,
                         {"reverencia": 0.0, "pulo": 0.0, "boca": 0.0, "lid": 0.0})

    def paint(self, k, P):
        y0 = -40 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        rv = max(0.0, min(1.0, P["reverencia"]))
        k.c.save()
        k.c.rotate(-28 * rv, 0, y0)                                # inclina para a frente (reverência) a partir da base
        pts = []
        for j in range(40):
            t = j / 40 * 2 * math.pi
            x = 120 * math.sin(t) * (1 - 0.0)
            yy = -120 - 120 * math.cos(t)
            if math.cos(t) > 0:                                     # parte de cima afina até a ponta
                x *= (1 - math.cos(t)) ** 0.8
                yy = -120 - 210 * math.cos(t)
            pts.append((x, y0 + yy))
        shape(k, pts, "#7FC8FA", line="#3E8FD6")
        ln(k, [(-60, y0 - 200), (-30, y0 - 260)], "#FFFFFF", w=LINE * 1.8)
        _carinha(k, 0, y0 - 120, P, "#1E4E8C", "#FF8AB0", esc=1.2)
        if rv > 0.3:                                                # bracinhos de reverência (um na barriga, outro aberto)
            ln(k, [(-100, y0 - 80), (-40, y0 - 60)], "#3E8FD6", w=LINE * 1.6)
            ln(k, [(100, y0 - 90), (160, y0 - 150)], "#3E8FD6", w=LINE * 1.6)
        k.c.restore()


class AguaTorneira(_Prop):
    """Fio d'água saindo da torneira da pia do banheiro. `aberta` 0→1 (0 = torneira fechada, só pinga)."""

    def __init__(self):
        super().__init__("agua", "Água da torneira", (200, 300), (100, 20), 80, {"aberta": 1.0})

    def paint(self, k, P):
        a = max(0.0, min(1.0, P["aberta"]))
        if a > 0.05:                                                # origem = bico da torneira; cai até a cuba
            w = 6 + 10 * a
            shape(k, [(-w, 0), (w, 0), (w * 0.8, 70 * a + 10), (-w * 0.8, 70 * a + 10)], "#9CD8FF", line="#5AA8E6", alpha=0.85,
                  smooth=False)
        else:
            shape(k, [(0, 6), (8, 22), (0, 30), (-8, 22)], "#9CD8FF", line="#5AA8E6")


PROPS.update({"pasta": PastaDente, "feijao": Feijao, "ampulheta": Ampulheta, "gotinha": Gotinha, "agua": AguaTorneira})


# ───────────────────────── 04 Cadê a Cor? ─────────────────────────
# Objetos de cor com o canal `cor`: 0 = cinza (a cor "sumiu"), 1 = a cor acende (resposta do coro ao "cadê?").

CINZA = "#C9CBD3"
CORES_TINTA = {0: None, 1: "#2F86F0", 2: "#FFD21F", 3: "#EE3B3B", 4: "#2DBE5A", 5: "#FF8A1F", 6: "#8E44EF", 7: "#8A5A36"}
#               vazio     azul          amarelo       vermelho      verde         laranja       roxo          marrom


def _mix(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#{:02X}{:02X}{:02X}".format(*(round(x + (y - x) * t) for x, y in zip(a, b)))


def _acende(cor: str, P: dict) -> str:
    return _mix(CINZA, cor, P.get("cor", 1.0))


def _brilho_cor(k: Ink, P: dict, x: float, y: float, raio: float) -> None:
    """Estrelinhas em volta no instante em que a cor acende (cor entre 0,2 e 0,95)."""
    c = P.get("cor", 1.0)
    if 0.2 < c < 0.95:
        for j in range(5):
            a = j * 2 * math.pi / 5 + 0.3
            _estrela(k, x + math.cos(a) * raio, y + math.sin(a) * raio, 22 * math.sin(math.pi * c), "#FFFFFF")


class Morango(_Prop):
    """Morango GIGANTE (mundo pequenino: maior que a Laurinha). Sementinhas, folhas e carinha opcional (`cara`)."""

    def __init__(self):
        super().__init__("morango", "Morango", (620, 700), (310, 660), 340, {"cor": 1.0, "cara": 0.0, "lid": 0.0, "boca": 0.0,
                                                                            "pulo": 0.0})

    def paint(self, k, P):
        y0 = -40 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        verm, folha = _acende("#EE3B3B", P), _acende("#3DBE5A", P)
        pts = []
        for j in range(48):                                         # coração arredondado, ponta para baixo
            t = j / 48 * 2 * math.pi
            x = 230 * math.sin(t) * (0.78 + 0.22 * math.cos(t))
            yy = -300 - 270 * math.cos(t) * (0.9 if math.cos(t) < 0 else 1.0)
            pts.append((x, y0 + yy * 1.0 + (0 if math.cos(t) < 0 else 0)))
        shape(k, pts, verm, line=dark(verm, 0.7))
        ln(k, [(-140, y0 - 430), (-90, y0 - 480)], "#FFFFFF", w=LINE * 2.2, alpha=0.7)          # brilho
        sem = _acende("#FFE15A", P)
        for sx, sy in ((-120, -380), (-40, -420), (60, -400), (140, -350), (-150, -260), (-60, -300), (40, -280),
                       (130, -230), (-100, -160), (0, -180), (80, -130), (-30, -90)):
            if P["cara"] > 0.5 and -110 < sx < 110 and -360 < sy < -180:
                continue                                            # a carinha fica limpa
            shape(k, [(sx, y0 + sy - 12), (sx + 7, y0 + sy), (sx, y0 + sy + 12), (sx - 7, y0 + sy)], sem, line=dark(sem, 0.75),
                  w=LINE * 0.6)
        for a in (-1.0, -0.45, 0.1, 0.65, 1.2):                     # coroa de folhas no topo
            cx, cy = 60 * math.sin(a), y0 - 560
            tip = (cx + 150 * math.sin(a), cy - 40 - 60 * math.cos(a))
            shape(k, [(cx - 30, cy + 10), tip, (cx + 30, cy + 10)], folha, line=dark(folha, 0.7))
        shape(k, [(-12, y0 - 580), (-6, y0 - 660), (12, y0 - 660), (14, y0 - 580)], folha, line=dark(folha, 0.7), smooth=False)
        if P["cara"] > 0.5:
            _carinha(k, 0, y0 - 290, P, "#7A1E1E", "#FF9AB0", esc=1.5)
        _brilho_cor(k, P, 0, y0 - 320, 300)


class BananaGrande(_Prop):
    """Banana GIGANTE deitada em arco (vira escorregador). Mesma banana dos itens, ampliada."""

    def __init__(self):
        super().__init__("banana_grande", "Banana gigante", (900, 420), (450, 380), 220, {"cor": 1.0})

    def paint(self, k, P):
        am, pt = _acende("#FFD84A", P), _acende("#7A5A2E", P)
        cima, baixo = [], []
        for j in range(25):                                         # arco: a curva de cima e a de baixo
            u = j / 24
            x = -380 + 760 * u
            arco = 200 * (1 - math.sin(math.pi * u))              # "sorriso": deitada, pontas para cima (escorregador)
            w = 30 + 70 * math.sin(math.pi * u)
            cima.append((x, -110 - arco - w))
            baixo.append((x, -110 - arco + w))
        shape(k, cima + baixo[::-1], am, line=dark(am, 0.78))
        ln(k, [(p[0], p[1] + 30 + 20 * math.sin(math.pi * j / 24)) for j, p in enumerate(cima[4:21], 4)], dark(am, 0.85),
           w=LINE * 0.8)                                            # gomo
        shape(k, [(-404, -340), (-370, -356), (-360, -316), (-398, -306)], pt, smooth=False)            # pontinhas
        shape(k, [(366, -326), (414, -342), (420, -302), (372, -296)], pt, smooth=False)
        ln(k, [(-160, -150), (-40, -120)], "#FFFFFF", w=LINE * 2.0, alpha=0.7)
        _brilho_cor(k, P, 0, -180, 330)


class Folha(_Prop):
    """Folhinha gigante (vira cama elástica): `balanco` 0→1 afunda e volta; nervuras; caule."""

    def __init__(self):
        super().__init__("folha", "Folhinha", (820, 420), (410, 380), 200, {"cor": 1.0, "balanco": 0.0})

    def paint(self, k, P):
        verde = _acende("#3DBE5A", P)
        b = 50 * math.sin(math.pi * max(0.0, min(1.0, P["balanco"])))   # afunda no meio
        pts = []
        for j in range(41):                                         # contorno: ponta à direita, base à esquerda
            u = j / 40 * 2 * math.pi
            x = 340 * math.cos(u)
            yy = -170 + 120 * math.sin(u) * (1 - 0.35 * max(0.0, math.cos(u))) + b * (1 - abs(math.cos(u)))
            pts.append((x, yy))
        shape(k, pts, verde, line=dark(verde, 0.7))
        meio = [(-330, -170), (-100, -170 + b * 0.9), (120, -170 + b * 0.8), (330, -170)]
        ln(k, meio, dark(verde, 0.78), w=LINE * 1.2)
        for x in (-200, -60, 80, 200):                              # nervuras
            y = -170 + b * (1 - abs(x) / 340)
            for s_ in (-1, 1):
                ln(k, [(x, y), (x + 70, y + s_ * 70)], dark(verde, 0.78), w=LINE * 0.9)
        ln(k, [(-340, -170), (-400, -120), (-420, -40)], dark(verde, 0.6), w=LINE * 2.2)             # caule
        ln(k, [(-150, -240), (0, -265)], "#FFFFFF", w=LINE * 1.8, alpha=0.6)
        _brilho_cor(k, P, 0, -170, 330)


class PotesTinta(_Prop):
    """Três potes de tinta gigantes: esquerda e direita despejam (`derrama` 0→1) no pote do meio, que enche (`nivel`)
    com a cor nova; `explode` 0→1 = a cor nova estoura em bolinhas. Cores pelo código de CORES_TINTA
    (`esq`, `dir`, `meio`: 1 azul, 2 amarelo, 3 vermelho, 4 verde, 5 laranja, 6 roxo, 7 marrom)."""

    def __init__(self):
        super().__init__("potes_tinta", "Potes de tinta", (1000, 620), (500, 580), 300,
                         {"esq": 1.0, "dir": 2.0, "meio": 4.0, "derrama": 0.0, "nivel": 0.0, "explode": 0.0})

    def _pote(self, k, cx, cor, nivel, incl=0.0, base=0.0):
        k.c.save()
        k.c.rotate(incl, cx, base - 60)
        corpo = [(cx - 120, base - 230), (cx + 120, base - 230), (cx + 100, base), (cx - 100, base)]
        shape(k, corpo, "#F4F7FB", line="#9FB3C8", smooth=False)
        if cor and nivel > 0.02:
            h = 200 * nivel
            shape(k, [(cx - 100 - 20 * (h / 230), base - h), (cx + 100 + 20 * (h / 230), base - h), (cx + 100, base), (cx - 100, base)],
                  cor, line=dark(cor, 0.75), smooth=False)
            shape(k, ellipse_pts(cx, base - h, 100 + 20 * (h / 230), 18, 0, 20), _mix(cor, "#FFFFFF", 0.25), line=dark(cor, 0.75))
        shape(k, ellipse_pts(cx, base - 230, 120, 22, 0, 24), "#FFFFFF", line="#9FB3C8")       # boca do pote
        if cor:
            box(k, cx - 60, base - 150, cx + 60, base - 90, cor, line=dark(cor, 0.7), r=12)       # etiqueta da cor
        k.c.restore()

    def paint(self, k, P):
        d = max(0.0, min(1.0, P["derrama"]))
        ce, cd, cm = (CORES_TINTA.get(int(round(P[n]))) for n in ("esq", "dir", "meio"))
        self._pote(k, -330, ce, 0.8 - 0.4 * d, incl=35 * math.sin(math.pi * d) if d < 1 else 0)
        self._pote(k, 330, cd, 0.8 - 0.4 * d, incl=-35 * math.sin(math.pi * d) if d < 1 else 0)
        if 0.15 < d < 0.85:                                         # fios de tinta caindo no pote do meio
            for cx, cor, s_ in ((-330, ce, 1), (330, cd, -1)):
                if cor:
                    ln(k, [(cx + s_ * 110, -250), (cx + s_ * 200, -300), (s_ * -60, -240)], cor, w=LINE * 3.5)
        self._pote(k, 0, cm, max(0.0, min(1.0, P["nivel"])))
        e = max(0.0, min(1.0, P["explode"]))
        if cm and 0.0 < e < 1.0:                                    # a cor nova estoura em bolinhas
            for j in range(12):
                a = -math.pi / 2 + (j - 5.5) * 0.28
                rr = 80 + 380 * e
                r = 34 * (1 - e * 0.6) * (1 if j % 2 else 0.7)
                shape(k, ellipse_pts(math.cos(a) * rr, -260 + math.sin(a) * rr, r, r, 0, 14), cm, line=dark(cm, 0.75))


class ArcoIris(_Prop):
    """Arco-íris que se monta faixa por faixa: `faixas` 0→6 (vermelho → roxo, de fora para dentro), nuvens nas pontas."""

    def __init__(self):
        super().__init__("arco_iris", "Arco-íris", (1300, 720), (650, 680), 360, {"faixas": 6.0})

    def paint(self, k, P):
        n = max(0.0, min(6.0, P["faixas"]))
        cores = ("#EE3B3B", "#FF8A1F", "#FFD21F", "#2DBE5A", "#2F86F0", "#8E44EF")
        R0, w = 560, 62
        for i, c in enumerate(cores):
            vis = max(0.0, min(1.0, n - i))
            if vis <= 0:
                break
            r1, r2 = R0 - i * w, R0 - (i + 1) * w
            a_fim = math.pi * vis                                  # cada faixa cresce da esquerda para a direita
            ext = [(-r1 * math.cos(a), -60 - r1 * math.sin(a)) for a in np.linspace(0, a_fim, 40)]
            inn = [(-r2 * math.cos(a), -60 - r2 * math.sin(a)) for a in np.linspace(a_fim, 0, 40)]
            shape(k, ext + inn, c, line=dark(c, 0.8), smooth=False)
        nv = min(1.0, n * 1.5)                                    # nuvens nascem junto com a 1ª faixa
        if nv > 0.05:
            for cx in (-R0 + 3 * w, R0 - 3 * w):                   # nuvens nas pontas
                for dx, dy, r in ((-90, -10, 70), (0, -50, 90), (90, -10, 70), (0, 10, 80)):
                    shape(k, ellipse_pts(cx + dx * nv, -40 + dy * nv, r * nv, r * 0.85 * nv, 0, 20), "#FFFFFF", line="#BFD6EA")


PROPS.update({"morango": Morango, "banana_grande": BananaGrande, "folha": Folha, "potes_tinta": PotesTinta,
              "arco_iris": ArcoIris})


# ───────────────────────── 05 Conta Comigo ─────────────────────────

COR_NUMERO = ("#EE3B3B", "#FF8A1F", "#FFC21A", "#2DBE5A", "#2F86F0", "#8E44EF", "#F0509A", "#18B5B0", "#FF6F3C", "#7B5CFF", "#E9545D")


class Numero(_Prop):
    """Número GIGANTE de 0 a 10 que pula na tela (`n` inteiro, `pop` 0→1 = surge crescendo, `pulo` 0→1 = pulinho).
    Cada número tem a sua cor; contorno branco + borda escura (lê sobre qualquer fundo)."""

    def __init__(self):
        super().__init__("numero", "Número", (560, 600), (280, 560), 300, {"n": 1.0, "pop": 1.0, "pulo": 0.0})

    def paint(self, k, P):
        n = int(round(max(0.0, min(10.0, P["n"]))))
        pop = max(0.0, min(1.0, P["pop"]))
        if pop <= 0.02:
            return
        esc = pop * (1 + 0.15 * math.sin(math.pi * pop))           # passa um tiquinho do tamanho e volta (estica)
        y = -60 - 70 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        cor = _rgba(COR_NUMERO[n])
        k.c.save()
        k.c.translate(0, y)
        k.c.scale(esc, esc)
        _texto(k, str(n), 0, 0, 420, (0.12, 0.12, 0.24, 1), contorno=(0.12, 0.12, 0.24, 1), borda=0.3)   # borda escura
        _texto(k, str(n), 0, 0, 420, cor, contorno=(1, 1, 1, 1), borda=0.13)
        k.c.restore()


def _capsula(k: Ink, p0, p1, r: float, fill: str, line: str) -> None:
    """Dedo de luva: cápsula (bastão de pontas redondas) de p0 a p1, raio r."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    a = math.atan2(dy, dx)
    pts = [(p1[0] + r * math.cos(a - math.pi / 2 + math.pi * u / 10), p1[1] + r * math.sin(a - math.pi / 2 + math.pi * u / 10))
           for u in range(11)]
    pts += [(p0[0] + r * math.cos(a + math.pi / 2 + math.pi * u / 10), p0[1] + r * math.sin(a + math.pi / 2 + math.pi * u / 10))
            for u in range(11)]
    shape(k, pts, fill, line=line, smooth=False)


class Mao(_Prop):
    """Mão gigante de luva (desenho infantil) mostrando `dedos` 0→5 levantados (indicador primeiro, polegar por último);
    `acende` 0→1 = estrelinha na ponta dos dedos levantados (contando). `espelho` 1 = mão esquerda.
    Dedos-cápsula em leque saindo de TRÁS da palma, polegar redondo, punho de luva (o 1º desenho, com dedos-palito
    retos e polegar de banana, ficou estranho — storyboard ep05)."""

    def __init__(self):
        super().__init__("mao", "Mão", (560, 720), (280, 680), 330, {"dedos": 5.0, "espelho": 0.0, "acende": 0.0})

    def paint(self, k, P):
        d = max(0.0, min(5.0, P["dedos"]))
        sg = -1 if P.get("espelho", 0) > 0.5 else 1
        luva, linha = "#FFFFFF", "#7F93AE"
        X = lambda x: sg * x
        # (base x, base y, comprimento, ângulo em relação à vertical) — indicador, médio, anelar, mínimo
        dedos = ((62, -200, 165, 0.10), (8, -212, 180, 0.0), (-46, -205, 168, -0.10), (-96, -185, 135, -0.22))
        pontas = []
        for j, (bx, by, comp, ang) in enumerate(dedos):
            sobe = max(0.0, min(1.0, d - j))
            L = 38 + (comp - 38) * sobe                                # dobrado: só o nó do dedo aparece
            tip = (X(bx + math.sin(ang) * L), by - math.cos(ang) * L)
            _capsula(k, (X(bx), by + 40), tip, 31 if j < 3 else 27, luva, linha)
            if sobe > 0.9:
                pontas.append((tip[0], tip[1] - 46))
        po = max(0.0, min(1.0, d - 4))                                 # polegar
        if po > 0.05:                                                  # levantado: sai do lado, atrás da palma
            a = 1.15 - 0.45 * po
            tip = (X(100 + math.sin(a) * 150), -105 - math.cos(a) * 150)
            _capsula(k, (X(90), -90), tip, 32, luva, linha)
            if po > 0.9:
                pontas.append((tip[0] + X(30), tip[1] - 34))
        palma = [(X(-128), -205), (X(-40), -230), (X(70), -228), (X(128), -190), (X(138), -110), (X(118), -38), (X(-112), -38),
                 (X(-138), -112)]
        shape(k, palma, luva, line=linha)
        for x in (-50, 0, 50):                                         # costuras da luva
            ln(k, [(X(x), -185), (X(x), -125)], linha, w=LINE * 0.8)
        if po <= 0.05:                                                 # dobrado: deitado por cima da palma
            _capsula(k, (X(118), -96), (X(42), -106), 30, luva, linha)
        shape(k, [(X(-120), -52), (X(120), -52), (X(132), -8), (X(118), 50), (X(-118), 50), (X(-132), -8)], "#FFD23F",
              line="#C99A1A")                                          # punho
        if P["acende"] > 0.05:
            for x, y in pontas:
                _estrela(k, x, y, 22 * P["acende"], "#FFD23F")


class Bicicleta(_Prop):
    """Bicicleta de lado (vista de baixo pelos pequenininhos: é enorme). `giro` gira as rodas; `brilho_rodas` 0→1
    acende as duas rodas (contando: duas!)."""

    def __init__(self):
        super().__init__("bicicleta", "Bicicleta", (1100, 700), (550, 660), 330, {"giro": 0.0, "brilho_rodas": 0.0})

    def _roda(self, k, cx, cy, R, giro, brilho):
        shape(k, ellipse_pts(cx, cy, R, R, 0, 40), "#FFF6C2" if brilho > 0.5 else "#FFFFFF", line="#3A3A48", w=LINE * 2.4)
        shape(k, ellipse_pts(cx, cy, R - 28, R - 28, 0, 40), "#DFF1FF", line="#9FB3C8")
        for j in range(8):
            a = giro * 2 * math.pi + j * math.pi / 4
            ln(k, [(cx, cy), (cx + math.cos(a) * (R - 28), cy + math.sin(a) * (R - 28))], "#9FB3C8", w=LINE * 0.7)
        k.dot(cx, cy, 14, _rgba("#534946"))
        if brilho > 0.05:
            _estrela(k, cx, cy - R - 50, 34 * brilho, "#FFD23F")

    def paint(self, k, P):
        g, b = P["giro"], P["brilho_rodas"]
        R, y = 190, -200
        self._roda(k, -300, y, R, g, b)
        self._roda(k, 300, y, R, g, b)
        quadro = "#E9545D"
        for pts in ([(-300, y), (-40, y - 230), (230, y - 230)], [(-300, y), (20, y)], [(20, y), (-40, y - 230)],
                    [(20, y), (230, y - 230)], [(230, y - 230), (300, y)]):
            ln(k, pts, quadro, w=LINE * 3.2)
        box(k, -110, y - 268, 20, y - 236, "#534946", r=14)          # selim
        ln(k, [(230, y - 230), (250, y - 300), (310, y - 310)], "#534946", w=LINE * 2.2)   # guidão
        shape(k, ellipse_pts(20, y, 34, 34, 0, 20), "#FFD23F", line="#C99A1A")             # pedal/coroa


PROPS.update({"numero": Numero, "mao": Mao, "bicicleta": Bicicleta})


# ───────────────────────── 06 Passeio na Lagoa ─────────────────────────

class Sapo(_Prop):
    """Sapo cantor (objeto-personagem): `croac` 0→1 enche o papo e abre a boca; `pulo` 0→1; `microfone` 1 = taboa na mão."""

    def __init__(self):
        super().__init__("sapo", "Sapo", (520, 520), (260, 480), 230, {"croac": 0.0, "pulo": 0.0, "microfone": 0.0, "lid": 0.0, "coroa": 0.0})

    def paint(self, k, P):
        y0 = -90 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        verde, esc = "#5BC85B", "#2E8B3E"
        for sx in (-1, 1):                                          # patas de trás dobradas
            shape(k, [(sx * 70, y0 - 10), (sx * 150, y0 - 60), (sx * 170, y0 - 10), (sx * 120, y0 + 4)], verde, line=esc)
            shape(k, ellipse_pts(sx * 150, y0 + 2, 46, 14, 0, 12), verde, line=esc)
        shape(k, ellipse_pts(0, y0 - 110, 150, 110, 0, 32), verde, line=esc)           # corpo
        shape(k, ellipse_pts(0, y0 - 80, 92, 62, 0, 24), "#D8F5B0", line=esc)          # barriga
        c = max(0.0, min(1.0, P["croac"]))
        if c > 0.05:                                                # papo cheio
            shape(k, ellipse_pts(0, y0 - 128, 70 * c + 20, 52 * c + 12, 0, 24), "#F6E3A1", line="#C9A64A")
        if P.get("coroa", 0) > 0.5:                                 # fantasia de princesa (Carnaval da Turminha)
            shape(k, [(-44, y0 - 238), (-44, y0 - 290), (-22, y0 - 262), (0, y0 - 302), (22, y0 - 262), (44, y0 - 290), (44, y0 - 238)],
                  "#FFD23F", line="#D9A520", smooth=False)
            k.dot(0, y0 - 270, 8, _rgba("#FF7FBF"))
        for sx in (-1, 1):                                          # olhos no alto
            shape(k, ellipse_pts(sx * 62, y0 - 214, 44, 44, 0, 20), verde, line=esc)
            if P.get("lid", 0) > 0.5:
                ln(k, [(sx * 62 - 22, y0 - 214), (sx * 62, y0 - 204), (sx * 62 + 22, y0 - 214)], "#1F3A1F", w=LINE * 1.1)
            else:
                shape(k, ellipse_pts(sx * 62, y0 - 214, 28, 30, 0, 18), "#FFFFFF", line=esc)
                k.dot(sx * 62 + 4, y0 - 208, 11, _rgba("#1F1F1F"))
        if c > 0.3:
            shape(k, ellipse_pts(0, y0 - 160, 50, 22 * c, 0, 18), "#8A2E2E", line=esc)
        else:
            ln(k, [(-70, y0 - 166), (0, y0 - 150), (70, y0 - 166)], "#1F3A1F", w=LINE * 1.2)
        for sx in (-1, 1):
            k.shape(ellipse_pts(sx * 100, y0 - 150, 18, 11, 0, 12), fill=_rgba("#FF9AAE", 0.75), line=0)
            shape(k, [(sx * 60, y0 - 70), (sx * 80, y0 - 10), (sx * 104, y0 - 6), (sx * 84, y0 - 64)], verde, line=esc)   # bracinhos
        if P.get("microfone", 0) > 0.5:                             # taboa de microfone
            ln(k, [(96, y0 - 30), (120, y0 - 190)], "#3F8F3A", w=LINE * 2)
            shape(k, ellipse_pts(124, y0 - 220, 20, 44, 0.1, 16), "#7A4A2A", line="#4E2E18")


class Pato(_Prop):
    """Patinho amarelo dançante: `quem` 0→1 abre o bico ("quém, quém"); `asas` 0→1 levanta as asinhas; `pulo`."""

    def __init__(self):
        super().__init__("pato", "Pato", (520, 600), (260, 560), 260, {"quem": 0.0, "asas": 0.0, "pulo": 0.0})

    def paint(self, k, P):
        y0 = -60 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        am, esc, lar = "#FFD84A", "#D9A520", "#FF8A1F"
        for sx in (-1, 1):                                          # patinhas laranja
            shape(k, [(sx * 40, y0 - 4), (sx * 40 + 46, y0 + 6), (sx * 40 + 10, y0 + 18), (sx * 40 - 26, y0 + 6)], lar, line="#C9661A")
        shape(k, ellipse_pts(0, y0 - 100, 130, 95, 0, 32), am, line=esc)                # corpo
        a = max(0.0, min(1.0, P["asas"]))
        for sx in (-1, 1):
            shape(k, [(sx * 110, y0 - 120), (sx * (180 + 30 * a), y0 - 150 - 70 * a), (sx * 150, y0 - 70)], am, line=esc)
        shape(k, ellipse_pts(0, y0 - 250, 86, 82, 0, 28), am, line=esc)               # cabeça
        b = max(0.0, min(1.0, P["quem"]))
        shape(k, [(-46, y0 - 232), (46, y0 - 232), (60, y0 - 214), (0, y0 - 206 + 4 * b), (-60, y0 - 214)], lar, line="#C9661A")
        shape(k, [(-44, y0 - 206), (44, y0 - 206), (30, y0 - 186 + 26 * b), (-30, y0 - 186 + 26 * b)], lar, line="#C9661A")
        for sx in (-1, 1):
            shape(k, ellipse_pts(sx * 34, y0 - 272, 15, 19, 0, 14), "#FFFFFF", line=esc)
            k.dot(sx * 34 + 3, y0 - 268, 8, _rgba("#1F1F1F"))
            k.shape(ellipse_pts(sx * 62, y0 - 238, 14, 9, 0, 12), fill=_rgba("#FF9AAE", 0.75), line=0)
        ln(k, [(0, y0 - 330), (14, y0 - 352), (-6, y0 - 360)], esc, w=LINE * 1.2)       # topetinho


class Girino(_Prop):
    """Girino que vira sapo (quadros da história): `fase` 0 = girino nadando com rabo; 1→4 nascem as perninhas
    (uma por vez); 5 = rabo sumiu (vira sapinho). `nada` 0→1 mexe o rabo."""

    def __init__(self):
        super().__init__("girino", "Girino", (620, 360), (310, 320), 170, {"fase": 0.0, "nada": 0.0})

    def paint(self, k, P):
        fase = max(0.0, min(5.0, P["fase"]))
        cor = _mix("#4A5A6A", "#5BC85B", min(1.0, fase / 5))
        esc = dark(cor, 0.7)
        rabo = max(0.0, 1 - max(0.0, fase - 4))
        w = math.sin(P["nada"] * 2 * math.pi * 3) * 26
        if rabo > 0.05:                                             # rabo ondulando
            pts = []
            for j in range(13):
                u = j / 12
                pts.append((90 + 230 * u * rabo, -110 + w * u + 30 * (1 - u) * 0 - (40 * (1 - u)) * (j % 2) * 0))
            top = [(x, y - 26 * (1 - j / 12)) for j, (x, y) in enumerate(pts)]
            bot = [(x, y + 26 * (1 - j / 12)) for j, (x, y) in enumerate(pts)]
            shape(k, top + bot[::-1], cor, line=esc)
        # 4 perninhas, uma por vez: 1ª e 2ª = patas de TRÁS (dobradas, com pezinho de nadadeira); 3ª e 4ª = da frente
        patas = (((60, -60), (110, -10), (70, 10)), ((40, -150), (100, -200), (60, -224)),
                 ((-70, -50), (-60, 4), (-84, 14)), ((-80, -164), (-74, -212), (-96, -226)))
        for i, (a0, a1, a2) in enumerate(patas):
            g = max(0.0, min(1.0, fase - i))
            if g <= 0.05:
                continue
            m = (a0[0] + (a1[0] - a0[0]) * g, a0[1] + (a1[1] - a0[1]) * g)
            e = (m[0] + (a2[0] - a1[0]) * g, m[1] + (a2[1] - a1[1]) * g)
            _capsula(k, a0, m, 15 if i < 2 else 12, cor, esc)
            _capsula(k, m, e, 13 if i < 2 else 10, cor, esc)
            if g > 0.6:                                             # pezinho em leque
                for d in (-0.5, 0.0, 0.5):
                    ang = math.atan2(e[1] - m[1], e[0] - m[0]) + d
                    _capsula(k, e, (e[0] + math.cos(ang) * 24, e[1] + math.sin(ang) * 24), 7, cor, esc)
        shape(k, ellipse_pts(-20, -110, 120, 84, 0, 28), cor, line=esc)
        for sy in (-1, 1):
            shape(k, ellipse_pts(-80, -150 + sy * 0, 22, 24, 0, 16), "#FFFFFF", line=esc) if sy < 0 else None
        k.dot(-76, -146, 10, _rgba("#1F1F1F"))
        ln(k, [(-118, -96), (-96, -86), (-74, -96)], "#1F1F1F", w=LINE)
        k.shape(ellipse_pts(-50, -96, 14, 9, 0, 12), fill=_rgba("#FF9AAE", 0.7), line=0)


class VitoriaRegia(_Prop):
    """Folha de vitória-régia gigante boiando (vira palco/ilha): `balanco` 0→1 afunda e volta; `flor` 1 = florzinha rosa."""

    def __init__(self):
        super().__init__("vitoria_regia", "Vitória-régia", (1000, 360), (500, 320), 160, {"balanco": 0.0, "flor": 1.0})

    def paint(self, k, P):
        b = 18 * math.sin(math.pi * max(0.0, min(1.0, P["balanco"])))
        shape(k, ellipse_pts(0, -40 + b, 440, 92, 0, 40), "#3FAE57", line="#25803A")
        shape(k, ellipse_pts(0, -58 + b, 410, 72, 0, 40), "#5CCB6E", line="#25803A")
        ln(k, [(0, -58 + b), (90, 6 + b)], "#25803A", w=LINE * 1.4)                       # a fendinha
        for a in (-2.6, -2.0, -1.2, -0.5, 0.3):
            ln(k, [(0, -58 + b), (math.cos(a) * 320, -58 + b + math.sin(a) * 52)], "#4BB85E", w=LINE * 0.8)
        if P.get("flor", 0) > 0.5:
            for j in range(6):
                a = j * math.pi / 3
                shape(k, ellipse_pts(-250 + math.cos(a) * 26, -96 + b + math.sin(a) * 14, 30, 16, a, 12), "#FF9AC8", line="#E0609A")
            shape(k, ellipse_pts(-250, -98 + b, 16, 12, 0, 12), "#FFE066")


class Taboa(_Prop):
    """Moita de taboas (plantas da beira da lagoa, gigantes para os pequenininhos); `vento` 0→1 balança."""

    def __init__(self):
        super().__init__("taboa", "Taboa", (420, 820), (210, 790), 400, {"vento": 0.0})

    def paint(self, k, P):
        v = math.sin(P["vento"] * 2 * math.pi) * 18
        for x, h, inc in ((-80, 640, -0.08), (0, 720, 0.0), (80, 600, 0.08), (-30, 520, -0.04), (50, 560, 0.05)):
            tx = x + inc * h + v
            ln(k, [(x, 0), (x + inc * h * 0.5 + v * 0.5, -h * 0.5), (tx, -h)], "#3F8F3A", w=LINE * 2)
            shape(k, ellipse_pts(tx, -h + 70, 20, 64, inc, 16), "#7A4A2A", line="#4E2E18")
        for x, a in ((-110, -0.5), (110, 0.5), (-40, -0.25), (40, 0.25)):                # folhas longas
            shape(k, [(x - 12, 0), (x + 12, 0), (x + math.sin(a) * 420 + 4, -math.cos(a) * 420)], "#5BB84F", line="#2E7A30")


PROPS.update({"sapo": Sapo, "pato": Pato, "girino": Girino, "vitoria_regia": VitoriaRegia, "taboa": Taboa})


# ───────────────────────── 07 Pisca-Pisca de Natal ─────────────────────────

PISCA = ("#FF4D4D", "#FFD21F", "#2F86F0", "#2DBE5A", "#FF7FBF")


class ArvoreNatal(_Prop):
    """Árvore de Natal gigante (para eles). `bolinhas` 0→1 aparecem; `pisca` fase do pisca-pisca (inteiro = qual
    cor acende; luzes apagadas quando `luzes` 0); `estrela` 0→1 a estrela no topo (1 = colocada e brilhando)."""

    def __init__(self):
        super().__init__("arvore_natal", "Árvore de Natal", (900, 1200), (450, 1160), 560,
                         {"bolinhas": 1.0, "luzes": 1.0, "pisca": 0.0, "estrela": 1.0})

    ESCALA = 0.72      # cabe no quadro fixo dos níveis (900 unidades acima do chão; a estrela ia até 1160 e era cortada)

    def paint(self, k, P):
        k.c.save()
        k.c.scale(self.ESCALA, self.ESCALA)
        self._paint(k, P)
        k.c.restore()

    def _paint(self, k, P):
        verde, esc = "#2E9E4F", "#1E6E36"
        box(k, -60, -120, 60, 0, PAL["madeira"], r=8)                                  # tronco
        shape(k, [(-150, -40), (150, -40), (130, -130), (-130, -130)], "#E9545D", smooth=False)   # vaso
        for i, (y, w) in enumerate(((-130, 400), (-430, 320), (-700, 240))):           # três andares
            shape(k, [(-w, y), (w, y), (0, y - 380)], verde, line=esc, smooth=False)
            for j in range(-3, 4):
                shape(k, ellipse_pts(j * w / 3.6, y - 6, w / 7.5, 20, 0, 12), verde, line=esc)
        ph = P["pisca"]; on = P["luzes"] > 0.5
        n = 0
        for row, (y, w) in enumerate(((-210, 300), (-470, 240), (-720, 170), (-920, 90))):    # fio do pisca-pisca
            pts = [(-w + 2 * w * u / 10, y + 26 * math.sin(math.pi * u / 10 * 2 + row)) for u in range(11)]
            ln(k, pts, "#2B2B33", w=LINE * 0.8)
            for x, yy in pts[1:-1:2]:
                c = PISCA[n % len(PISCA)]
                aceso = on and (int(ph) + n) % 2 == 0
                if aceso:
                    k.shape(ellipse_pts(x, yy + 20, 48, 48, 0, 16), fill=_rgba(c, 0.35), line=0)
                shape(k, ellipse_pts(x, yy + 20, 21, 27, 0, 14), c if aceso else _mix(c, "#555566", 0.55), line=dark(c, 0.7))
                n += 1
        b = max(0.0, min(1.0, P["bolinhas"]))
        for j, (x, y, c) in enumerate(((-220, -260, "#E9545D"), (160, -300, "#FFD23F"), (-60, -390, "#2F86F0"),
                                        (-150, -560, "#FFD23F"), (130, -600, "#E9545D"), (0, -800, "#FF7FBF"), (-260, -170, "#FFD23F"), (250, -190, "#2F86F0"))):
            if b > j / 8:
                shape(k, ellipse_pts(x, y, 30, 30, 0, 16), c, line=dark(c, 0.7))
                ln(k, [(x - 12, y - 10), (x - 4, y - 18)], "#FFFFFF", w=LINE * 0.8)
        e = max(0.0, min(1.0, P["estrela"]))
        if e > 0.05:
            _estrela(k, 0, -1090 + 120 * (1 - e), 70 * (0.5 + 0.5 * e), "#FFD21F")
            if e > 0.95:
                for j in range(8):
                    a = j * math.pi / 4
                    ln(k, [(math.cos(a) * 90, -1090 + math.sin(a) * 90), (math.cos(a) * 125, -1090 + math.sin(a) * 125)], "#FFE680", w=LINE)


class PapaiNoel(_Prop):
    """Papai Noel de bermuda e óculos escuros (Natal no calor): `aceno` 0→1 balança a mão; `ho` 0→1 abre a boca."""

    def __init__(self):
        super().__init__("papai_noel", "Papai Noel de bermuda", (620, 900), (310, 860), 420, {"aceno": 0.0, "ho": 0.0})

    def paint(self, k, P):
        k.c.save()
        k.c.scale(0.9, 0.9)                 # o pompom do gorro passava do quadro do nível
        self._paint(k, P)
        k.c.restore()

    def _paint(self, k, P):
        pele, verm = "#FFD7B5", "#E53935"
        for sx in (-1, 1):                                                  # pernas com chinelo
            box(k, sx * 70 - 28, -170, sx * 70 + 28, -20, pele, r=14)
            box(k, sx * 70 - 50, -24, sx * 70 + 50, 0, "#2F86F0", r=10)
        shape(k, [(-150, -340), (150, -340), (140, -160), (-140, -160)], "#3C8BF0", smooth=False)   # bermuda florida
        for x, y in ((-90, -290), (60, -250), (-20, -200), (100, -310)):
            _estrela(k, x, y, 16, "#FFD23F")
        shape(k, ellipse_pts(0, -470, 170, 170, 0, 30), verm, line="#A82020")                # barrigão de camiseta
        box(k, -170, -390, 170, -350, "#2B2B33", r=8)                                         # cinto
        box(k, -30, -398, 30, -342, "#FFD23F", r=6)
        a = math.sin(P["aceno"] * math.pi * 4) * 20
        ln(k, [(-150, -540), (-230, -600), (-250 + a, -700)], pele, w=LINE * 3)               # braço acenando
        shape(k, ellipse_pts(-250 + a, -715, 30, 30, 0, 14), pele)
        ln(k, [(150, -540), (220, -470)], pele, w=LINE * 3)
        shape(k, ellipse_pts(0, -700, 110, 110, 0, 28), pele, line="#D9A27A")                 # cabeça
        shape(k, [(-120, -720), (120, -720), (100, -830), (40, -880), (160, -900), (200, -860), (-100, -800)], verm, line="#A82020")  # gorro
        shape(k, ellipse_pts(196, -870, 26, 26, 0, 14), "#FFFFFF", line="#C9D6E0")
        box(k, -130, -742, 130, -704, "#FFFFFF", line="#C9D6E0", r=16)
        shape(k, [(-110, -660), (110, -660), (90, -560), (0, -520), (-90, -560)], "#FFFFFF", line="#C9D6E0")   # barba
        for sx in (-1, 1):                                                  # óculos escuros
            shape(k, ellipse_pts(sx * 45, -690, 38, 26, 0, 16), "#2B2B33")
        ln(k, [(-8, -690), (8, -690)], "#2B2B33", w=LINE)
        ho = max(0.0, min(1.0, P["ho"]))
        shape(k, ellipse_pts(0, -630, 30, 8 + 22 * ho, 0, 14), "#8A2E2E", line="#5E1E1E")


class Ventilador(_Prop):
    """Ventilador de chão gigante: `giro` gira as pás; `vento` 0→1 linhas de vento saindo."""

    def __init__(self):
        super().__init__("ventilador", "Ventilador", (620, 860), (310, 820), 400, {"giro": 0.0, "vento": 1.0})

    def paint(self, k, P):
        box(k, -140, -30, 140, 0, "#9FB3C8", r=14)
        box(k, -18, -420, 18, -30, "#B8C4D0", r=8)
        cx, cy, R = 0, -560, 200
        for j in range(3):
            a = P["giro"] * 2 * math.pi + j * 2 * math.pi / 3
            p1 = (cx + math.cos(a - 0.35) * R, cy + math.sin(a - 0.35) * R)
            p2 = (cx + math.cos(a + 0.35) * R, cy + math.sin(a + 0.35) * R)
            shape(k, [(cx, cy), p1, p2], "#7FC8FA", line="#3E8FD6")
        shape(k, ellipse_pts(cx, cy, 34, 34, 0, 14), "#3E8FD6")
        shape(k, ellipse_pts(cx, cy, R + 20, R + 20, 0, 40), "#FFFFFF", line="#9FB3C8", alpha=0.25)
        for j in range(-2, 3):
            ln(k, [(cx - R - 40, cy), (cx - R - 30, cy)], "#9FB3C8")
        if P["vento"] > 0.05:
            for j, y in enumerate((-640, -560, -480)):
                ln(k, [(-260, y), (-340, y + 10 * math.sin(j)), (-420, y)], "#BFE6FF", w=LINE * 1.2)


PROPS.update({"arvore_natal": ArvoreNatal, "papai_noel": PapaiNoel, "ventilador": Ventilador})


# ───────────────────────── 09 Pipa no Céu ─────────────────────────

class Pipa(_Prop):
    """Pipa de papel colorido (losango em 4 cores) com rabiola de lacinhos. `balanco` 0→1 balança (fase), `linha` 0→1
    mostra a linha descendo até a mão (comprimento em `linha_dx`/`linha_dy`), `rabiola` 0→1 faz a rabiola ondular."""

    def __init__(self):
        super().__init__("pipa", "Pipa", (1200, 1000), (600, 900), 420,
                         {"balanco": 0.0, "linha": 0.0, "linha_dx": -500.0, "linha_dy": 600.0, "rabiola": 0.0})

    def paint(self, k, P):
        a = math.sin(P["balanco"] * 2 * math.pi) * 0.18
        cx, cy = 0.0, -560.0
        k.c.save()
        k.c.rotate(math.degrees(a), cx, cy)
        top, dir_, base, esq = (cx, cy - 230), (cx + 170, cy - 30), (cx, cy + 230), (cx - 170, cy - 30)
        for pts, cor in (((top, dir_, (cx, cy - 30)), "#E9545D"), ((dir_, base, (cx, cy - 30)), "#FFD21F"),
                         ((base, esq, (cx, cy - 30)), "#2F86F0"), ((esq, top, (cx, cy - 30)), "#2DBE5A")):
            shape(k, list(pts), cor, line="#534946", smooth=False)
        ln(k, [top, base], "#7A5A2E", w=LINE * 1.2)
        ln(k, [esq, dir_], "#7A5A2E", w=LINE * 1.2)
        w = P["rabiola"]
        pts = [(cx + 40 * math.sin(w * 2 * math.pi + j * 0.7), cy + 230 + j * 60) for j in range(7)]
        ln(k, [base] + pts, "#534946", w=LINE * 0.8)
        for j, (x, y) in enumerate(pts[1::2]):
            c = ("#FF7FBF", "#FFD21F", "#2F86F0")[j % 3]
            shape(k, [(x - 26, y - 14), (x, y), (x - 26, y + 14)], c, line=dark(c, 0.7), smooth=False)
            shape(k, [(x + 26, y - 14), (x, y), (x + 26, y + 14)], c, line=dark(c, 0.7), smooth=False)
        k.c.restore()
        if P["linha"] > 0.05:                                     # linha descendo até a mão de quem segura
            ln(k, [(cx, cy - 30), (cx + P["linha_dx"] * 0.5, cy + P["linha_dy"] * 0.6), (cx + P["linha_dx"], cy + P["linha_dy"])],
               "#FFFFFF", w=LINE * 0.6)


class Vento(_Prop):
    """Traços de vento (redemoinhos brancos) que sopram para o lado: `sopro` 0→1 avança os traços."""

    def __init__(self):
        super().__init__("vento", "Vento", (1200, 700), (600, 600), 300, {"sopro": 0.0})

    def paint(self, k, P):
        s = P["sopro"] % 1.0
        for j, (y, L) in enumerate(((-480, 300), (-340, 380), (-200, 260))):
            x0 = -500 + 700 * ((s + j * 0.33) % 1.0)
            pts = [(x0 + u * L, y + 26 * math.sin(u * math.pi * 2)) for u in (i / 10 for i in range(11))]
            ln(k, pts, "#FFFFFF", w=LINE * 1.6)
            ex, ey = pts[-1]
            ln(k, [(ex, ey), (ex + 30, ey - 30), (ex + 10, ey - 50), (ex - 10, ey - 30)], "#FFFFFF", w=LINE * 1.2)


class PosteFios(_Prop):
    """Poste de luz com fios (perigo para a pipa); `alerta` 0→1 acende um X vermelho piscando sobre os fios."""

    def __init__(self):
        super().__init__("poste", "Poste com fios", (1200, 1000), (600, 900), 420, {"alerta": 0.0})

    def paint(self, k, P):
        box(k, -22, -860, 22, 0, "#9FB3C8", r=8)
        box(k, -150, -840, 150, -810, "#7F93AE", r=6)
        for x in (-130, 0, 130):
            k.dot(x, -846, 10, _rgba("#534946"))
        for x in (-130, 0, 130):
            ln(k, [(x, -846), (x - 200, -800), (x - 420, -846)], "#2B2B33", w=LINE * 0.9)
            ln(k, [(x, -846), (x + 200, -800), (x + 420, -846)], "#2B2B33", w=LINE * 0.9)
        if P["alerta"] > 0.05:
            r = 120 * P["alerta"]
            ln(k, [(-r, -700 - r), (r, -700 + r)], "#E53935", w=LINE * 3)
            ln(k, [(r, -700 - r), (-r, -700 + r)], "#E53935", w=LINE * 3)


PROPS.update({"pipa": Pipa, "vento": Vento, "poste": PosteFios})


# ───────────────────────── 10 Pingo de Chuva ─────────────────────────

class Nuvem(_Prop):
    """Nuvem fofinha com carinha. `cinza` 0→1 (branca → nuvem de chuva), `chove` 0→1 pinguinhos saindo de baixo
    (fase em `queda`), `sobe` 0→1 vapor subindo até ela (o caminho da água)."""

    def __init__(self):
        super().__init__("nuvem", "Nuvem", (1100, 900), (550, 850), 380,
                         {"cinza": 0.0, "chove": 0.0, "queda": 0.0, "sobe": 0.0, "boca": 0.0, "lid": 0.0, "cara": 1.0})

    def paint(self, k, P):
        cor = _mix("#FFFFFF", "#9AA6B8", P["cinza"]); lin = _mix("#BFD6EA", "#6E7A8C", P["cinza"])
        cy = -520
        for dx, dy, r in ((-230, 40, 140), (-90, -40, 190), (110, -20, 170), (250, 50, 130), (0, 60, 170)):
            shape(k, ellipse_pts(dx, cy + dy, r, r * 0.86, 0, 24), cor, line=lin)
        if P.get("cara", 1.0) > 0.5:                                    # cara 0 = nuvem sem carinha (esconde-esconde)
            _carinha(k, 0, cy + 20, P, "#3A4A66", "#FF9AB0", esc=1.4)
        c = P["chove"]
        if c > 0.05:
            for j in range(9):
                x = -300 + j * 75
                y = cy + 170 + ((P["queda"] * 380 + j * 97) % 380)
                shape(k, [(x, y - 24), (x + 11, y), (x, y + 13), (x - 11, y)], "#9CD8FF", line="#4A9BE0", alpha=min(1.0, c))
        s = P["sobe"]
        if s > 0.05:
            for j in range(4):
                x = -180 + j * 120
                y = cy + 600 - 380 * ((s + j * 0.25) % 1.0)
                ln(k, [(x, y), (x + 20, y - 30), (x, y - 60), (x + 20, y - 90)], "#FFFFFF", w=LINE * 1.4, alpha=0.8)


class Poca(_Prop):
    """Poça d'água (para eles, um lago). `splash` 0→1 respingos subindo e caindo (pulo na poça)."""

    def __init__(self):
        super().__init__("poca", "Poça", (1100, 600), (550, 500), 200, {"splash": 0.0, "lama": 0.0})

    def paint(self, k, P):
        lama = P.get("lama", 0.0) > 0.5                       # Fofolucos 10: poça de LAMA no quintal
        cor, lin, gota, glin = (("#8A5A34", "#5E3B1F", "#9C6A40", "#6E4526") if lama else ("#7FC8FA", "#3E8FD6", "#9CD8FF", "#4A9BE0"))
        shape(k, ellipse_pts(0, -20, 430, 70, 0, 36), cor, line=lin)
        ln(k, [(-250, -30), (-150, -40)], "#C9A27A" if lama else "#FFFFFF", w=LINE * 1.2)
        ln(k, [(120, -14), (230, -22)], "#C9A27A" if lama else "#FFFFFF", w=LINE * 1.2)
        s = max(0.0, min(1.0, P["splash"]))
        if 0.02 < s < 0.98:
            for j in range(10):
                a = math.pi * (0.1 + 0.8 * j / 9)
                rr = 80 + 300 * s
                x = math.cos(a) * rr
                y = -40 - math.sin(a) * rr * 1.1 + 260 * s * s
                shape(k, ellipse_pts(x, y, 16, 20, 0, 12), gota, line=glin)


class Plantinha(_Prop):
    """Plantinha com carinha que cresce com a chuva (`cresce` 0→1) e agradece (`boca`)."""

    def __init__(self):
        super().__init__("plantinha", "Plantinha", (700, 900), (350, 850), 380, {"cresce": 1.0, "boca": 0.0, "lid": 0.0})

    def paint(self, k, P):
        g = 0.35 + 0.65 * max(0.0, min(1.0, P["cresce"]))
        shape(k, [(-130, -150), (130, -150), (100, 0), (-100, 0)], "#C98A4E", line="#8E5E33", smooth=False)
        box(k, -150, -190, 150, -150, "#D9A066", line="#8E5E33", r=10)
        h = 460 * g
        ln(k, [(0, -190), (0, -190 - h)], "#3DAE4E", w=LINE * 3)
        for sgn, y in ((-1, 0.45), (1, 0.7)):
            yy = -190 - h * y
            shape(k, [(0, yy), (sgn * 150 * g, yy - 90 * g), (sgn * 200 * g, yy - 10 * g), (sgn * 80 * g, yy + 20 * g)], "#4CC35E", line="#2E8B3E")
        cy = -190 - h - 70 * g
        for j in range(6):
            a = j * math.pi / 3
            shape(k, ellipse_pts(math.cos(a) * 70 * g, cy + math.sin(a) * 70 * g, 52 * g, 38 * g, a, 14), "#FF8AC6", line="#E0609A")
        shape(k, ellipse_pts(0, cy, 62 * g, 62 * g, 0, 20), "#FFE066", line="#D9A520")
        _carinha(k, 0, cy + 4, P, "#7A4A1E", "#FF9AB0", esc=0.85 * g)


PROPS.update({"nuvem": Nuvem, "poca": Poca, "plantinha": Plantinha})


# ───────────────────────── 11 Foguete pra Lua ─────────────────────────

class Foguete(_Prop):
    """Foguete de brinquedo (cabem os dois na janela): `fogo` 0→1 chama embaixo (fase em `chama`), `treme` 0→1."""

    def __init__(self):
        super().__init__("foguete", "Foguete", (700, 1000), (350, 900), 440, {"fogo": 0.0, "chama": 0.0, "treme": 0.0})

    def paint(self, k, P):
        dx = math.sin(P["chama"] * 40) * 6 * P["treme"]
        k.c.save()
        k.c.translate(dx, 0)
        f = max(0.0, min(1.0, P["fogo"]))
        if f > 0.05:
            h = 160 + 60 * math.sin(P["chama"] * 2 * math.pi * 3)
            shape(k, [(-70, -110), (70, -110), (0, -110 + h * f)], "#FF8A1F", line="#E0601A")
            shape(k, [(-40, -110), (40, -110), (0, -110 + h * 0.6 * f)], "#FFD21F", line="#E0A800")
        for sx in (-1, 1):                                          # aletas
            shape(k, [(sx * 95, -330), (sx * 190, -150), (sx * 175, -100), (sx * 95, -170)], "#E9545D", line="#B03A42")
        shape(k, [(-100, -110), (100, -110), (110, -500), (0, -820), (-110, -500)], "#F4F7FB", line="#9FB3C8")
        shape(k, [(-74, -640), (74, -640), (0, -820)], "#E9545D", line="#B03A42")
        shape(k, ellipse_pts(0, -450, 78, 78, 0, 30), "#FFD21F", line="#C99A1A")
        shape(k, ellipse_pts(0, -450, 58, 58, 0, 30), "#9CD8FF", line="#4A9BE0")
        ln(k, [(-30, -480), (-10, -500)], "#FFFFFF", w=LINE * 1.4)
        box(k, -100, -180, 100, -150, "#2F86F0", r=6)
        _estrela(k, 0, -290, 30, "#FFD21F")
        k.c.restore()


class LuaCara(_Prop):
    """Lua cheia com crateras e carinha; `brilho` 0→1 raios de luz (a luz do sol refletida); `boca`/`lid`."""

    def __init__(self):
        super().__init__("lua", "Lua", (900, 900), (450, 850), 400, {"brilho": 0.0, "boca": 0.0, "lid": 0.0})

    def paint(self, k, P):
        cy = -420
        b = P["brilho"]
        if b > 0.05:
            for j in range(12):
                a = j * math.pi / 6
                ln(k, [(math.cos(a) * 320, cy + math.sin(a) * 320), (math.cos(a) * (320 + 80 * b), cy + math.sin(a) * (320 + 80 * b))],
                   "#FFF3B0", w=LINE * 2)
        shape(k, ellipse_pts(0, cy, 300, 300, 0, 40), "#F2EED8", line="#B8B39A")
        for x, y, r in ((-150, -120, 50), (120, -170, 36), (-60, 150, 40), (170, 90, 30), (-200, 60, 24)):
            shape(k, ellipse_pts(x, cy + y, r, r * 0.85, 0, 18), "#DDD7B8", line="#B8B39A")
        _carinha(k, 0, cy + 10, P, "#6E6A55", "#FFB0B8", esc=1.6)


class Terra(_Prop):
    """Planeta Terra simpático (azul com continentes verdes) e carinha; `gira` 0→1."""

    def __init__(self):
        super().__init__("terra", "Terra", (700, 700), (350, 650), 300, {"gira": 0.0, "boca": 0.0, "lid": 0.0})

    def paint(self, k, P):
        cy = -320
        shape(k, ellipse_pts(0, cy, 240, 240, 0, 40), "#2F86F0", line="#1F5FB8")
        g = P["gira"] * 300
        for x, y, rx, ry in ((-120, -80, 90, 60), (90, 40, 80, 100), (-40, 140, 70, 40)):
            xx = ((x + g + 240) % 480) - 240
            if abs(xx) < 200:
                shape(k, ellipse_pts(xx, cy + y, rx * (1 - abs(xx) / 400), ry, 0, 20), "#2DBE5A", line="#1E8A3E")
        _carinha(k, 0, cy + 10, P, "#123A6E", "#FF9AB0", esc=1.2)


class Cometa(_Prop):
    """Cometa com cauda brilhante (de cima à esquerda para baixo à direita)."""

    def __init__(self):
        super().__init__("cometa", "Cometa", (1200, 600), (600, 500), 260, {"brilho": 1.0})

    def paint(self, k, P):
        for j, (w, c) in enumerate(((60, "#FFE680"), (40, "#FFF3B0"), (20, "#FFFFFF"))):
            shape(k, [(200, -250 - w), (-450, -420), (200, -250 + w)], c, smooth=True)
        _estrela(k, 210, -250, 70, "#FFD21F")


PROPS.update({"foguete": Foguete, "lua": LuaCara, "terra": Terra, "cometa": Cometa})


# ───────────────────────── 12 Méé, Carneirinho! ─────────────────────────


class Carneirinho(_Prop):
    """Carneirinho fofo (lã = nuvenzinha de bolinhas brancas, carinha rosada, perninhas cinza).
    Canais: `mee` 0→1 abre a boca (méé!); `pulo` 0→1 arco do pulo; `senta` 0→1 senta (perninhas dobram);
    `balanco` −1…1 inclina o corpo (dança); `pe` 0→1 levanta a patinha da frente (bate o pé);
    `esconde` 0→1 some cabeça e perninhas: vira uma nuvem (esconde-esconde); `lado` 1 olha p/ direita, −1 p/ esquerda;
    `come` 0→1 abaixa a cabeça (come capim); `lid` fecha os olhos; `altura` multiplica a altura do pulo (cerquinha)."""

    def __init__(self):
        super().__init__("carneirinho", "Carneirinho", (1000, 780), (500, 740), 440,
                         {"mee": 0.0, "pulo": 0.0, "senta": 0.0, "balanco": 0.0, "pe": 0.0, "esconde": 0.0, "lado": 1.0,
                          "come": 0.0, "lid": 0.0, "altura": 1.0})

    def paint(self, k, P):
        sx = 1.0 if P["lado"] >= 0 else -1.0
        senta = max(0.0, min(1.0, P["senta"]))
        y0 = -150 * P.get("altura", 1.0) * math.sin(math.pi * max(0.0, min(1.0, P["pulo"]))) + 70 * senta
        ang = 0.12 * max(-1.0, min(1.0, P["balanco"]))
        esc = max(0.0, min(1.0, P["esconde"]))
        come = max(0.0, min(1.0, P["come"]))
        cx, cy = 0.0, -250.0

        def T(x, y):
            x, y = x * sx, y
            dx, dy = x - cx, y - cy
            c, s = math.cos(ang), math.sin(ang)
            return (cx + dx * c - dy * s, cy + dx * s + dy * c + y0)

        def oval(x, y, rx, ry, fill, line, a=0.0, alpha=1.0):
            q = T(x, y)
            shape(k, ellipse_pts(q[0], q[1], rx, ry, a + ang, 22), fill, line=line, alpha=alpha)

        branco, lin = "#FFFFFF", _mix("#B9C6D8", "#BFD6EA", esc)
        perna, casco = "#5A5A66", "#33333C"
        if esc < 0.5:                                                       # perninhas (atrás e na frente)
            for x, frente in ((-120, False), (60, False), (-60, True), (130, True)):
                lev = 60 * max(0.0, min(1.0, P["pe"])) if (frente and x > 0) else 0.0
                topo, base = (x, -150), (x + (14 if senta > 0.5 else 0), -10 - lev - 120 * senta * (0.7 if frente else 1))
                if senta > 0.9 and not frente:
                    continue
                a, b = T(*topo), T(*base)
                b = (b[0], min(b[1] + 0 * y0, b[1]))
                _capsula(k, a, b, 17, dark(perna, 0.9) if not frente else perna, casco)
                shape(k, ellipse_pts(b[0], b[1] + 6, 22, 13, 0, 14), casco, line=casco)
        # lã: bolinhas que formam a nuvem do corpo (contorno por fora, depois o recheio sem linha)
        bolas = [(-190, -250, 78), (-130, -320, 86), (-30, -350, 92), (80, -330, 86), (170, -270, 76), (150, -190, 72),
                 (40, -160, 82), (-80, -160, 82), (-180, -190, 70), (0, -250, 120)]
        for x, y, r in bolas:
            oval(x, y, r, r * 0.92, branco, lin)
        for x, y, r in bolas:
            q = T(x, y)
            k.shape(ellipse_pts(q[0], q[1], r - 5, r * 0.92 - 5, ang, 22), fill=_rgba(branco), line=0)
        for x, y in ((-120, -280), (30, -300), (110, -230), (-40, -200), (-170, -230)):   # cachinhos (traço)
            q = T(x, y)
            ln(k, [(q[0] - 16, q[1] + 4), (q[0] - 4, q[1] - 10), (q[0] + 10, q[1] - 2), (q[0] + 2, q[1] + 8)], lin, w=LINE * 0.8)
        oval(-240, -280, 40, 36, branco, lin)                              # rabinho
        if esc > 0.5:
            return
        # cabeça (na frente, do lado que ele olha)
        hx, hy = 210, -300 + 90 * come
        rosto, rlin = "#FBE2D4", "#D8A48E"
        for s_ in (-1, 1):                                                 # orelhinhas caídas
            q = T(hx + s_ * 78, hy - 30)
            shape(k, ellipse_pts(q[0], q[1], 48, 22, ang + s_ * 0.5 * sx, 16), "#F6C2B2", line=rlin)
        oval(hx, hy, 82, 92, rosto, rlin)
        for dx, dy, r in ((-40, -80, 34), (0, -98, 38), (40, -80, 34)):    # topete de lã
            oval(hx + dx, hy + dy, r, r * 0.9, branco, lin)
        q = T(hx, hy + 6)
        _carinha(k, q[0], q[1], {"lid": P["lid"], "boca": max(0.0, min(1.0, P["mee"]))}, "#6A3A2E", "#FF8FA8", esc=1.15)


class Cerquinha(_Prop):
    """Cerquinha de madeira do campo (três estacas e duas travessas) — o carneirinho e a turma pulam por cima."""

    def __init__(self):
        super().__init__("cerquinha", "Cerquinha", (760, 340), (380, 310), 230, {})

    def paint(self, k, P):
        mad, lin = "#D9A066", "#9A6634"
        for y in (-170, -80):
            box(k, -330, y - 18, 330, y + 18, mad, line=lin, r=8)
        for x in (-290, 0, 290):
            shape(k, [(x - 28, 0), (x + 28, 0), (x + 28, -210), (x, -244), (x - 28, -210)], mad, line=lin, smooth=False)
            ln(k, [(x - 8, -40), (x - 8, -150)], dark(mad, 0.85), w=LINE * 0.7)


class Capim(_Prop):
    """Tufo de capim verdinho. `come` 0→1 vai sumindo de cima para baixo (nhac!)."""

    def __init__(self):
        super().__init__("capim", "Capim", (420, 320), (210, 300), 200, {"come": 0.0})

    def paint(self, k, P):
        g = 1.0 - 0.75 * max(0.0, min(1.0, P["come"]))
        for x, h, inc, col in ((-110, 170, -0.5, "#49B84F"), (-60, 230, -0.25, "#5CCB5F"), (0, 260, 0.0, "#49B84F"),
                               (60, 220, 0.3, "#5CCB5F"), (110, 160, 0.55, "#49B84F"), (-20, 190, 0.12, "#6BD86A")):
            hh = h * g
            shape(k, [(x - 22, 0), (x + inc * hh, -hh), (x + 22, 0)], col, line="#2E8B3E")


PROPS.update({"carneirinho": Carneirinho, "cerquinha": Cerquinha, "capim": Capim})


# ───────────────────────── 13 Andar de Pinguim ─────────────────────────


class Pinguim(_Prop):
    """Pinguim simpático "de casaca preta" com gravatinha vermelha. Canais:
    `anda` (fase contínua: cada +1 = um passinho de cada lado — ginga e pezinho grudado);
    `asas` 0→1 abre as asinhas (bate a asinha / tchau); `bico` 0→1 abre o bico; `barriga` 0→1 deita de barriga
    (escorregar no gelo / nadar); `pulo` 0→1 arco do pulo; `lado` 1 olha p/ direita, −1 p/ esquerda; `lid` fecha os olhos;
    `gravata` 1 mostra a gravatinha."""

    def __init__(self):
        super().__init__("pinguim", "Pinguim", (900, 760), (450, 720), 380,
                         {"anda": 0.0, "asas": 0.0, "bico": 0.0, "barriga": 0.0, "pulo": 0.0, "lado": 1.0, "lid": 0.0,
                          "gravata": 1.0})

    def paint(self, k, P):
        sx = 1.0 if P["lado"] >= 0 else -1.0
        fase = math.sin(2 * math.pi * P["anda"])
        bar = max(0.0, min(1.0, P["barriga"]))
        ginga = 0.15 * fase * (1 - bar)
        ang = ginga + 1.42 * bar * sx                                  # de barriga: cabeça para a frente (para onde olha)
        y0 = -170 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"]))) + 70 * bar
        piv = (0.0, -12.0 - 180 * bar)

        def T(x, y):
            x = x * sx
            dx, dy = x - piv[0], y - piv[1]
            c, s = math.cos(ang), math.sin(ang)
            return (piv[0] + dx * c - dy * s, piv[1] + dx * s + dy * c + y0)

        def oval(x, y, rx, ry, fill, line, a=0.0):
            q = T(x, y)
            shape(k, ellipse_pts(q[0], q[1], rx, ry, a * sx + ang, 24), fill, line=line)

        preto, plin, branco, blin, lar, llar = "#2E3A4F", "#1C2433", "#FFFFFF", "#C9D6E6", "#FF9A1F", "#C9661A"
        for side in (-1, 1):                                            # pezinhos de pato (pé grudadinho)
            lev = 22 * max(0.0, side * fase) * (1 - bar)
            q = T(side * 42 + 18, -8 - lev) if bar < 0.5 else T(side * 40, -8)
            shape(k, ellipse_pts(q[0], q[1], 46, 16, ang, 16), lar, line=llar)
        a = max(0.0, min(1.0, P["asas"]))
        for side in (-1, 1):                                            # asinhas (atrás do corpo quando fechadas)
            ombro = (side * 96, -275)
            th = side * (0.25 + 1.15 * a)                               # 0 = caída junto ao corpo, 1 = aberta
            ponta = (ombro[0] + math.sin(th) * 150, ombro[1] + math.cos(th) * 150)
            m = ((ombro[0] + ponta[0]) / 2, (ombro[1] + ponta[1]) / 2)
            oval(m[0], m[1], 30, 82, preto, plin, a=-th)
        oval(0, -195, 124, 178, preto, plin)                             # corpo (casaca)
        oval(0, -180, 90, 150, branco, blin)                             # barriga + rostinho branco
        oval(0, -300, 70, 46, branco, blin)
        q = T(0, -230)
        k.shape(ellipse_pts(q[0], q[1], 84, 120, ang, 24), fill=_rgba(branco), line=0)
        for side in (-1, 1):                                            # olhos e bochechas
            e = T(side * 32 + 6, -305)
            if P["lid"] > 0.5:
                ln(k, [(e[0] - 14, e[1]), (e[0], e[1] - 9), (e[0] + 14, e[1])], plin, w=LINE)
            else:
                shape(k, ellipse_pts(e[0], e[1], 15, 19, 0, 14), branco, line=plin)
                k.dot(e[0] + 3 * sx, e[1] + 4, 8, _rgba("#111111"))
            b = T(side * 58 + 6, -272)
            k.shape(ellipse_pts(b[0], b[1], 15, 9, 0, 12), fill=_rgba("#FF9AB0", 0.8), line=0)
        o = max(0.0, min(1.0, P["bico"]))                                 # bico de frente (abre no "pinguim!")
        if o > 0.1:
            q = T(0, -262)
            shape(k, ellipse_pts(q[0], q[1], 18, 8 + 10 * o, ang, 14), "#C63A3A", line=llar)
            shape(k, [T(-22, -258 + 4 * o), T(22, -258 + 4 * o), T(0, -236 + 8 * o)], lar, line=llar)
        shape(k, [T(-30, -284 - 6 * o), T(30, -284 - 6 * o), T(0, -252 - 8 * o)], lar, line=llar)
        if P.get("gravata", 1.0) > 0.5:                                  # gravatinha vermelha
            for side in (-1, 1):
                shape(k, [T(0, -226), T(side * 34, -244), T(side * 34, -206)], "#E9545D", line="#B83A42", smooth=False)
            q = T(0, -226)
            shape(k, ellipse_pts(q[0], q[1], 10, 10, 0, 12), "#E9545D", line="#B83A42")


PROPS.update({"pinguim": Pinguim})


# ───────────────────────── 14 Castelo de Areia ─────────────────────────

AREIA, AREIA_L, AREIA_E = "#F3D58A", "#C9A24E", "#E6C26E"


class CasteloAreia(_Prop):
    """Castelo de areia que cresce: `nivel` 0 = montinho, 1 = torre, 2 = + ponte e torre pequena, 3 = + bandeira;
    `derruba` 0→1 a onda desmancha (vira montinho achatado com pedacinhos)."""

    def __init__(self):
        super().__init__("castelo_areia", "Castelo de areia", (1000, 760), (500, 720), 460, {"nivel": 3.0, "derruba": 0.0})

    def paint(self, k, P):
        nv = max(0.0, min(3.0, P["nivel"]))
        d = max(0.0, min(1.0, P["derruba"]))
        esm = 1 - 0.85 * d                                              # altura que sobra quando a onda passa
        shape(k, ellipse_pts(0, -10, 300 + 60 * d, 46 + 10 * d, 0, 30), AREIA_E, line=AREIA_L)    # base espalhada
        if d > 0.6:
            for x, y, r in ((-260, -20, 26), (230, -14, 22), (-120, -40, 18), (300, -30, 16), (60, -46, 20)):
                shape(k, ellipse_pts(x, y, r, r * 0.7, 0, 12), AREIA, line=AREIA_L)
        h0 = 120 * esm
        shape(k, [(-220, -10), (220, -10), (200, -10 - h0), (-200, -10 - h0)], AREIA, line=AREIA_L, smooth=False)   # muralha
        if d < 0.7:
            for x in range(-200, 201, 50):                              # ameias
                box(k, x - 16, -10 - h0 - 26 * esm, x + 16, -10 - h0, AREIA, line=AREIA_L, r=3)
        if nv >= 1 and d < 0.9:                                          # torre do meio (feita com o baldinho)
            t = min(1.0, nv) * esm
            shape(k, [(-80, -10 - h0), (80, -10 - h0), (66, -10 - h0 - 200 * t), (-66, -10 - h0 - 200 * t)], AREIA, line=AREIA_L, smooth=False)
            for x in (-60, -20, 20, 60):
                box(k, x - 14, -10 - h0 - 200 * t - 26 * t, x + 14, -10 - h0 - 200 * t, AREIA, line=AREIA_L, r=3)
            shape(k, ellipse_pts(0, -10 - h0 - 110 * t, 22, 30 * t, 0, 14), "#8C6A2E", line=AREIA_L)          # janela
            for y in (-40, -90, -150):                                    # marquinhas do baldinho
                ln(k, [(-62, -10 - h0 + y * t * 0.9), (62, -10 - h0 + y * t * 0.9)], AREIA_L, w=LINE * 0.6)
        if nv >= 2 and d < 0.8:                                          # ponte + torrinhas laterais
            for sx in (-1, 1):
                shape(k, [(sx * 170 - 46, -10 - h0), (sx * 170 + 46, -10 - h0), (sx * 170 + 38, -10 - h0 - 90 * esm),
                          (sx * 170 - 38, -10 - h0 - 90 * esm)], AREIA, line=AREIA_L, smooth=False)
            shape(k, [(-60, -10), (60, -10), (60, -60 * esm), (40, -84 * esm), (-40, -84 * esm), (-60, -60 * esm)], "#8C6A2E", line=AREIA_L)
        if nv >= 3 and d < 0.5:                                          # bandeirinha no alto
            topo = -10 - h0 - 226 * esm
            ln(k, [(0, topo), (0, topo - 110)], "#7A5A2E", w=LINE * 1.2)
            shape(k, [(2, topo - 110), (78, topo - 92), (2, topo - 70)], "#E9545D", line="#B83A42", smooth=False)
        for x, y in ((-150, -50), (130, -60), (-40, -30)):                # conchinhas
            shape(k, ellipse_pts(x, y * esm, 12, 9, 0.3, 10), "#FFB3C7", line="#E07A9A")


class Siri(_Prop):
    """Siri (caranguejinho) vermelho-alaranjado: `anda` fase das perninhas (anda de ladinho), `pinca` 0→1 abre as pinças,
    `aceno` 0→1 levanta a pinça direita (tchauzinho), `pulo`, `lid`."""

    def __init__(self):
        super().__init__("siri", "Siri", (760, 560), (380, 520), 200, {"anda": 0.0, "pinca": 0.0, "aceno": 0.0, "pulo": 0.0, "lid": 0.0})

    def paint(self, k, P):
        cor, lin = "#F2603A", "#B83A1E"
        y0 = -90 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        f = math.sin(2 * math.pi * P["anda"])
        for side in (-1, 1):                                             # perninhas (3 de cada lado)
            for j in range(3):
                bx = side * (60 + 26 * j)
                lev = 14 * f * (1 if (j % 2 == 0) == (side > 0) else -1)
                ln(k, [(bx, y0 - 60), (bx + side * 40, y0 - 40 - lev), (bx + side * 52, y0 - 4 - max(0, lev))], lin, w=LINE * 1.5)
        a = max(0.0, min(1.0, P["aceno"]))
        for side in (-1, 1):                                             # braços + pinças
            up = a if side > 0 else 0.0
            om = (side * 100, y0 - 100)
            pin = (side * (170 - 40 * up), y0 - 170 - 120 * up)
            ln(k, [om, ((om[0] + pin[0]) / 2 + side * 20, (om[1] + pin[1]) / 2), pin], cor, w=LINE * 2.6)
            ab = 0.25 + 0.5 * max(0.0, min(1.0, P["pinca"]))
            shape(k, ellipse_pts(pin[0], pin[1], 34, 26, 0, 16), cor, line=lin)
            shape(k, [(pin[0] + side * 10, pin[1] - 8), (pin[0] + side * 60, pin[1] - 40 * ab - 10), (pin[0] + side * 30, pin[1] - 4)],
                  cor, line=lin, smooth=False)
        shape(k, ellipse_pts(0, y0 - 90, 120, 66, 0, 28), cor, line=lin)          # casco
        for side in (-1, 1):                                             # olhos no talinho
            ln(k, [(side * 30, y0 - 140), (side * 40, y0 - 186)], lin, w=LINE * 1.4)
            if P["lid"] > 0.5:
                ln(k, [(side * 40 - 12, y0 - 196), (side * 40, y0 - 188), (side * 40 + 12, y0 - 196)], "#222222", w=LINE)
            else:
                shape(k, ellipse_pts(side * 40, y0 - 196, 18, 20, 0, 14), "#FFFFFF", line=lin)
                k.dot(side * 40 + 3, y0 - 192, 8, _rgba("#1F1F1F"))
        ln(k, [(-30, y0 - 80), (0, y0 - 66), (30, y0 - 80)], "#7A2412", w=LINE * 1.2)
        for side in (-1, 1):
            k.shape(ellipse_pts(side * 66, y0 - 86, 14, 9, 0, 12), fill=_rgba("#FFB0A0", 0.85), line=0)


class Baldinho(_Prop):
    """Baldinho de praia vermelho com pazinha amarela. `vira` 0→1 vira de boca pra baixo (faz a torre); `cheio` 1 mostra areia."""

    def __init__(self):
        super().__init__("baldinho", "Baldinho e pazinha", (560, 520), (280, 480), 220, {"vira": 0.0, "cheio": 1.0})

    def paint(self, k, P):
        v = max(0.0, min(1.0, P["vira"]))
        ang = math.pi * v
        def T(x, y):
            c, s = math.cos(ang), math.sin(ang)
            cx, cy = 0.0, -90.0
            dx, dy = x - cx, y - cy
            return (cx + dx * c - dy * s, cy + dx * s + dy * c)
        shape(k, [T(-80, -170), T(80, -170), T(60, -10), T(-60, -10)], "#E9545D", line="#B83A42", smooth=False)
        shape(k, [T(-88, -180), T(88, -180), T(88, -160), T(-88, -160)], "#FF7A85", line="#B83A42", smooth=False)
        if P.get("cheio", 1.0) > 0.5 and v < 0.3:
            shape(k, ellipse_pts(0, -176, 76, 18, 0, 18), AREIA, line=AREIA_L)
        if v < 0.5:                                                        # alça e pazinha (somem com o balde virado)
            ln(k, [T(-80, -170), T(0, -250), T(80, -170)], "#B83A42", w=LINE * 1.1)
            ln(k, [(110, -10), (150, -200)], "#F2B21A", w=LINE * 2.2)
            shape(k, [(100, -10), (124, -10), (130, 30), (94, 30)], "#FFD23F", line="#C99A12", smooth=False)


class Onda(_Prop):
    """Onda do mar que chega na areia: crista azul com espuma branca enrolando. `altura` 0→1 tamanho; `quebra` 0→1 a espuma
    desaba para a frente (direção do `lado`)."""

    def __init__(self):
        super().__init__("onda", "Onda", (1300, 900), (650, 860), 520, {"altura": 1.0, "quebra": 0.0, "lado": 1.0})

    def paint(self, k, P):
        sx = 1.0 if P["lado"] >= 0 else -1.0
        h = 140 + 420 * max(0.0, min(1.0, P["altura"]))
        q = max(0.0, min(1.0, P["quebra"]))
        corpo = [(-500 * sx, 0), (-500 * sx, -h * 0.35), (-260 * sx, -h * 0.75), (0, -h), (170 * sx, -h * (0.95 - 0.4 * q)),
                 (280 * sx, -h * (0.7 - 0.5 * q)), (310 * sx, -h * 0.3 * (1 - q)), (500 * sx, 0)]   # cabe no quadro do nível (±650)
        shape(k, corpo, "#4FA8E8", line="#2E7FC0")
        shape(k, [(x * 0.92, y * 0.6) for x, y in corpo], "#7CC4F5", line="#4FA8E8")
        for j in range(7):                                                # espuma
            a = j / 6
            x = (-60 + 380 * a) * sx
            y = -h * (1 - 0.6 * a * (0.4 + q))
            shape(k, ellipse_pts(x, y, 46 - 3 * j, 36 - 2 * j, 0, 14), "#FFFFFF", line="#BFE0F5")
        for x in (-400, -160, 120):
            ln(k, [(x * sx, -h * 0.4), ((x + 80) * sx, -h * 0.45)], "#BFE6FF", w=LINE)


class Peixinho(_Prop):
    """Peixinho dourado com carinha: `nada` fase do rabinho; `boca` 0→1 (blub); `lado`."""

    def __init__(self):
        super().__init__("peixinho", "Peixinho", (560, 420), (280, 380), 170, {"nada": 0.0, "boca": 0.0, "lado": 1.0, "lid": 0.0})

    def paint(self, k, P):
        sx = 1.0 if P["lado"] >= 0 else -1.0
        w = math.sin(2 * math.pi * P["nada"]) * 22
        cor, lin = "#FF9A2E", "#C9661A"
        shape(k, [(-90 * sx, -110), (-190 * sx, -170 + w), (-170 * sx, -110), (-190 * sx, -50 + w)], cor, line=lin)   # rabo
        shape(k, ellipse_pts(0, -110, 120, 76, 0, 28), cor, line=lin)
        shape(k, [(-10 * sx, -180), (50 * sx, -210), (60 * sx, -176)], cor, line=lin)                                   # barbatana
        for x in (-40, 0):
            ln(k, [(x * sx, -170), ((x + 10) * sx, -60)], "#FFC56E", w=LINE)
        e = (56 * sx, -128)
        if P["lid"] > 0.5:
            ln(k, [(e[0] - 12, e[1]), (e[0], e[1] - 8), (e[0] + 12, e[1])], "#222222", w=LINE)
        else:
            shape(k, ellipse_pts(e[0], e[1], 18, 20, 0, 14), "#FFFFFF", line=lin)
            k.dot(e[0] + 4 * sx, e[1] + 3, 8, _rgba("#1F1F1F"))
        b = max(0.0, min(1.0, P["boca"]))
        shape(k, ellipse_pts(104 * sx, -96, 10, 6 + 10 * b, 0, 12), "#C63A3A", line=lin)
        k.shape(ellipse_pts(70 * sx, -96, 13, 8, 0, 12), fill=_rgba("#FF9AB0", 0.8), line=0)


PROPS.update({"castelo_areia": CasteloAreia, "siri": Siri, "baldinho": Baldinho, "onda": Onda, "peixinho": Peixinho})


class Aquario(_Prop):
    """AQUÁRIO redondo da vovó (Laurinha 39 "Dança do Peixinho!") em cima de um aparadorzinho de madeira: vidro com água
    azul-clara, pedrinhas coloridas, plantinha e o PEIXINHO DOURADO desenhado dentro (`peixe` 1 = está no aquário, 0 = fugiu).
    `agua` nível (0–1), `bolhas` fase das bolhinhas subindo, `respingo` 0→1 a água espirra pra cima (o gato pulou!),
    `nada` fase do rabinho, `boca` 0→1 (blub/risada), `lid` 1 = pisca, `px` −1…1 onde o peixe nada (de um lado ao outro).
    Origem = o chão (embaixo dos pés do aparador)."""

    def __init__(self):
        super().__init__("aquario", "Aquário", (900, 1100), (450, 1060), 520,
                         {"agua": 1.0, "bolhas": 0.0, "respingo": 0.0, "peixe": 1.0, "nada": 0.0, "boca": 0.0, "lid": 0.0, "px": 0.0})

    def paint(self, k, P):
        mad, mad2 = "#C98A4E", "#9A6535"
        for sx in (-1, 1):                                                         # pés do aparador
            shape(k, [(sx * 230, 0), (sx * 250, 0), (sx * 270, -330), (sx * 220, -330)], mad2, line=dark(mad2), smooth=False)
        shape(k, [(-330, -330), (330, -330), (330, -380), (-330, -380)], mad, line=dark(mad), smooth=False)   # tampo
        shape(k, [(-300, -380), (300, -380), (300, -400), (-300, -400)], mad2, line=dark(mad2), smooth=False)
        cy, r = -650, 260                                                          # o vidro redondo
        shape(k, ellipse_pts(0, cy, r, r * 0.96, 0, 48), "#E6F7FF", line="#7FC4EE", alpha=0.55, w=LINE * 1.4)
        nv = max(0.0, min(1.0, P["agua"]))
        topo = cy + r * 0.96 - (2 * r * 0.96) * 0.78 * nv                         # superfície da água
        pts = [(math.cos(a) * r * 0.97, cy + math.sin(a) * r * 0.93) for a in [i * math.pi / 40 for i in range(41)]]
        agua = [(x, max(y, topo)) for x, y in pts if y >= topo - 1]
        if len(agua) > 3:
            shape(k, agua, "#7FD3F5", alpha=0.55, smooth=True)
            ln(k, [(x, topo) for x in range(-int(r * 0.9), int(r * 0.9), 40)], "#FFFFFF", w=LINE, alpha=0.6)
        for j, (x, cor) in enumerate(((-120, "#FF8AB0"), (-60, "#FFD23F"), (0, "#7CD67C"), (60, "#9B8CFF"), (120, "#FF9A2E"))):
            shape(k, ellipse_pts(x, cy + r * 0.86, 34, 18, 0, 12), cor, line=dark(cor))   # pedrinhas
        for j, x0 in enumerate((-150, -120)):                                      # plantinha
            ln(k, [(x0, cy + r * 0.8), (x0 - 20, cy + r * 0.45), (x0 + 10, cy + r * 0.15)], "#3FA34D", w=LINE * 2.2)
        if P["peixe"] > 0.5:                                                       # o peixinho dourado nadando dentro
            pxx = P["px"] * r * 0.45
            self._peixe(k, pxx, cy + r * 0.25, 0.75, 1.0 if P["nada"] % 2 < 1 else 1.0, P)
        b = P["bolhas"]
        for j in range(4):                                                         # bolhinhas subindo
            fase = (b + j * 0.25) % 1.0
            y = cy + r * 0.8 - fase * (r * 1.5)
            if y > topo:
                shape(k, ellipse_pts(-40 + j * 40, y, 12, 12, 0, 10), "#FFFFFF", line="#7FC4EE", alpha=0.8)
        rp = max(0.0, min(1.0, P["respingo"]))
        if rp > 0.02:                                                              # respingo: a água pula pra cima
            for j in range(9):
                a = math.pi * (0.15 + 0.7 * j / 8)
                d = 60 + 260 * rp
                x, y = -math.cos(a) * d, topo - math.sin(a) * d
                shape(k, ellipse_pts(x, y, 20 * (1.1 - rp), 26 * (1.1 - rp), 0, 12), "#9BD8F5", line="#5FB3E3", alpha=1 - 0.6 * rp)
        shape(k, ellipse_pts(-r * 0.5, cy - r * 0.5, r * 0.16, r * 0.08, -0.7, 16), "#FFFFFF", alpha=0.85)   # brilho do vidro
        ln(k, [(math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.6) for a in [i * 0.1 for i in range(-26, -14)]],
           "#FFFFFF", w=LINE * 1.3, alpha=0.6)
        shape(k, ellipse_pts(0, cy - r * 0.93, r * 0.62, 26, 0, 24), "#BFE6FF", line="#7FC4EE", alpha=0.7)   # boca do aquário

    def _peixe(self, k, ox, oy, sc, sx, P):
        w = math.sin(2 * math.pi * P["nada"]) * 22
        cor, lin = "#FF9A2E", "#C9661A"
        T = lambda x, y: (ox + x * sc, oy + (y + 110) * sc)                       # noqa: E731
        shape(k, [T(-90 * sx, -110), T(-190 * sx, -170 + w), T(-170 * sx, -110), T(-190 * sx, -50 + w)], cor, line=lin)
        shape(k, ellipse_pts(ox, oy, 120 * sc, 76 * sc, 0, 28), cor, line=lin)
        shape(k, [T(-10 * sx, -180), T(50 * sx, -210), T(60 * sx, -176)], cor, line=lin)
        e = T(56 * sx, -128)
        if P["lid"] > 0.5:
            ln(k, [(e[0] - 12 * sc, e[1]), (e[0], e[1] - 8 * sc), (e[0] + 12 * sc, e[1])], "#222222", w=LINE)
        else:
            shape(k, ellipse_pts(e[0], e[1], 18 * sc, 20 * sc, 0, 14), "#FFFFFF", line=lin)
            k.dot(e[0] + 4 * sx * sc, e[1] + 3 * sc, 8 * sc, _rgba("#1F1F1F"))
        bb = max(0.0, min(1.0, P["boca"]))
        q = T(104 * sx, -96)
        shape(k, ellipse_pts(q[0], q[1], 10 * sc, (6 + 10 * bb) * sc, 0, 12), "#C63A3A", line=lin)


PROPS.update({"aquario": Aquario})


class Varal(_Prop):
    """Fofolucos 16 "Dança do Fantasminha!": o VARAL do quintal — dois postes de madeira, a corda com caimento e 4 LENÇÓIS
    presos com pregadores (branco, branco, azul-claro de listras, rosinha) balançando no vento (`vento` = fase). `falta` =
    qual lençol NÃO está (1–4; 0 = todos: o Teco puxou um), `vazio` 1 = nenhum lençol, `forte` 0–1 = rajada (os lençóis voam pro lado, para o
    "soprou um vento forte"). ~1500 de largura, postes de 640. Origem = meio do chão entre os postes."""

    def __init__(self):
        super().__init__("varal", "Varal com lençóis", (1700, 820), (850, 780), 640, {"vento": 0.0, "falta": 0.0, "forte": 0.0,
                                                                                      "vazio": 0.0})

    CORES = (("#FFFFFF", "#E3E8F5", None), ("#FFFFFF", "#E3E8F5", None), ("#BFE3FF", "#9CCBF0", "#8CC4F5"),
             ("#FFD3E6", "#F5B4CF", None))

    def paint(self, k, P):
        X = 720
        TOPO = -600
        for sx in (-X, X):                                        # postes de madeira com o travessão
            shape(k, [(sx - 16, 0), (sx + 16, 0), (sx + 14, TOPO - 20), (sx - 14, TOPO - 20)], "#9A6A3C", smooth=False)
            shape(k, [(sx - 44, TOPO - 4), (sx + 44, TOPO - 4), (sx + 44, TOPO + 14), (sx - 44, TOPO + 14)], "#7E5430", smooth=False)
            shape(k, ellipse_pts(sx, 2, 40, 10, 0, 14), "#000000", alpha=0.12)

        def corda(x):                                             # a corda cai no meio
            t = (x + X) / (2 * X)
            return TOPO + 5 + 70 * 4 * t * (1 - t)
        ln(k, [(x, corda(x)) for x in range(-X, X + 1, 60)], "#F2F2F2", w=7)
        fase, forte = P["vento"], max(0.0, min(1.0, P.get("forte", 0.0)))
        falta = int(round(P.get("falta", 0.0)))
        larg, alt = 260, 330
        for j in range(0 if P.get("vazio", 0.0) >= 0.5 else 4):     # `vazio`: a turma levou TODOS os lençóis
            if falta == j + 1:
                continue
            x0 = -X + 120 + j * 350
            x1 = x0 + larg
            cor, cor2, listra = self.CORES[j]
            onda = math.sin(2 * math.pi * (fase + j * 0.27))
            voa = forte * (0.7 + 0.3 * math.sin(2 * math.pi * (fase * 2 + j * 0.4)))
            dxb = 34 * onda + 260 * voa                               # a barra vai pro lado (vento) e sobe na rajada
            dyb = -150 * voa
            topo = [(x0, corda(x0)), (x0 + larg / 2, corda(x0 + larg / 2)), (x1, corda(x1))]
            base = []
            n = 6
            for i in range(n + 1):                                   # barra de baixo ondulando
                t = i / n
                x = x1 - t * larg + dxb
                y = corda(x1 - t * larg) + alt + dyb * (0.6 + 0.4 * t) + 12 * math.sin(2 * math.pi * (fase * 1.5 + t + j * 0.3))
                base.append((x, y))
            pano = topo + [(x1 + dxb * 0.55, corda(x1) + alt * 0.5 + dyb * 0.4)] + base + [(x0 + dxb * 0.55, corda(x0) + alt * 0.5 + dyb * 0.4)]
            shape(k, pano, cor)
            sombra = [(bx, by) for bx, by in base] + [(base[-1][0] + 2, base[-1][1] - 40), (base[0][0] - 2, base[0][1] - 40)]
            shape(k, sombra, cor2, alpha=0.9)                          # dobrinha mais escura perto da barra
            if listra:
                for yy in (0.3, 0.55):
                    ya, yb = corda(x0) + alt * yy, corda(x1) + alt * yy
                    ln(k, [(x0 + dxb * yy + 10, ya + dyb * yy), (x1 + dxb * yy - 10, yb + dyb * yy)], listra, w=14)
            for px in (x0 + 30, x1 - 30):                            # pregadores coloridos
                py = corda(px)
                shape(k, [(px - 9, py - 18), (px + 9, py - 18), (px + 9, py + 22), (px - 9, py + 22)],
                      ("#FF6AB2", "#FFD23F", "#46D677", "#FF8A3D")[j], smooth=False)


class Presente(_Prop):
    """PRESENTE GRANDE da vovó escondido no jardim (Laurinha 40 "Quente ou Frio?"): caixa azul com fita amarela e laço.
    `abre` 0→1 a tampa pula pra cima e cai de lado · `picole` 0→1 o PICOLÉ DE MORANGO (com carinha) sobe de dentro ·
    `derrete` 0→1 o picolé derrete (encolhe, pinga, a carinha se assusta) e a caixa vira SUCO (transborda pelas bordas) ·
    `espirra` 0→1 o suco espirra pra cima · `brilho` 0→1 estrelinhas em volta (achou!) · `fase` contínua (brilho/suco).
    Origem = meio de baixo da caixa (no chão)."""

    def __init__(self):
        super().__init__("presente", "Presente", (1100, 1200), (550, 1120), 320,
                         {"abre": 0.0, "picole": 0.0, "derrete": 0.0, "espirra": 0.0, "brilho": 0.0, "fase": 0.0})

    def paint(self, k, P):
        azul, azul2, fita, fita2 = "#3C8BF0", "#2F6FCC", "#FFD23F", "#C99A1A"
        rosa, rosa2 = "#F2577A", "#C93D62"
        W2, TOP = 180, -300
        ab = max(0.0, min(1.0, P["abre"]))
        dr = max(0.0, min(1.0, P["derrete"]))
        fs = P["fase"]
        pc = max(0.0, min(1.0, P["picole"]))
        if pc > 0.01 and dr < 0.98:                                          # o picolé (atrás da frente da caixa)
            alt = 330 * (1 - 0.85 * dr)
            base = TOP + 150 - 250 * pc + 200 * dr
            box(k, -14, base, 14, base + 230, "#E8C27A", line="#B98A3E", r=6)    # o palito entra na caixa
            topo = base - alt
            pts = [(-70, base), (-70, topo + 40), (-55, topo + 8), (0, topo - 4), (55, topo + 8), (70, topo + 40), (70, base)]
            shape(k, pts, "#FF6F91", line=rosa2)
            if dr > 0.05:                                                    # derretendo: escorre pelos lados
                for sx, L_ in ((-1, 0.5), (1, 0.75)):
                    yb = topo + 60
                    shape(k, [(sx * 70, yb), (sx * 70, yb + 70 * L_ * (1 + dr)), (sx * 62, yb + 90 * L_ * (1 + dr)),
                              (sx * 54, yb + 70 * L_ * (1 + dr)), (sx * 54, yb)], "#FF6F91", line=rosa2)
            if dr < 0.2:
                shape(k, [(-70, topo + 70), (-62, topo + 18), (0, topo + 4), (62, topo + 18), (70, topo + 70)], "#FFB3C6", line=rosa2)
            for dx, dy in ((-34, 0.55), (30, 0.7), (-10, 0.85)):              # sementinhas
                k.dot(dx, base - alt * dy + 40, 5, _rgba("#FFE3EA"))
            if alt > 120:                                                     # carinha (feliz → assustada quando derrete)
                ey = base - alt * 0.45
                for sx in (-1, 1):
                    k.dot(sx * 24, ey, 9, _rgba("#534946"))
                    k.dot(sx * 24 + 3, ey - 3, 3, _rgba("#FFFFFF"))
                if dr < 0.15:
                    ln(k, [(-16, ey + 26), (0, ey + 36), (16, ey + 26)], "#534946", w=LINE * 0.9)
                else:
                    shape(k, ellipse_pts(0, ey + 32, 11, 14, 0, 14), "#7A2E3E", line="#534946")
            for j in range(3 if dr > 0.05 else 0):                            # pingos caindo do picolé
                fase_ = (fs * 1.3 + j / 3) % 1.0
                x = (-50, 8, 52)[j]
                y = topo + 60 + (base - topo) * fase_
                shape(k, [(x - 8, y), (x + 8, y), (x, y + 22)], rosa, line=rosa2, smooth=False)
        box(k, -W2, TOP, W2, 0, azul, line=azul2, r=12)                       # a caixa
        shape(k, [(-W2 + 20, TOP + 30), (-W2 + 60, TOP + 30), (-W2 + 60, -40), (-W2 + 20, -40)], "#5AA2F5", line=None, smooth=False,
              alpha=0.7)
        box(k, -26, TOP, 26, 0, fita, line=fita2, r=4)
        if dr > 0.45:                                                         # virou SUCO: a caixa cheia de suco de morango
            cheio = min(1.0, (dr - 0.45) / 0.4)
            shape(k, ellipse_pts(0, TOP + 4, (W2 - 8) * (0.5 + 0.5 * cheio), 26, 0, 30), rosa, line=rosa2)
            shape(k, ellipse_pts(-50 + 20 * math.sin(fs * 6), TOP + 2, 26, 6, 0, 12), "#FF9DB4", line=None)
            for j, (x, L_) in enumerate(((-140, 150), (-60, 90), (80, 200), (150, 120))):   # escorrendo pela caixa
                Lj = L_ * cheio
                if Lj > 10:
                    shape(k, [(x - 16, TOP), (x + 16, TOP), (x + 13, TOP + Lj), (x, TOP + Lj + 18), (x - 13, TOP + Lj)], rosa,
                          line=rosa2)
        # a tampa: em cima da caixa; abrindo, pula pra cima e tomba pro lado
        k.c.save()
        dx_, dy_ = 260 * ab, -280 * math.sin(math.pi * min(1.0, ab * 1.2)) * (1 - 0.5 * ab) + 230 * max(0.0, ab - 0.6) / 0.4
        k.c.translate(dx_, dy_)
        k.c.rotate(60 * ab, W2, TOP)
        box(k, -W2 - 18, TOP - 54, W2 + 18, TOP + 6, azul, line=azul2, r=12)
        box(k, -26, TOP - 54, 26, TOP + 6, fita, line=fita2, r=4)
        for sx in (-1, 1):                                                    # o laço
            shape(k, ellipse_pts(sx * 52, TOP - 86, 54, 34, sx * 0.35, 20), fita, line=fita2)
        shape(k, ellipse_pts(0, TOP - 70, 22, 22, 0, 14), fita, line=fita2)
        k.c.restore()
        ep = max(0.0, min(1.0, P["espirra"]))
        if 0.02 < ep < 0.99:                                                  # o suco espirra pra cima
            for j in range(8):
                a = math.pi * (0.1 + 0.8 * j / 7)
                d = 60 + 420 * ep
                x, y = -math.cos(a) * d * 0.9, TOP - math.sin(a) * d + 300 * ep * ep
                shape(k, ellipse_pts(x, y, 20 * (1.1 - ep), 26 * (1.1 - ep), 0, 12), rosa, line=rosa2, alpha=1 - 0.4 * ep)
        br = max(0.0, min(1.0, P["brilho"]))
        if br > 0.02:                                                         # estrelinhas: ACHOU!
            for j in range(6):
                a = j * math.pi / 3 + fs * 0.8
                r = 300 + 30 * math.sin(fs * 5 + j)
                _estrela(k, math.cos(a) * r, TOP * 0.5 + math.sin(a) * r * 0.75, (26 + 10 * math.sin(fs * 7 + j)) * br, "#FFE14D")


class Caldeirao(_Prop):
    """CALDEIRÃO de sopa do Nhoque cozinheiro (Fofolucos 15 "Sopa de Monstrinho!"), chapado SEM contorno (bíblia dos
    Fofolucos): panelão roxo-escuro de pezinhos, SOPA VERDE-LIMÃO borbulhando, fumacinha subindo, MINHOCA DE GELATINA
    saindo da sopa e OLHO DE BALA boiando (de mentirinha) e a COLHER DE PAU mexendo.
    `borbulha`/`fumaca` fases · `mexe` fase da colher rodando (0 = parada) · `cheio` nível da sopa (0 = lambeu até o fundo)
    · `minhoca`/`olho` 0/1 · `respinga` 0→1 respingos pra cima. Origem = meio de baixo (os pezinhos)."""

    def __init__(self):
        super().__init__("caldeirao", "Caldeirão", (1200, 1000), (600, 960), 480,
                         {"borbulha": 0.0, "fumaca": 0.0, "mexe": 0.0, "cheio": 1.0, "minhoca": 1.0, "olho": 1.0, "respinga": 0.0})

    def paint(self, k, P):
        roxo, roxo2, borda = "#4B2C7A", "#3A2061", "#6A44A8"
        sopa, sopa2 = "#9BE34A", "#7CCB2F"
        for sx in (-1, 1):                                                       # pezinhos
            shape(k, ellipse_pts(sx * 220, -20, 55, 30, 0, 16), roxo2, line=None)
        shape(k, ellipse_pts(0, -260, 360, 250, 0, 48), roxo, line=None)          # barriga do caldeirão
        shape(k, ellipse_pts(-150, -330, 70, 120, -0.3, 20), "#5E3A94", line=None, alpha=0.8)   # brilho
        cy = -470                                                                 # boca
        shape(k, ellipse_pts(0, cy, 330, 70, 0, 40), borda, line=None)
        ch = max(0.0, min(1.0, P["cheio"]))
        if ch > 0.02:
            shape(k, ellipse_pts(0, cy + 8, 300 * (0.6 + 0.4 * ch), 52 * (0.6 + 0.4 * ch), 0, 40), sopa, line=None)
            fb = P["borbulha"]
            for j in range(6):                                                    # bolhas da sopa
                fase = (fb + j * 0.17) % 1.0
                x = -200 + j * 80
                rr = 10 + 18 * math.sin(math.pi * fase)
                shape(k, ellipse_pts(x, cy + 4 - 8 * fase, rr, rr * 0.8, 0, 12), sopa2 if j % 2 else "#B8F070", line=None)
            if P["olho"] > 0.5:                                                   # olho de bala boiando
                ox = 120 + 20 * math.sin(fb * 2 * math.pi)
                shape(k, ellipse_pts(ox, cy - 10, 34, 34, 0, 20), "#FFFFFF", line=None)
                shape(k, ellipse_pts(ox + 6, cy - 10, 17, 17, 0, 16), "#46B4FF", line=None)
                shape(k, ellipse_pts(ox + 8, cy - 10, 8, 8, 0, 12), "#1F1F1F", line=None)
            if P["minhoca"] > 0.5:                                                # minhoca de gelatina saindo da sopa
                pts = [(-120 + 14 * math.sin(j * 0.8 + fb * 6), cy - 10 - j * 16) for j in range(9)]
                for j in range(len(pts) - 1):
                    ln(k, [pts[j], pts[j + 1]], ("#FF8FC8", "#7CE06A")[j // 4 % 2], w=26)
                x, y = pts[-1]
                k.dot(x - 6, y - 2, 5, _rgba("#1F1F1F")); k.dot(x + 6, y - 2, 5, _rgba("#1F1F1F"))
        else:
            shape(k, ellipse_pts(0, cy + 8, 290, 48, 0, 40), roxo2, line=None)   # vazio: o fundo escuro
        m = P["mexe"]
        if m > 0.01:                                                              # a colher de pau rodando
            a = m * 2 * math.pi
            px, py = 150 * math.cos(a), cy + 18 * math.sin(a)
            ln(k, [(px, py + 10), (px * 0.6 + 40, cy - 330)], "#B9803F", w=24)
        fm = P["fumaca"]
        for j in range(3):                                                        # fumacinha
            fase = (fm + j / 3) % 1.0
            x = -120 + j * 120 + 30 * math.sin(fase * 6)
            y = cy - 80 - 260 * fase
            shape(k, ellipse_pts(x, y, 50 + 40 * fase, 40 + 30 * fase, 0, 18), "#FFFFFF", line=None, alpha=0.55 * (1 - fase))
        rp = max(0.0, min(1.0, P["respinga"]))
        if rp > 0.02:
            for j in range(7):
                a = math.pi * (0.15 + 0.7 * j / 6)
                d = 80 + 260 * rp
                shape(k, ellipse_pts(-math.cos(a) * d, cy - math.sin(a) * d, 18 * (1.1 - rp), 22 * (1.1 - rp), 0, 12),
                      sopa, line=None, alpha=1 - 0.5 * rp)


PROPS.update({"caldeirao": Caldeirao})


# ───────────────────────── 15 Bolha de Sabão ─────────────────────────


class Bolha(_Prop):
    """Bolha de sabão transparente com reflexo de arco-íris. `tam` 0→1 cresce (assoprando); `estoura` 0→1 vira respingos
    (ploc!); `balanco` −1…1 ondula (achata de um lado). A origem é o FUNDO da bolha (para ela 'carregar' quem está dentro)."""

    def __init__(self):
        super().__init__("bolha", "Bolha de sabão", (1000, 980), (500, 900), 420, {"tam": 1.0, "estoura": 0.0, "balanco": 0.0,
                                                                                     "peixe": 0.0, "nada": 0.0, "boca": 0.0, "lid": 0.0, "lado": 1.0})

    def paint(self, k, P):
        t = max(0.0, min(1.0, P["tam"]))
        e = max(0.0, min(1.0, P["estoura"]))
        r = 40 + 340 * t
        cy = -r - 10
        sq = 0.06 * math.sin(math.pi * P["balanco"])
        if e < 0.15:
            shape(k, ellipse_pts(0, cy, r * (1 + sq), r * (1 - sq), 0, 48), "#D8F2FF", line="#4FA8E8", alpha=0.34, w=LINE * 1.5)
            if P.get("peixe", 0.0) > 0.5:                    # Laurinha 39: o PEIXINHO DOURADO viajando dentro da bolha (cor viva)
                Aquario._peixe(self, k, 0.0, cy + r * 0.05, r / 380 * 0.95, 1.0 if P.get("lado", 1.0) >= 0 else -1.0, P)
            ln(k, [(math.cos(a) * r * 0.93 * (1 + sq), cy + math.sin(a) * r * 0.93 * (1 - sq)) for a in [i * 0.2 for i in range(33)]],
               "#FFFFFF", w=LINE * 1.2, alpha=0.7)                                  # borda brilhante por dentro
            for j, (cor, d) in enumerate((("#FF9AC8", 0.86), ("#FFE066", 0.80), ("#9BE7FF", 0.74))):   # reflexos de arco-íris
                a0 = 3.6 + 0.12 * j
                pts = [(math.cos(a0 + i * 0.09) * r * d, cy + math.sin(a0 + i * 0.09) * r * d) for i in range(14)]
                ln(k, pts, cor, w=LINE * 1.6, alpha=0.7)
            shape(k, ellipse_pts(-r * 0.42, cy - r * 0.45, r * 0.16, r * 0.09, -0.6, 16), "#FFFFFF", alpha=0.9)        # brilho
            k.dot(-r * 0.2, cy - r * 0.62, max(4, r * 0.035), _rgba("#FFFFFF", 0.9))
        else:                                                              # ploc! respingos e tracinhos
            for j in range(12):
                a = j * math.pi / 6
                d = r * (0.6 + 0.5 * e)
                x, y = math.cos(a) * d, cy + math.sin(a) * d
                shape(k, ellipse_pts(x, y, 10 * (1 - e) + 4, 10 * (1 - e) + 4, 0, 10), "#BFE6FF", line="#7FC4EE", alpha=1 - 0.7 * e)
                ln(k, [(math.cos(a) * r * 0.35, cy + math.sin(a) * r * 0.35), (math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55)],
                   "#9BD3F5", w=LINE, alpha=max(0.0, 1 - e))


class Gato(_Prop):
    """Gatinho laranja listrado, sentado. `miau` 0→1 abre a boca; `assusta` 0→1 olhos arregalados e pelo arrepiado;
    `aceno` 0→1 levanta a patinha; `rabo` fase do rabo; `lado`; `lid`."""

    def __init__(self):
        super().__init__("gato", "Gato", (760, 760), (380, 720), 330,
                         {"miau": 0.0, "assusta": 0.0, "aceno": 0.0, "rabo": 0.0, "lado": 1.0, "lid": 0.0})

    def paint(self, k, P):
        sx = 1.0 if P["lado"] >= 0 else -1.0
        cor, lin, cl = "#FF9F43", "#C96F1E", "#FFE3C2"
        a = max(0.0, min(1.0, P["assusta"]))
        w = math.sin(2 * math.pi * P["rabo"]) * 30
        ln(k, [(-90 * sx, -40), (-170 * sx, -90 + w * 0.3), (-190 * sx, -190 + w), (-150 * sx, -230 + w)], lin, w=LINE * 5)   # rabo
        ln(k, [(-90 * sx, -40), (-170 * sx, -90 + w * 0.3), (-190 * sx, -190 + w), (-150 * sx, -230 + w)], cor, w=LINE * 3.6)
        shape(k, ellipse_pts(0, -95, 105, 95, 0, 28), cor, line=lin)                        # corpo
        shape(k, ellipse_pts(0, -80, 55, 60, 0, 20), cl, line=lin)                          # barriguinha
        for s_ in (-1, 1):                                                                  # patinhas da frente
            up = 90 * max(0.0, min(1.0, P["aceno"])) if s_ * sx > 0 else 0
            shape(k, ellipse_pts(s_ * 45, -14 - up, 26, 18, 0, 14), cl, line=lin)
        hy = -230
        if a > 0.3:                                                                         # pelo arrepiado
            for j in range(9):
                ang = math.pi * (1.05 + 0.9 * j / 8)
                ln(k, [(math.cos(ang) * 95, hy + math.sin(ang) * 85), (math.cos(ang) * (95 + 26 * a), hy + math.sin(ang) * (85 + 26 * a))], lin, w=LINE)
        for s_ in (-1, 1):                                                                  # orelhas
            shape(k, [(s_ * 30, hy - 70), (s_ * 85, hy - 125 - 20 * a), (s_ * 92, hy - 40)], cor, line=lin, smooth=False)
            shape(k, [(s_ * 45, hy - 72), (s_ * 80, hy - 108 - 20 * a), (s_ * 82, hy - 55)], "#FFB3C1", smooth=False)
        shape(k, ellipse_pts(0, hy, 100, 88, 0, 28), cor, line=lin)                          # cabeça
        for x in (-40, 0, 40):                                                              # listrinhas
            ln(k, [(x, hy - 86), (x * 0.8, hy - 60)], lin, w=LINE * 1.2)
        shape(k, ellipse_pts(0, hy + 30, 46, 32, 0, 18), cl, line=lin)                      # focinho
        for s_ in (-1, 1):
            ex = s_ * 36
            if P["lid"] > 0.5:
                ln(k, [(ex - 14, hy - 10), (ex, hy - 18), (ex + 14, hy - 10)], "#3A2A1A", w=LINE)
            else:
                rr = 14 + 8 * a
                shape(k, ellipse_pts(ex, hy - 12, rr, rr * 1.15, 0, 14), "#FFFFFF", line=lin)
                k.dot(ex + 3 * sx, hy - 8, 7 - 3 * a, _rgba("#2A1A0A"))
            for dy in (-6, 6):                                                              # bigodes
                ln(k, [(s_ * 40, hy + 30 + dy), (s_ * 110, hy + 22 + dy * 1.6)], "#7A5030", w=LINE * 0.7)
        shape(k, [(-10, hy + 16), (10, hy + 16), (0, hy + 27)], "#FF7FA0", line="#C9506E", smooth=False)   # narizinho
        m = max(0.0, min(1.0, P["miau"]))
        if m > 0.1:
            shape(k, ellipse_pts(0, hy + 44, 14, 6 + 16 * m, 0, 14), "#8A2E3E", line=lin)
        else:
            ln(k, [(-16, hy + 38), (0, hy + 44), (16, hy + 38)], lin, w=LINE)


class Potinho(_Prop):
    """Potinho de fazer bolha (rosa, tampinha amarela) com a varinha de argola ao lado."""

    def __init__(self):
        super().__init__("potinho", "Potinho de bolha", (420, 460), (210, 420), 200, {"varinha": 1.0})

    def paint(self, k, P):
        shape(k, [(-60, 0), (60, 0), (55, -150), (-55, -150)], "#FF7FB8", line="#D14F8C", smooth=False)
        shape(k, [(-50, -10), (50, -10), (46, -100), (-46, -100)], "#CFEFFF", alpha=0.6)
        box(k, -45, -190, 45, -150, "#FFD23F", line="#D9A520", r=8)
        if P.get("varinha", 1.0) > 0.5:
            ln(k, [(110, 0), (130, -230)], "#FFD23F", w=LINE * 1.6)
            shape(k, ellipse_pts(134, -268, 34, 34, 0, 20), "#CFEFFF", line="#FFD23F", alpha=0.4)


PROPS.update({"bolha": Bolha, "gato": Gato, "potinho": Potinho})


# ───────────────────────── 17 Que Forma É Essa? ─────────────────────────


class ComidaForma(_Prop):
    """Comida-personagem com uma forma geométrica: `tipo` 0 pizza (círculo), 1 torrada (quadrado), 2 queijo (triângulo),
    3 ovo (oval), 4 presente (quadrado com laço). `brilho` 0→1 acende o contorno da forma (a resposta: "círculo!");
    `pulo` 0→1 pulinho; `boca` abre a boquinha; `lid` fecha os olhos."""

    FORMAS = ("circulo", "quadrado", "triangulo", "oval", "quadrado")

    def __init__(self):
        super().__init__("comida_forma", "Comida com forma", (700, 700), (350, 660), 300,
                         {"tipo": 0.0, "brilho": 0.0, "pulo": 0.0, "boca": 0.0, "lid": 0.0})

    def _contorno(self, k, forma, cy, esc, cor, w):
        if forma == "circulo":
            pts = [(math.cos(a) * 150 * esc, cy + math.sin(a) * 150 * esc) for a in [i * 0.2 for i in range(33)]]
        elif forma == "quadrado":
            s = 150 * esc
            pts = [(-s, cy - s), (s, cy - s), (s, cy + s), (-s, cy + s), (-s, cy - s)]
        elif forma == "triangulo":
            pts = [(-170 * esc, cy + 120 * esc), (0, cy - 160 * esc), (170 * esc, cy + 120 * esc), (-170 * esc, cy + 120 * esc)]
        else:
            pts = [(math.cos(a) * 118 * esc, cy + math.sin(a) * 158 * esc) for a in [i * 0.2 for i in range(33)]]
        ln(k, pts, cor, w=w)

    def paint(self, k, P):
        t = int(round(max(0.0, min(4.0, P["tipo"]))))
        y0 = -120 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        cy = -170 + y0
        b = max(0.0, min(1.0, P["brilho"]))
        forma = self.FORMAS[t]
        if b > 0.02:                                                     # brilho da forma (fica atrás)
            self._contorno(k, forma, cy, 1.0 + 0.12 * b, "#FFF27A", LINE * (6 + 6 * b))
        if t == 0:                                                       # pizza
            shape(k, ellipse_pts(0, cy, 140, 140, 0, 36), "#E9A15A", line="#B9712E")
            shape(k, ellipse_pts(0, cy, 118, 118, 0, 36), "#FFCE4A", line="#E0A020")
            for x, y in ((-60, -50), (55, -40), (-20, 55), (70, 50), (-75, 25)):
                shape(k, ellipse_pts(x, cy + y, 20, 20, 0, 14), "#E9545D", line="#B83A42")
        elif t == 1:                                                     # torrada
            box(k, -135, cy - 135, 135, cy + 135, "#B97A2E", line="#8A5520", r=26)
            box(k, -112, cy - 112, 112, cy + 112, "#F2C27A", line="#D19A50", r=18)
        elif t == 2:                                                     # queijo
            shape(k, [(-150, cy + 105), (0, cy - 140), (150, cy + 105)], "#FFD23F", line="#D9A520", smooth=False)
            for x, y, r in ((-40, 40, 18), (45, 60, 14), (0, -20, 12), (70, 20, 10)):
                shape(k, ellipse_pts(x, cy + y, r, r, 0, 12), "#F2B21F", line="#D9A520")
        elif t == 3:                                                     # ovo
            shape(k, ellipse_pts(0, cy, 105, 140, 0, 36), "#FFF8EC", line="#D9CBB4")
        else:                                                            # presente
            box(k, -130, cy - 130, 130, cy + 130, "#3C8BF0", line="#2A64B8", r=10)
            box(k, -22, cy - 130, 22, cy + 130, "#FFD23F", line="#D9A520", r=4)
            box(k, -130, cy - 22, 130, cy + 22, "#FFD23F", line="#D9A520", r=4)
            for s_ in (-1, 1):
                shape(k, [(0, cy - 130), (s_ * 70, cy - 190), (s_ * 80, cy - 140)], "#FFD23F", line="#D9A520", smooth=False)
        if b > 0.02:                                                     # contorno aceso por cima (bem visível)
            self._contorno(k, forma, cy, 1.0 + 0.12 * b, "#FF7A00", LINE * 1.6)
        _carinha(k, 0, cy + (25 if t != 2 else 45), {"lid": P["lid"], "boca": P["boca"]}, "#5A3A1A", "#FF8FA8", esc=1.2)


PROPS.update({"comida_forma": ComidaForma})


# ───────────────────────── 18 Robô Dançarino ─────────────────────────

class Robo(_Prop):
    """Robozinho de caixa (Robô Dançarino): corpo prateado com painel, botão vermelho e medidor de pilha, cabeça de tela
    com antena. Canais:
    `danca` (fase contínua: cada +1 = um passinho robótico — corpo sobe/desce, braços alternam em ângulo reto);
    `braco` 0→1 levanta o braço direito (dobradinho, "braço de robô"); `perna` 0→1 levanta a perna; `cabeca` gira a
    cabeça (1 = uma volta inteira); `trava` 0→1 travou (olhos de X, faísca e tremidinha); `murcha` 0→1 a pilha acabou
    (cabeça cai, braços pendem, olhos fechados); `pilha` 0→1 tracinhos do medidor; `botao` 0→1 botão vermelho aceso;
    `luz` 0→1 bolinha da antena acesa; `pulo` 0→1 pulinho; `boca` abre a boca de grade."""

    def __init__(self):
        super().__init__("robo", "Robô", (900, 920), (450, 880), 470,
                         {"danca": 0.0, "braco": 0.0, "perna": 0.0, "cabeca": 0.0, "trava": 0.0, "murcha": 0.0, "pilha": 1.0,
                          "botao": 0.0, "luz": 1.0, "pulo": 0.0, "boca": 0.0})

    def paint(self, k, P):
        c01 = lambda v: max(0.0, min(1.0, v))
        mur, tr = c01(P["murcha"]), c01(P["trava"])
        mexe = (1 - mur) * (1 - tr)                                     # travado/sem pilha: para de dançar
        fase = 2 * math.pi * P["danca"]
        bob = 16 * abs(math.sin(fase)) * mexe
        trem = 6 * math.sin(P["danca"] * 70) * tr                       # tremidinha do "travou" (a dança segue no canal)
        chao = -150 * math.sin(math.pi * c01(P["pulo"]))
        y0 = chao - bob + 22 * mur
        x0 = trem
        prata, plin, escuro, laranja, llar = "#D6DEE8", "#7F8EA3", "#5C6B80", "#FF8A1F", "#C9661A"

        def T(x, y):
            return (x0 + x, y0 + y)

        perna = c01(P["perna"]) * (1 - mur)
        for side in (-1, 1):                                            # pernas (sanfoninha) e pés
            lev = 95 * perna if side > 0 else 0.0
            px = side * 52
            topo, pe = T(px, -150), (x0 + px + side * 20 * (lev / 95), chao - lev)
            for j in range(3):                                          # anéis da sanfona
                a = j / 3
                q = (topo[0] + (pe[0] - topo[0]) * (a + 0.17), topo[1] + (pe[1] - 30 - topo[1]) * (a + 0.17))
                shape(k, ellipse_pts(q[0], q[1], 26, 16, 0, 16), escuro, line="#3E4A5C")
            box(k, pe[0] - 46, pe[1] - 36, pe[0] + 46, pe[1], laranja, line=llar, r=12)
        braco = c01(P["braco"])
        for side in (-1, 1):                                            # braços: ombro → cotovelo → garra
            ombro = T(side * 128, -300)
            if mur > 0:
                ang1, ang2 = 0.10 * side * (1 - mur) + 0.02 * side, 0.0
            else:
                alt = math.sin(fase + (0 if side > 0 else math.pi)) * mexe
                ang1 = side * (0.55 + 0.45 * alt)                       # 0 = pendurado; lado de fora
                ang2 = side * (1.2 + 0.4 * alt) * mexe
                if side > 0 and braco > 0:                              # braço de robô: levanta em ângulo reto
                    ang1 = ang1 * (1 - braco) + 1.75 * braco
                    ang2 = ang2 * (1 - braco) + 1.45 * braco
            cot = (ombro[0] + math.sin(ang1) * 95, ombro[1] + math.cos(ang1) * 95)
            mao = (cot[0] + math.sin(ang1 + ang2) * 90, cot[1] + math.cos(ang1 + ang2) * 90)
            _capsula(k, ombro, cot, 20, prata, plin)
            _capsula(k, cot, mao, 18, prata, plin)
            shape(k, ellipse_pts(cot[0], cot[1], 20, 20, 0, 14), laranja, line=llar)
            a = math.atan2(mao[1] - cot[1], mao[0] - cot[0])
            for d in (-0.6, 0.6):                                       # garrinha
                q = (mao[0] + math.cos(a + d) * 34, mao[1] + math.sin(a + d) * 34)
                _capsula(k, mao, q, 10, laranja, llar)
            shape(k, ellipse_pts(ombro[0], ombro[1], 26, 26, 0, 16), laranja, line=llar)
        bx = T(0, 0)
        box(k, bx[0] - 130, bx[1] - 360, bx[0] + 130, bx[1] - 140, prata, line=plin, r=26)          # corpo
        box(k, bx[0] - 92, bx[1] - 330, bx[0] + 92, bx[1] - 215, "#2E3A4F", line="#1C2433", r=14)   # painel (pilha)
        n = int(round(4 * c01(P["pilha"])))
        cor_p = "#3DDC6A" if n > 1 else "#FF4D4D"
        for j in range(4):
            xx = bx[0] - 72 + j * 38
            box(k, xx, bx[1] - 305, xx + 28, bx[1] - 240, cor_p if j < n else "#3E4A5C", line="#1C2433", r=5)
        b = c01(P["botao"])
        q = T(-50, -178)
        if b > 0.05:
            k.shape(ellipse_pts(q[0], q[1], 36 + 10 * b, 36 + 10 * b, 0, 20), fill=_rgba("#FFE27A", 0.7 * b), line=0)
        shape(k, ellipse_pts(q[0], q[1], 24, 24 - 6 * b, 0, 18), "#E9545D" if b < 0.5 else "#FF6B6B", line="#B83A42")
        for j, cc in enumerate(("#FFD23F", "#3C8BF0")):                 # botõezinhos
            q = T(20 + j * 46, -178)
            shape(k, ellipse_pts(q[0], q[1], 13, 13, 0, 12), cc, line=dark(cc))
        nk = T(0, -360)                                                 # pescoço
        box(k, nk[0] - 26, nk[1] - 22, nk[0] + 26, nk[1] + 4, escuro, line="#3E4A5C", r=6)
        # cabeça: gira inteira no pescoço (cabeca); murcha = tomba de lado
        ang = 2 * math.pi * P["cabeca"] + 0.55 * mur
        pv = T(0, -452 + 30 * mur)                                      # gira no centro da cabeça
        c_, s_ = math.cos(ang), math.sin(ang)

        def H(x, y):
            y = y + 74
            return (pv[0] + x * c_ - y * s_, pv[1] + x * s_ + y * c_)

        def caixa(x0_, y0_, x1_, y1_, fill, line, r=16):
            pts = []
            for cx, cy, a0 in ((x1_ - r, y0_ + r, -90), (x1_ - r, y1_ - r, 0), (x0_ + r, y1_ - r, 90), (x0_ + r, y0_ + r, 180)):
                for i in range(5):
                    a = math.radians(a0 + i * 22.5)
                    pts.append(H(cx + r * math.cos(a), cy + r * math.sin(a)))
            shape(k, pts, fill, line=line, smooth=False)

        ln(k, [H(0, -150), H(0, -196)], escuro, w=LINE * 1.4)            # antena
        q = H(0, -206)
        luz = c01(P["luz"]) * (1 - mur)
        if luz > 0.05:
            k.shape(ellipse_pts(q[0], q[1], 30, 30, 0, 16), fill=_rgba("#FFF27A", 0.55 * luz), line=0)
        shape(k, ellipse_pts(q[0], q[1], 17, 17, 0, 14), "#FFD23F" if luz > 0.3 else "#C9A24E", line="#D9A520")
        for side in (-1, 1):                                            # orelhas-parafuso
            q = H(side * 124, -70)
            shape(k, ellipse_pts(q[0], q[1], 18, 30, ang, 14), laranja, line=llar)
        caixa(-118, -152, 118, 6, prata, plin, r=30)
        caixa(-96, -128, 96, -16, "#2E3A4F", "#1C2433", r=20)             # tela do rosto
        for side in (-1, 1):                                            # olhos de tela
            e = H(side * 44, -82)
            if tr > 0.5:                                                # travou: olhos de X
                for d in (-1, 1):
                    ln(k, [H(side * 44 - 16, -82 - 16 * d), H(side * 44 + 16, -82 + 16 * d)], "#FF4D4D", w=LINE * 1.3)
            elif mur > 0.5:                                             # sem pilha: olhinho apagado
                ln(k, [H(side * 44 - 18, -78), H(side * 44 + 18, -78)], "#5C6B80", w=LINE * 1.2)
            else:
                shape(k, ellipse_pts(e[0], e[1], 22, 24, ang, 16), "#7FF0FF", line="#2BB6D0")
                q = H(side * 44 + 5, -78)
                k.dot(q[0], q[1], 9, _rgba("#1C2433"))
        bo = c01(P["boca"])                                             # boca de grade
        hb = 10 + 16 * bo
        caixa(-38, -50, 38, -50 + hb, "#7FF0FF" if mur < 0.5 else "#5C6B80", "#2BB6D0", r=4)
        for j in (-19, 0, 19):
            ln(k, [H(j, -50), H(j, -50 + hb)], "#2BB6D0", w=LINE * 0.7)
        if tr > 0.05:                                                   # faíscas do travou
            for j, (x, y) in enumerate(((-150, -470), (150, -500), (0, -560))):
                q = T(x, y)
                zz = [(q[0] - 22, q[1]), (q[0] - 6, q[1] - 16), (q[0] + 4, q[1] + 6), (q[0] + 22, q[1] - 12)]
                ln(k, zz, "#FFD23F", w=LINE * 1.3 * tr)


PROPS.update({"robo": Robo})


# ───────────────────────── 19 Conta Vantagem! ─────────────────────────

BARATA, BARATA_L, BARATA_C = "#9A5A2E", "#6B3A1A", "#E8C49A"


class Barata(_Prop):
    """Dona Barata de desenho (Conta Vantagem!), nas proporções da turma (BIBLIA_VISUAL: cabeça grande e redonda, corpo
    pequeno, membros de tubo, contorno uniforme): casco marrom brilhante aberto atrás como asinhas, barriguinha creme,
    olhões com cílios, florzinha rosa, colar de pérolas, batom e bolsinha de madame. Canais: `oculos` óculos escuros;
    `metida` 0→1 nariz empinado, olho meio fechado, mão na cintura com a bolsinha; `aponta` 0→1 braço contando vantagem;
    `fala` boca; `susto` 0→1 olhão, anteninhas em pé, boca em O, braços para cima; `correndo` 0→1 + `corre` (fase) perninhas
    a mil; `vergonha` 0→1 bochecha vermelha e mãos no rosto; `pulo`; `lado` 1 olha p/ direita, −1 p/ esquerda."""

    def __init__(self):
        super().__init__("barata", "Dona Barata", (900, 980), (450, 940), 440,
                         {"oculos": 1.0, "metida": 0.0, "aponta": 0.0, "fala": 0.0, "susto": 0.0, "corre": 0.0,
                          "vergonha": 0.0, "pulo": 0.0, "lado": 1.0, "correndo": 0.0})

    def paint(self, k, P):
        c01 = lambda v: max(0.0, min(1.0, v))
        sx = 1.0 if P["lado"] >= 0 else -1.0
        su, me, ve, ap = c01(P["susto"]), c01(P["metida"]), c01(P["vergonha"]), c01(P["aponta"])
        cr = c01(P["correndo"])
        fase = 2 * math.pi * P["corre"]
        y0 = -160 * math.sin(math.pi * c01(P["pulo"])) - 12 * abs(math.sin(fase)) * cr
        incl = 0.3 * cr * sx
        CAS, CAS_L, CAS_B = "#8A4B22", "#5E3014", "#B8743F"           # casco (mais escuro) e brilho
        PELE, PELE_L = "#A86436", "#6B3A1A"                            # cabeça, braços e pernas

        def T(x, y):                                                   # corpo inclina a partir dos pés (corrida)
            x = x * sx
            c, s = math.cos(incl), math.sin(incl)
            return (x * c - y * s, x * s + y * c + y0)

        def oval(x, y, rx, ry, fill, line, a=0.0):
            q = T(x, y)
            shape(k, ellipse_pts(q[0], q[1], rx, ry, a * sx + incl, 28), fill, line=line)

        # perninhas (tubos) e sapatinhos de salto
        for side in (-1, 1):
            ph = fase + (0 if side > 0 else math.pi)
            dx = 30 * math.sin(ph) * cr
            lev = max(0.0, 30 * math.cos(ph)) * cr
            a, b = T(side * 30, -78), T(side * 34 + dx, -14 - lev)
            _capsula(k, a, b, 14, PELE, PELE_L)
            shape(k, ellipse_pts(b[0] + 10 * sx, b[1] + 6, 30, 15, 0, 16), "#FF5C8A", line="#C9306A")
            shape(k, ellipse_pts(b[0] + 10 * sx + 14 * sx, b[1] + 1, 6, 6, 0, 10), "#FFFFFF", line="#C9306A")
        # casco aberto atrás do corpo (como as asinhas da turma) com brilho
        for side in (-1, 1):
            oval(side * 66, -160, 50, 92, CAS, CAS_L, a=side * 0.32)
            oval(side * 58, -196, 14, 34, CAS_B, CAS_B, a=side * 0.32)
        oval(0, -150, 74, 84, PELE, PELE_L)                              # corpinho
        oval(0, -138, 50, 58, BARATA_C, "#C9A27A")                       # barriguinha
        # braços (tubos com mãozinha): cintura/bolsinha (metida), aponta, susto (para cima), vergonha (no rosto)
        hc_y = -312
        mao_bolsa = None
        for side in (-1, 1):
            om = T(side * 62, -206)
            if ve > 0.5:
                mao = T(side * 60, hc_y + 34)
            elif su > 0.5:
                mao = T(side * 150, -330)
            elif side > 0 and ap > 0.05:
                mao = T(118 + 48 * ap, -236 - 110 * ap)
            elif side < 0 and me > 0.3:
                mao = T(-104, -150)
                mao_bolsa = mao
            else:
                mao = T(side * 124, -132 + 8 * math.sin(fase * 2) * cr)
            cot = ((om[0] + mao[0]) / 2 + side * sx * 26, (om[1] + mao[1]) / 2 + 4)
            _capsula(k, om, cot, 12, PELE, PELE_L)
            _capsula(k, cot, mao, 12, PELE, PELE_L)
            shape(k, ellipse_pts(mao[0], mao[1], 17, 17, 0, 14), PELE, line=PELE_L)
        if mao_bolsa is not None:                                       # bolsinha de madame pendurada no braço
            bx, by = mao_bolsa
            ln(k, [(bx - 14, by), (bx - 4, by + 26), (bx + 14, by + 26), (bx + 20, by)], "#C9306A", w=LINE)
            box(k, bx - 34, by + 22, bx + 30, by + 70, "#FF5C8A", line="#C9306A", r=12)
            shape(k, ellipse_pts(bx - 2, by + 40, 7, 7, 0, 10), "#FFD23F", line="#D9A520")
        for j in range(7):                                             # colar de pérolas
            q = T(-42 + j * 14, -222 + 5 * abs(j - 3))
            shape(k, ellipse_pts(q[0], q[1], 8, 8, 0, 10), "#FFFFFF", line="#C9D6E0")
        # cabeça grande (empina o nariz quando metida; abaixa na vergonha)
        tilt = (-0.2 * me + 0.12 * ve) * sx
        hc = T(0, hc_y)
        c, s = math.cos(tilt), math.sin(tilt)

        def H(x, y):
            x = x * sx
            return (hc[0] + x * c - y * s, hc[1] + x * s + y * c)

        for side in (-1, 1):                                           # anteninhas compridas enroladas (em pé no susto)
            pts = [H(side * 34, -86)]
            for i in range(1, 16):
                u = i / 15
                curl = (1 - su) * max(0.0, u - 0.5) * 5
                ang = -math.pi / 2 + side * (0.3 + 0.2 * u) + side * curl * 1.3
                px, py = pts[-1]
                pts.append((px + math.cos(ang) * 15, py + math.sin(ang) * 15))
            ln(k, pts, PELE_L, w=LINE * 1.3)
            shape(k, ellipse_pts(pts[-1][0], pts[-1][1], 10, 10, 0, 10), "#FF5C8A", line="#C9306A")
        q = H(0, 0)
        shape(k, ellipse_pts(q[0], q[1], 112, 102, tilt, 36), PELE, line=PELE_L)
        q = H(0, 30)
        shape(k, ellipse_pts(q[0], q[1], 80, 56, tilt, 28), BARATA_C, line="#C9A27A")       # rostinho claro
        f0 = H(62, -78)                                                # florzinha na cabeça
        for j in range(5):
            a = j * 2 * math.pi / 5
            shape(k, ellipse_pts(f0[0] + 16 * math.cos(a), f0[1] + 16 * math.sin(a), 13, 13, 0, 12), "#FF8CC6", line="#E0559B")
        shape(k, ellipse_pts(f0[0], f0[1], 10, 10, 0, 12), "#FFD23F", line="#D9A520")
        olho_r = 24 + 10 * su
        for side in (-1, 1):
            e = H(side * 40, -8)
            if P["oculos"] > 0.5 and su < 0.5 and ve < 0.5:            # óculos escuros de estrela (armação rosa)
                shape(k, ellipse_pts(e[0], e[1], 36, 28, tilt, 20), "#2E2E3A", line="#FF5C8A", w=LINE * 1.3)
                k.shape(ellipse_pts(e[0] - 12, e[1] - 9, 10, 6, tilt, 10), fill=_rgba("#FFFFFF", 0.65), line=0)
            elif ve > 0.5:                                             # olhinhos fechados de vergonha
                ln(k, [(e[0] - 16, e[1] + 4), (e[0], e[1] + 12), (e[0] + 16, e[1] + 4)], "#3A2A1A", w=LINE * 1.1)
            else:
                shape(k, ellipse_pts(e[0], e[1], olho_r, olho_r * 1.18, 0, 18), "#FFFFFF", line=PELE_L)
                k.dot(e[0] + 4 * sx, e[1] + 4, 11 - 3 * su, _rgba("#2A1A0A"))
                k.dot(e[0] + 8 * sx, e[1] - 2, 4, _rgba("#FFFFFF"))
                for j in (-1, 0, 1):                                   # cílios de madame
                    r0 = (e[0] + side * 6 + j * 10, e[1] - olho_r * 1.1)
                    ln(k, [r0, (r0[0] + side * 4 + j * 4, r0[1] - 14)], "#2A1A0A", w=LINE * 0.9)
                if me > 0.5:                                           # pálpebra de metida (meio fechado, superior)
                    shape(k, [(e[0] - olho_r - 2, e[1] - 2), (e[0] + olho_r + 2, e[1] - 2), (e[0] + olho_r + 2, e[1] - olho_r * 1.25),
                              (e[0] - olho_r - 2, e[1] - olho_r * 1.25)], PELE, line=PELE_L, smooth=False)
        if P["oculos"] > 0.5 and su < 0.5 and ve < 0.5:
            ln(k, [H(-6, -10), H(6, -10)], "#FF5C8A", w=LINE * 1.3)
        for side in (-1, 1):                                           # bochechas (vermelhas de vergonha)
            b = H(side * 62, 34)
            k.shape(ellipse_pts(b[0], b[1], 16 + 8 * ve, 10 + 5 * ve, 0, 12),
                    fill=_rgba("#FF4D6D" if ve > 0.3 else "#FF9AB0", 0.75 + 0.2 * ve), line=0)
        f = max(c01(P["fala"]), su)
        m = H(0, 52)
        if su > 0.5:
            shape(k, ellipse_pts(m[0], m[1] + 6, 16, 22, 0, 16), "#8A2E3E", line="#B83A42")
        elif f > 0.1:
            shape(k, ellipse_pts(m[0], m[1] + 4, 22, 6 + 14 * f, tilt, 16), "#8A2E3E", line="#D9304E")
        else:                                                          # biquinho de batom
            shape(k, ellipse_pts(m[0], m[1], 16, 8, tilt, 14), "#E9304E", line="#B81F3A")
        if ve > 0.5:                                                   # mãozinhas cobrindo as bochechas (por cima)
            for side in (-1, 1):
                q = H(side * 60, 34)
                shape(k, ellipse_pts(q[0], q[1], 19, 19, 0, 12), PELE, line=PELE_L)


class Chinelo(_Prop):
    """Chinelo de dedo azul (a "ameaça"). `gira` rotação (1 = volta), `bate` 0→1 amassa no chão com estrelinhas;
    `deitado` 1 = no chão visto de cima-lado, 0 = em pé de perfil (voando)."""

    def __init__(self):
        super().__init__("chinelo", "Chinelo", (700, 700), (350, 640), 220, {"gira": 0.0, "bate": 0.0, "deitado": 1.0})

    def paint(self, k, P):
        ang = 2 * math.pi * P["gira"]
        b = max(0.0, min(1.0, P["bate"]))
        sq = 1 - 0.35 * b
        c, s = math.cos(ang), math.sin(ang)
        cy = -90

        def R(x, y):
            y = y * sq
            return (x * c - y * s, cy + x * s + y * c)

        sola = [R(130 * math.cos(t), 52 * math.sin(t) * (1 if math.cos(t) > 0 else 0.85)) for t in [i * 0.2 for i in range(32)]]
        shape(k, sola, "#3C8BF0", line="#2A64B8")
        sola2 = [R(112 * math.cos(t), 38 * math.sin(t)) for t in [i * 0.2 for i in range(32)]]
        shape(k, sola2, "#FFD23F", line="#D9A520")
        ln(k, [R(-60, -32), R(40, 0), R(-60, 32)], "#2A64B8", w=LINE * 2.6)          # tira
        ln(k, [R(-60, -32), R(40, 0), R(-60, 32)], "#E9545D", w=LINE * 1.6)
        if b > 0.3:
            for j, (x, y) in enumerate(((-160, -150), (0, -190), (160, -150))):
                _estrela(k, x, y + 30 * (1 - b), 14 + 6 * b, "#FFD23F")


class CasteloCaixa(_Prop):
    """O "castelo" da Dona Barata. `real` 0 = castelo dourado da fantasia (com brilho), 1 = a verdade: caixinha de papelão
    com torres desenhadas de canetinha e porta recortada. `brilho` 0→1 estrelinhas (fantasia)."""

    def __init__(self):
        super().__init__("castelo_caixa", "Castelo/caixinha", (900, 900), (450, 860), 420, {"real": 0.0, "brilho": 1.0})

    def paint(self, k, P):
        if P["real"] < 0.5:                                            # fantasia: castelo de ouro
            ouro, ol = "#FFD23F", "#D9A520"
            for x in (-210, 210):
                box(k, x - 60, -470, x + 60, 0, ouro, line=ol, r=8)
                shape(k, [(x - 78, -470), (x + 78, -470), (x, -590)], "#E9545D", line="#B83A42", smooth=False)
                ln(k, [(x, -590), (x, -640)], ol, w=LINE)
                shape(k, [(x, -640), (x + 40, -628), (x, -616)], "#3C8BF0", smooth=False)
            box(k, -160, -360, 160, 0, ouro, line=ol, r=8)
            for i in range(5):
                box(k, -160 + i * 70, -400, -120 + i * 70, -360, ouro, line=ol, r=4)
            shape(k, [(-50, 0), (50, 0), (50, -110), (0, -160), (-50, -110)], "#8A5A2E", line="#5A3A1A", smooth=False)
            for x, y in ((-210, -320), (210, -320), (-90, -250), (90, -250)):
                box(k, x - 22, y - 34, x + 22, y + 34, "#87B8F6", line="#2A64B8", r=14)
            if P["brilho"] > 0.3:
                for x, y, r in ((-300, -520, 22), (300, -560, 18), (0, -470, 26), (-120, -150, 14), (260, -120, 16)):
                    _estrela(k, x, y, r, "#FFF3B0")
        else:                                                          # verdade: caixinha de papelão
            pap, pl = "#D9A066", "#A8743E"
            shape(k, [(-230, 0), (230, 0), (230, -300), (-230, -300)], pap, line=pl, smooth=False)
            shape(k, [(-230, -300), (230, -300), (190, -350), (-190, -350)], "#E8B880", line=pl, smooth=False)   # aba
            ln(k, [(-230, -300), (-280, -380)], pl, w=LINE * 1.4)
            for x in (-150, 150):                                      # torres de canetinha
                ln(k, [(x - 40, -120), (x - 40, -260), (x + 40, -260), (x + 40, -120)], "#3C8BF0", w=LINE)
                ln(k, [(x - 50, -260), (x, -295), (x + 50, -260)], "#E9545D", w=LINE)
            shape(k, [(-45, 0), (45, 0), (45, -100), (-45, -100)], "#5A3A1A", smooth=False)   # porta recortada
            ln(k, [(-80, -180), (-60, -200), (-40, -180)], "#3A3A3A", w=LINE * 0.8)          # rabisco
            ln(k, [(-200, -40), (-170, -30), (-140, -45)], "#2DB34A", w=LINE)


class CarroCarretel(_Prop):
    """O "carro de viagem". `real` 0 = conversível vermelho brilhante da fantasia; 1 = a verdade: carretel de linha com
    botões de rodinha. `anda` fase das rodas."""

    def __init__(self):
        super().__init__("carro_carretel", "Carro/carretel", (900, 600), (450, 560), 260, {"real": 0.0, "anda": 0.0})

    def paint(self, k, P):
        a = 2 * math.pi * P["anda"]
        if P["real"] < 0.5:
            shape(k, [(-300, -60), (300, -60), (290, -150), (150, -170), (80, -240), (-120, -240), (-190, -170), (-300, -150)],
                  "#E9545D", line="#B83A42")
            shape(k, [(-100, -230), (60, -230), (110, -170), (-160, -170)], "#87B8F6", line="#2A64B8", smooth=False)
            box(k, 260, -130, 300, -100, "#FFF3B0", line="#D9A520", r=8)
            for x in (-180, 180):
                shape(k, ellipse_pts(x, -60, 60, 60, 0, 24), "#3A3A44", line="#1C1C24")
                shape(k, ellipse_pts(x, -60, 30, 30, 0, 18), "#D6DEE8", line="#7F8EA3")
                ln(k, [(x, -60), (x + 26 * math.cos(a), -60 + 26 * math.sin(a))], "#7F8EA3", w=LINE)
            _estrela(k, -60, -280, 18, "#FFF3B0")
            _estrela(k, 240, -230, 14, "#FFF3B0")
        else:
            box(k, -150, -230, 150, -70, "#E9C38A", line="#A8743E", r=10)        # carretel de madeira
            for y in range(-215, -80, 14):
                ln(k, [(-130, y), (130, y)], "#3C8BF0", w=LINE * 1.1)          # linha azul enrolada
            for x in (-150, 150):
                shape(k, ellipse_pts(x, -150, 22, 95, 0, 20), "#D9A066", line="#A8743E")
            for x in (-120, 120):                                       # botões de rodinha
                shape(k, ellipse_pts(x, -50, 50, 50, 0, 22), "#FFD23F", line="#D9A520")
                for d in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
                    q = (x + 16 * math.cos(a + d), -50 + 16 * math.sin(a + d))
                    shape(k, ellipse_pts(q[0], q[1], 6, 6, 0, 8), "#A8743E")


PROPS.update({"barata": Barata, "chinelo": Chinelo, "castelo_caixa": CasteloCaixa, "carro_carretel": CarroCarretel})


# ───────────────────────── 20 Dino Pisa Forte ─────────────────────────

class Dino(_Prop):
    """Dinossauro grandão e bonzinho (Dino Pisa Forte), de pé, nas proporções da turma: cabeça grande e redonda com
    focinho, barrigona clara, plaquinhas coloridas nas costas, rabinho, pés grandes de 3 dedinhos. Canais:
    `pisa` 0→1 levanta o pé (n = esquerdo, f = direito pelo `pe`) e PISA no 1 (amassa o pé, sacode o corpo);
    `pe` 0 esquerdo / 1 direito; `levinho` 0→1 pé ante pé (ponta do pé, mãozinha na boca); `ruge` 0→1 boca aberta
    de "rugido" fofo; `tchau` 0→1 levanta a mão; `danca` fase contínua (balança o corpo e o rabo); `lado`."""

    def __init__(self):
        super().__init__("dino", "Dino", (1200, 1000), (600, 960), 760,
                         {"pisa": 0.0, "pe": 0.0, "levinho": 0.0, "ruge": 0.0, "tchau": 0.0, "danca": 0.0, "lado": 1.0})

    def paint(self, k, P):
        c01 = lambda v: max(0.0, min(1.0, v))
        sx = 1.0 if P["lado"] >= 0 else -1.0
        VERDE, VL, CLARO, CL = "#5CCB6E", "#2F8F45", "#D9F5B8", "#9CC97A"
        pisa, lev, ru, tc = c01(P["pisa"]), c01(P["levinho"]), c01(P["ruge"]), c01(P["tchau"])
        fase = 2 * math.pi * P["danca"]
        perna = 1 if P["pe"] >= 0.5 else -1                          # qual pé levanta
        sobe = math.sin(math.pi * min(1.0, pisa / 0.85)) if pisa < 0.85 else 0.0
        impacto = max(0.0, (pisa - 0.85) / 0.15) if pisa >= 0.85 else 0.0
        squash = 1 - 0.07 * impacto * (1 - impacto) * 4
        bob = -10 * abs(math.sin(fase)) - 30 * lev
        sway = 14 * math.sin(fase)

        def T(x, y):
            return (x * sx + sway * (y / -700), y * squash + bob)

        def oval(x, y, rx, ry, fill, line, a=0.0):
            q = T(x, y)
            shape(k, ellipse_pts(q[0], q[1], rx, ry * squash, a * sx, 30), fill, line=line)

        # rabo (atrás), balança com a dança
        w = 40 * math.sin(fase + 1.0)
        ln(k, [T(-120, -200), T(-270, -140 + w * 0.4), T(-390, -90 + w)], VL, w=LINE * 17)
        ln(k, [T(-120, -200), T(-270, -140 + w * 0.4), T(-390, -90 + w)], VERDE, w=LINE * 15)
        # plaquinhas nas costas (coloridas, de desenho)
        for i, (x, y) in enumerate(((-150, -500), (-195, -410), (-215, -310), (-205, -215))):
            q = T(x, y)
            cor = ("#FF8A1F", "#FFD23F", "#FF7FBF", "#3C8BF0")[i]
            shape(k, [(q[0] + 10 * sx, q[1] + 34), (q[0] - 74 * sx, q[1] - 6), (q[0] + 4 * sx, q[1] - 40)], cor, line=dark(cor), smooth=False)
        # pernas e pés grandes (o pé da vez sobe e pisa)
        for side in (-1, 1):
            up = (140 * sobe if side == perna else 0.0) + (12 * lev)
            px = side * 95 + (side * 70 * sobe if side == perna else 0.0)      # o pé da vez sai para o lado (aparece)
            a, b = T(px - (side * 50 * sobe if side == perna else 0.0), -230), T(px + side * 10, -60 - up)
            _capsula(k, a, b, 58, VERDE, VL)
            pe = T(px + side * 22, -26 - up)
            achata = 1 + (0.35 * impacto if side == perna else 0)
            shape(k, ellipse_pts(pe[0], pe[1], 92 * achata, 42 / achata, 0, 22), VERDE, line=VL)
            for j in (-1, 0, 1):                                       # 3 dedinhos/unhas
                shape(k, ellipse_pts(pe[0] + j * 42 + side * 8, pe[1] + 20, 15, 11, 0, 12), CLARO, line=CL)
        oval(0, -330, 210, 230, VERDE, VL)                             # corpo
        oval(20, -300, 140, 170, CLARO, CL)                            # barrigona
        for y in (-380, -320, -260, -200):                             # listras da barriga
            ln(k, [T(-90, y), T(130, y)], CL, w=LINE)
        # braços curtinhos (tchau / mão na boca no levinho)
        for side in (-1, 1):
            om = T(side * 160 + 20, -440)
            if side > 0 and tc > 0.05:
                mao = T(260, -560 - 90 * tc + 20 * math.sin(fase * 3))
            elif lev > 0.5 and side < 0:
                mao = T(70, -610)
            else:
                mao = T(side * 230 + 20, -350 + 10 * math.sin(fase + side))
            _capsula(k, om, mao, 34, VERDE, VL)
            shape(k, ellipse_pts(mao[0], mao[1], 38, 36, 0, 16), VERDE, line=VL)
        # cabeça grande e redonda (estilo da turma): chifrinhos, focinho claro, olhões com brilho, sorrisão
        hc = T(40, -650)
        for j, (x, y) in enumerate(((-60, -800), (20, -825), (100, -815))):          # chifrinhos coloridos no topo
            q = T(x, y)
            cor = ("#FF8A1F", "#FFD23F", "#FF7FBF")[j]
            shape(k, [(q[0] - 22, q[1] + 26), (q[0], q[1] - 26), (q[0] + 22, q[1] + 26)], cor, line=dark(cor))
        shape(k, ellipse_pts(hc[0], hc[1], 200, 178, 0, 40), VERDE, line=VL)
        for x, y, r in ((-120, -700, 16), (-95, -620, 11), (170, -720, 13)):        # pintinhas
            q = T(x, y)
            k.shape(ellipse_pts(q[0], q[1], r, r * 0.85, 0, 12), fill=_rgba("#46B35A"), line=0)
        fz = T(85, -585)                                                            # focinho claro na frente
        shape(k, ellipse_pts(fz[0], fz[1], 150, 92, 0, 32), CLARO, line=CL)
        for dx in (-26, 26):                                                        # narinas
            q = T(85 + dx, -630)
            shape(k, ellipse_pts(q[0], q[1], 9, 7, 0, 10), VL)
        for ex in (-30, 120):                                                       # olhões com sobrancelha e brilho
            e = T(ex, -715)
            shape(k, ellipse_pts(e[0], e[1], 50, 58, 0, 22), "#FFFFFF", line=VL)
            k.dot(e[0] + 10 * sx, e[1] + 8, 25, _rgba("#1C2433"))
            k.dot(e[0] + 20 * sx, e[1] - 4, 9, _rgba("#FFFFFF"))
            k.dot(e[0] + 4 * sx, e[1] + 18, 4, _rgba("#FFFFFF"))
            br = 14 * ru                                                            # sobrancelha sobe no rugido
            ln(k, [T(ex - 34, -786 - br), T(ex, -798 - br), T(ex + 34, -786 - br)], VL, w=LINE * 1.6)
        for x in (-80, 230):                                                        # bochechas rosadas
            q = T(x, -600)
            k.shape(ellipse_pts(q[0], q[1], 34, 20, 0, 14), fill=_rgba("#FF8FA8", 0.8), line=0)
        m = T(85, -560)
        if ru > 0.1:                                                                # rugido fofo: bocão aberto com dentinhos
            shape(k, ellipse_pts(m[0], m[1] + 10, 92, 24 + 52 * ru, 0, 26), "#8A2E3E", line=VL)
            for j in (-2, -1, 0, 1, 2):
                q = (m[0] + j * 32, m[1] + 10 - 20 - 48 * ru)
                shape(k, [(q[0] - 12, q[1]), (q[0] + 12, q[1]), (q[0], q[1] + 20)], "#FFFFFF", line="#C9D6E0", smooth=False)
            shape(k, ellipse_pts(m[0], m[1] + 30 * ru, 42, 14 + 10 * ru, 0, 14), "#F27A8E", line=0)
        else:                                                                       # sorrisão aberto com linguinha
            pts = [(m[0] - 80, m[1] - 14), (m[0] - 40, m[1] - 6), (m[0], m[1] - 4), (m[0] + 40, m[1] - 6), (m[0] + 80, m[1] - 14),
                   (m[0] + 56, m[1] + 30), (m[0], m[1] + 46), (m[0] - 56, m[1] + 30)]
            P_ = k.shape(pts, fill=_rgba("#8A2E3E"), line=0)
            pth = skia.Path()
            pth.addPoly([skia.Point(*q) for q in P_], True)
            k.c.save()
            k.c.clipPath(pth, doAntiAlias=True)
            k.shape(ellipse_pts(m[0], m[1] + 44, 46, 24, 0, 14), fill=_rgba("#F27A8E"), line=0)
            k.c.restore()
            k.shape(P_, fill=None, brush=Brush(LINE * 1.2, 0.0, _rgba(VL), 0.0), dense=True, line=LINE * 1.2)
        if impacto > 0.05:                                             # poeirinha do "tum!"
            for side in (-1, 1):
                pe = T(perna * 117 + side * 110, -10)
                k.shape(ellipse_pts(pe[0], pe[1], 50 * impacto, 22 * impacto, 0, 14), fill=_rgba("#E8DCC8", 0.85), line=0)


PROPS.update({"dino": Dino})


# ───────────────────────── instrumentos (19/11: a turma toca — E12: teclado, bateria e sax) ─────────────────────────

class Bateria(_Prop):
    """Bateria infantil colorida: bumbo de frente com estrela, caixa, tom e prato. `bumbo` 0→1 pancada (pele amassa e
    brilha), `caixa` 0→1 pancada na caixa, `prato` 0→1 prato balançando."""

    def __init__(self):
        super().__init__("bateria", "Bateria", (900, 760), (450, 720), 360, {"bumbo": 0.0, "caixa": 0.0, "prato": 0.0})

    def paint(self, k, P):
        bu, cx_, pr = (max(0.0, min(1.0, P[c])) for c in ("bumbo", "caixa", "prato"))
        ln(k, [(250, 0), (250, -330)], "#7F8EA3", w=LINE * 1.6)                         # estante do prato
        a = 0.25 * math.sin(pr * math.pi * 3) * pr
        shape(k, ellipse_pts(250, -335, 95, 16, a, 22), "#FFD23F", line="#D9A520")         # prato
        for x, y, r in ((-230, -190, 70), (230, -190, 66)):                                 # caixa e tom
            ln(k, [(x, 0), (x, y + 30)], "#7F8EA3", w=LINE * 1.4)
            box(k, x - r, y - 26, x + r, y + 34, "#3C8BF0", line="#2A64B8", r=12)
            shape(k, ellipse_pts(x, y - 26 - 6 * (cx_ if x < 0 else 0), r, 18, 0, 20), "#FFFFFF", line="#C9D6E0")
        r = 170 * (1 - 0.04 * bu)                                                           # bumbo de frente
        shape(k, ellipse_pts(0, -175, r, r, 0, 40), "#E9545D", line="#B83A42")
        shape(k, ellipse_pts(0, -175, r * 0.82, r * 0.82, 0, 40), "#FFF6E8" if bu < 0.5 else "#FFFFFF", line="#E0C9A6")
        _estrela(k, 0, -175, 70 + 10 * bu, "#FFD23F")
        for side in (-1, 1):
            ln(k, [(side * 120, -40), (side * 150, 0)], "#7F8EA3", w=LINE * 1.4)


class BateriaShow(_Prop):
    """A4 (19/11): bateria ABERTA, para ver o Luisinho tocando — bumbo menor e baixo (o corpo e os braços aparecem por
    cima), caixa à esquerda e tom à direita na altura das mãos, chimbal à esquerda e prato grande à direita, mais alto.
    Canais 0→1 de pancada: `bumbo` (pele amassa), `caixa`, `tom` (a pele desce e brilha), `chimbal` (fecha),
    `prato` (balança)."""

    def __init__(self):
        super().__init__("bateria_show", "Bateria (A4)", (1000, 800), (500, 760), 380,
                         {"bumbo": 0.0, "caixa": 0.0, "tom": 0.0, "prato": 0.0, "chimbal": 0.0})

    def paint(self, k, P):
        bu, ca, to, pr, ch = (max(0.0, min(1.0, P[c])) for c in ("bumbo", "caixa", "tom", "prato", "chimbal"))
        ln(k, [(305, 0), (305, -360)], "#7F8EA3", w=LINE * 1.6)                         # estante do prato
        a = 0.3 * math.sin(pr * math.pi * 3) * pr
        shape(k, ellipse_pts(305, -365, 110, 20, -0.12 + a, 24), "#FFD23F", line="#D9A520")  # prato (crash)
        shape(k, ellipse_pts(305, -368, 18, 7, 0, 10), "#D9A520")
        ln(k, [(-330, 0), (-330, -300)], "#7F8EA3", w=LINE * 1.6)                       # chimbal (dois pratinhos)
        shape(k, ellipse_pts(-330, -296, 78, 13, 0, 20), "#FFD23F", line="#D9A520")
        shape(k, ellipse_pts(-330, -312 + 12 * ch, 78, 13, 0, 20), "#FFE27A", line="#D9A520")
        for x, v in ((-215, ca), (215, to)):                                               # caixa e tom
            ln(k, [(x - 30, 0), (x, -195)], "#7F8EA3", w=LINE * 1.4)
            ln(k, [(x + 30, 0), (x, -195)], "#7F8EA3", w=LINE * 1.4)
            box(k, x - 78, -258, x + 78, -196, "#3C8BF0", line="#2A64B8", r=14)
            shape(k, ellipse_pts(x, -258 + 6 * v, 78, 17, 0, 22), "#FFFFFF" if v < 0.5 else "#FFF7C2", line="#C9D6E0")
            if v > 0.4:                                                                    # risquinhos da pancada
                for j in (-1, 1):
                    ln(k, [(x + j * 62, -286), (x + j * 92, -314)], "#FFFFFF", w=LINE * 0.9)
        r = 118 * (1 - 0.05 * bu)                                                           # bumbo de frente (menor)
        shape(k, ellipse_pts(0, -122, r, r, 0, 40), "#E9545D", line="#B83A42")
        shape(k, ellipse_pts(0, -122, r * 0.8, r * 0.8, 0, 40), "#FFF6E8" if bu < 0.5 else "#FFFFFF", line="#E0C9A6")
        _estrela(k, 0, -122, 48 + 8 * bu, "#FFD23F")
        for side in (-1, 1):
            ln(k, [(side * 85, -30), (side * 110, 0)], "#7F8EA3", w=LINE * 1.4)


class TecladoInst(_Prop):
    """Teclado musical num suporte em X, visto pelo PÚBLICO (o músico fica atrás): teclas em cima, perto do músico, com
    as pretas na ponta de lá das brancas; painel com telinha e botões embaixo, virado para quem assiste.
    `tecla` fase contínua (as teclas apertadas acendem andando pelo teclado)."""

    def __init__(self):
        super().__init__("teclado_inst", "Teclado", (1000, 600), (500, 560), 320, {"tecla": 0.0})

    def paint(self, k, P):
        for side in (-1, 1):                                                                # suporte em X
            ln(k, [(-220 * side, 0), (200 * side, -220)], "#5C6B80", w=LINE * 2)
        box(k, -380, -300, 380, -200, "#2E3A4F", line="#1C2433", r=14)                     # corpo
        n = 14
        acesa = int(P["tecla"] * 8) % n
        for i in range(n):                                                                  # teclas brancas (em cima)
            x0 = -350 + i * 50
            cor = "#FFE27A" if i in (acesa, (acesa + 5) % n) else "#FFFFFF"
            box(k, x0, -292, x0 + 46, -254, cor, line="#9FB3C8", r=4)
        for i in range(n - 1):                                                              # pretas: na ponta de baixo (lado do público)
            if i % 7 in (2, 6):
                continue
            x0 = -350 + i * 50 + 34
            box(k, x0, -274, x0 + 22, -254, "#1C2433", line="#1C2433", r=3)
        box(k, -120, -240, 120, -214, "#7FF0FF", line="#2BB6D0", r=6)                       # telinha (painel da frente)
        for j, c in enumerate(("#FF5C8A", "#FFD23F", "#3DDC6A", "#3C8BF0")):
            shape(k, ellipse_pts(180 + j * 40, -227, 10, 10, 0, 10), c, line=dark(c))
        for j, c in enumerate(("#FF8A1F", "#B865E6")):
            shape(k, ellipse_pts(-300 + j * 40, -227, 10, 10, 0, 10), c, line=dark(c))


PROPS.update({"bateria": Bateria, "teclado_inst": TecladoInst})


# ───────────────────────── 22 Roda, Rodinha! — bichos da roda ─────────────────────────

class _Bicho(_Prop):
    """Base dos bichinhos da roda: `pulo` 0→1 pulinho, `cai` 0→1 cai sentado (tonto, olhinho de espiral), `lado`."""

    def _pose(self, P):
        sx = 1.0 if P.get("lado", 1.0) >= 0 else -1.0
        cai = max(0.0, min(1.0, P.get("cai", 0.0)))
        y0 = -120 * math.sin(math.pi * max(0.0, min(1.0, P.get("pulo", 0.0)))) + 30 * cai
        return sx, cai, y0

    def _olho(self, k, x, y, r, tonto, sx, cor="#2A1A0A"):
        if tonto > 0.5:
            pts = [(x + math.cos(a) * r * a / 9, y + math.sin(a) * r * a / 9) for a in [i * 0.5 for i in range(19)]]
            ln(k, pts, cor, w=LINE * 0.8)
        else:
            shape(k, ellipse_pts(x, y, r, r * 1.15, 0, 14), "#FFFFFF", line=cor)
            k.dot(x + r * 0.25 * sx, y + r * 0.2, r * 0.5, _rgba(cor))


class Grilo(_Bicho):
    """Grilo de desenho, de pé (estilo da turma): cabeça grande com olhões, antenas com bolinhas, bracinhos, asinhas e as
    pernas de trás dobradas em Z (bem de grilo)."""

    def __init__(self):
        super().__init__("grilo", "Grilo", (800, 900), (400, 860), 380, {"pulo": 0.0, "cai": 0.0, "lado": 1.0})

    def paint(self, k, P):
        sx, cai, y0 = self._pose(P)
        V, VL, VC = "#6FD34B", "#2F8F2A", "#D8F7B8"
        for s_ in (-1, 1):                                                  # asinhas atrás
            shape(k, ellipse_pts(s_ * 55, y0 - 200, 40, 85, s_ * 0.35, 18), "#EAFBE0", line="#9CD48A")
        for s_ in (-1, 1):                                                  # pernas de trás em Z, com pezinho
            pts = [(s_ * 45, y0 - 110), (s_ * 125, y0 - 200), (s_ * 105, y0 - 30), (s_ * 140, y0 - 8)]
            ln(k, pts, VL, w=LINE * 5.2)
            ln(k, pts, V, w=LINE * 3.8)
            shape(k, ellipse_pts(s_ * 150, y0 - 6, 30, 14, 0, 14), "#FFD23F", line="#D9A520")
        shape(k, ellipse_pts(0, y0 - 150, 72, 92, 0, 26), V, line=VL)         # corpo
        shape(k, ellipse_pts(0, y0 - 140, 44, 62, 0, 22), VC, line="#9CD48A")
        for y in (-170, -140, -110):
            ln(k, [(-30, y0 + y), (30, y0 + y)], "#9CD48A", w=LINE * 0.7)
        for s_ in (-1, 1):                                                  # bracinhos
            _capsula(k, (s_ * 60, y0 - 200), (s_ * 105, y0 - 150), 11, V, VL)
            shape(k, ellipse_pts(s_ * 108, y0 - 146, 15, 15, 0, 12), V, line=VL)
        hy = y0 - 315
        for s_ in (-1, 1):                                                  # antenas com bolinha
            pts = [(s_ * 30, hy - 70), (s_ * 55, hy - 150), (s_ * 95, hy - 205)]
            ln(k, pts, VL, w=LINE * 1.3)
            shape(k, ellipse_pts(s_ * 98, hy - 210, 15, 15, 0, 12), "#FF8A1F", line="#C9661A")
        shape(k, ellipse_pts(0, hy, 100, 90, 0, 30), V, line=VL)               # cabeça grande
        for s_ in (-1, 1):
            e = (s_ * 40, hy - 12)
            if cai > 0.5:
                self._olho(k, e[0], e[1], 22, 1.0, sx)
            else:
                shape(k, ellipse_pts(e[0], e[1], 26, 31, 0, 18), "#FFFFFF", line=VL)
                k.dot(e[0] + 5 * sx, e[1] + 5, 13, _rgba("#1C2433"))
                k.dot(e[0] + 10 * sx, e[1] - 4, 5, _rgba("#FFFFFF"))
            k.shape(ellipse_pts(s_ * 66, hy + 28, 15, 9, 0, 12), fill=_rgba("#FF9AB0", 0.8), line=0)
        if cai > 0.5:
            shape(k, ellipse_pts(0, hy + 42, 12, 15, 0, 14), "#8A2E3E", line=VL)
        else:
            ln(k, [(-26, hy + 34), (0, hy + 50), (26, hy + 34)], VL, w=LINE * 1.3)


class Tatu(_Bicho):
    """Tatu-bola de desenho (estilo da turma): casco em cúpula com faixas coloridas, cara simpática de frente/lado com
    olhões, orelhinhas rosadas, focinho com narizinho rosa, patinhas e rabinho."""

    def __init__(self):
        super().__init__("tatu", "Tatu", (900, 700), (450, 660), 300, {"pulo": 0.0, "cai": 0.0, "lado": 1.0})

    def paint(self, k, P):
        sx, cai, y0 = self._pose(P)
        C, CL, CF, PE, PL = "#9FB4D6", "#5E73A0", "#C7D6EE", "#F2D2B4", "#C9946A"
        ln(k, [(-150 * sx, y0 - 60), (-215 * sx, y0 - 40), (-245 * sx, y0 - 55)], CL, w=LINE * 4)     # rabinho
        ln(k, [(-150 * sx, y0 - 60), (-215 * sx, y0 - 40), (-245 * sx, y0 - 55)], C, w=LINE * 2.6)
        for x in (-95, -35, 45, 105):                                           # patinhas
            shape(k, ellipse_pts(x * sx, y0 - 14, 26, 18, 0, 12), PE, line=PL)
        pts = [(math.cos(a) * 170, y0 - 40 + math.sin(a) * 150) for a in [math.pi + i * math.pi / 24 for i in range(25)]]
        shape(k, pts + [(170, y0 - 40), (-170, y0 - 40)], C, line=CL)            # casco em cúpula
        for j, x in enumerate((-110, -55, 0, 55, 110)):                          # faixas
            cor = CF if j % 2 else "#B8CBEA"
            h = math.sqrt(max(0.0, 1 - (x / 170) ** 2)) * 150
            shape(k, [(x - 22, y0 - 42), (x - 18, y0 - 40 - h * 0.95), (x + 18, y0 - 40 - h * 0.95), (x + 22, y0 - 42)], cor, line=CL, smooth=False)
        hx, hy = 165 * sx, y0 - 95                                               # cabeça na frente do casco
        for s_ in (-1, 1):                                                      # orelhinhas
            q = (hx + s_ * 40, hy - 62)
            shape(k, ellipse_pts(q[0], q[1], 20, 34, s_ * 0.35, 14), PE, line=PL)
            shape(k, ellipse_pts(q[0], q[1] + 4, 10, 20, s_ * 0.35, 12), "#FFB3C1")
        shape(k, ellipse_pts(hx, hy, 78, 68, 0, 26), PE, line=PL)
        shape(k, ellipse_pts(hx + 52 * sx, hy + 22, 42, 26, 0, 18), PE, line=PL)  # focinho
        shape(k, ellipse_pts(hx + 88 * sx, hy + 18, 13, 11, 0, 12), "#FF7FA0", line="#D9506E")
        for s_ in (-1, 1):
            e = (hx + s_ * 26 + 6 * sx, hy - 12)
            if cai > 0.5:
                self._olho(k, e[0], e[1], 17, 1.0, sx)
            else:
                shape(k, ellipse_pts(e[0], e[1], 18, 22, 0, 16), "#FFFFFF", line=PL)
                k.dot(e[0] + 4 * sx, e[1] + 4, 9, _rgba("#2A1A0A"))
                k.dot(e[0] + 8 * sx, e[1] - 3, 4, _rgba("#FFFFFF"))
        k.shape(ellipse_pts(hx - 30 * sx, hy + 26, 14, 8, 0, 12), fill=_rgba("#FF9AB0", 0.8), line=0)
        ln(k, [(hx + 30 * sx, hy + 46), (hx + 50 * sx, hy + 54), (hx + 70 * sx, hy + 44)], PL, w=LINE)


class Elefante(_Bicho):
    """Elefante grandão e fofinho (o último a entrar na roda): cinza-lilás, orelhonas, tromba que levanta (`tromba`)."""

    def __init__(self):
        super().__init__("elefante", "Elefante", (1200, 1000), (600, 960), 720,
                         {"pulo": 0.0, "cai": 0.0, "lado": 1.0, "tromba": 0.0})

    def paint(self, k, P):
        sx, cai, y0 = self._pose(P)
        E, EL, R = "#B9B3D9", "#7C74A8", "#FFB3CC"
        for s_ in (-1, 1):
            box(k, s_ * 120 - 60, y0 - 220, s_ * 120 + 60, y0, E, line=EL, r=30)
            for j in (-1, 0, 1):
                shape(k, ellipse_pts(s_ * 120 + j * 30, y0 - 10, 13, 9, 0, 10), "#FFFFFF", line=EL)
        shape(k, ellipse_pts(0, y0 - 300, 250, 190, 0, 36), E, line=EL)
        hy = y0 - 560
        for s_ in (-1, 1):
            shape(k, ellipse_pts(s_ * 200, hy + 20, 140, 170, s_ * 0.25, 30), E, line=EL)
            shape(k, ellipse_pts(s_ * 205, hy + 25, 95, 120, s_ * 0.25, 26), R)
        shape(k, ellipse_pts(0, hy, 180, 165, 0, 36), E, line=EL)
        t = max(0.0, min(1.0, P.get("tromba", 0.0)))
        pts = [(0, hy + 60), (10 * sx, hy + 160 - 120 * t), (40 * sx, hy + 230 - 250 * t), (90 * sx * (1 + t), hy + 250 - 360 * t)]
        ln(k, pts, EL, w=LINE * 11)
        ln(k, pts, E, w=LINE * 9)
        for s_ in (-1, 1):
            self._olho(k, s_ * 60, hy - 30, 30, cai, sx, cor="#2E2840")
            k.shape(ellipse_pts(s_ * 110, hy + 40, 26, 15, 0, 12), fill=_rgba("#FF9AB0", 0.75), line=0)
        ln(k, [(-50, hy + 90), (0, hy + 110), (50, hy + 90)], EL, w=LINE * 1.3)


# ───────────────────────── 23 Pula, Coelhinho! ─────────────────────────

OVO_CORES = (("#FF7FBF", "#FFD23F"), ("#3C8BF0", "#FFFFFF"), ("#FFD23F", "#2DB34A"), ("#B865E6", "#FF8A1F"), ("#2DB34A", "#FF7FBF"))


def _ovo(k, x, y, s, cor):
    a, b = OVO_CORES[int(cor) % len(OVO_CORES)]
    pts = ellipse_pts(x, y, 34 * s, 44 * s, 0, 24)
    P_ = shape(k, pts, a, line=dark(a))
    for j in (-1, 1):                                                   # listra em zigue-zague
        zz = [(x - 30 * s + i * 10 * s, y + j * 10 * s + (6 if i % 2 else -6) * s) for i in range(7)]
        ln(k, zz, b, w=LINE * 1.1)


class Ovinho(_Prop):
    """Ovinho de Páscoa colorido (`cor` 0–4), que pode pular (`pulo`) e brilhar quando é achado (`achou`)."""

    def __init__(self):
        super().__init__("ovinho", "Ovinho de Páscoa", (400, 400), (200, 380), 120, {"cor": 0.0, "pulo": 0.0, "achou": 0.0})

    def paint(self, k, P):
        y0 = -90 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        if P["achou"] > 0.05:
            for j in range(8):
                a = j * math.pi / 4
                ln(k, [(math.cos(a) * 60, y0 - 50 + math.sin(a) * 60), (math.cos(a) * (80 + 30 * P["achou"]), y0 - 50 + math.sin(a) * (80 + 30 * P["achou"]))],
                   "#FFD23F", w=LINE * 1.2)
        _ovo(k, 0, y0 - 50, 1.0, P["cor"])


class Cesta(_Prop):
    """Cesta de vime com laço, cheia de ovinhos (`cheia` 0→1 vai enchendo)."""

    def __init__(self):
        super().__init__("cesta", "Cesta de ovinhos", (600, 520), (300, 480), 220, {"cheia": 1.0})

    def paint(self, k, P):
        n = int(round(5 * max(0.0, min(1.0, P["cheia"]))))
        ln(k, [(-130, -110), (-120, -240), (0, -290), (120, -240), (130, -110)], "#B97A2E", w=LINE * 3)
        for i in range(n):
            _ovo(k, -90 + i * 45, -130 - 18 * (i % 2), 0.9, i)
        shape(k, [(-160, -120), (160, -120), (120, 0), (-120, 0)], "#E8B880", line="#A8743E", smooth=False)
        for y in (-90, -55, -20):
            ln(k, [(-150 + (y + 120) * 0.3, y), (150 - (y + 120) * 0.3, y)], "#A8743E", w=LINE * 0.8)
        for s_ in (-1, 1):
            shape(k, ellipse_pts(s_ * 40, -125, 40, 22, s_ * 0.4, 16), "#FF7FBF", line="#D9559B")


class Coelhinho(_Prop):
    """Coelhinho da Páscoa de pé: branquinho, orelhas compridas (rosinhas dentro), narizinho que mexe (`nariz`), pula
    (`pulo`), balança as orelhas (`orelha` fase), segura um ovinho (`ovo` 1 = mostra o ovinho na mão)."""

    def __init__(self):
        super().__init__("coelhinho", "Coelhinho", (800, 1000), (400, 960), 520,
                         {"pulo": 0.0, "nariz": 0.0, "orelha": 0.0, "ovo": 0.0, "lado": 1.0, "piscar": 0.0})

    def paint(self, k, P):
        sx = 1.0 if P["lado"] >= 0 else -1.0
        y0 = -160 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        B, BL, R = "#FFFFFF", "#C9B8D9", "#FFB3CC"
        for s_ in (-1, 1):                                                  # patas
            shape(k, ellipse_pts(s_ * 55, y0 - 18, 50, 24, 0, 16), B, line=BL)
        shape(k, ellipse_pts(0, y0 - 170, 120, 140, 0, 30), B, line=BL)    # corpo
        shape(k, ellipse_pts(0, y0 - 150, 70, 90, 0, 24), "#FFF0F6", line=BL)
        shape(k, ellipse_pts(-110 * sx, y0 - 110, 34, 34, 0, 16), B, line=BL)   # rabinho pompom
        hy = y0 - 380
        o = math.sin(2 * math.pi * P["orelha"])
        for s_ in (-1, 1):                                                  # orelhas compridas
            a = s_ * 0.18 + 0.2 * o * s_
            c, s = math.cos(a), math.sin(a)
            pts = [(s_ * 40 + (x * c - y * s), hy - 80 + (x * s + y * c)) for x, y in ellipse_pts(0, -120, 36, 130, 0, 24)]
            shape(k, pts, B, line=BL)
            pts2 = [(s_ * 40 + (x * c - y * s), hy - 80 + (x * s + y * c)) for x, y in ellipse_pts(0, -120, 18, 100, 0, 20)]
            shape(k, pts2, R)
        shape(k, ellipse_pts(0, hy, 125, 110, 0, 32), B, line=BL)           # cabeça
        for s_ in (-1, 1):
            if P["piscar"] > 0.5 and s_ > 0:
                ln(k, [(s_ * 45 - 16, hy - 15), (s_ * 45, hy - 24), (s_ * 45 + 16, hy - 15)], "#2A1A2A", w=LINE)
            else:
                shape(k, ellipse_pts(s_ * 45, hy - 15, 20, 26, 0, 16), "#FFFFFF", line=BL)
                k.dot(s_ * 45 + 5 * sx, hy - 10, 11, _rgba("#2A1A2A"))
                k.dot(s_ * 45 + 9 * sx, hy - 18, 4, _rgba("#FFFFFF"))
            k.shape(ellipse_pts(s_ * 80, hy + 25, 22, 13, 0, 12), fill=_rgba("#FF9AB0", 0.8), line=0)
        n = math.sin(2 * math.pi * P["nariz"]) * 4
        shape(k, [(-14, hy + 18 + n), (14, hy + 18 + n), (0, hy + 32 + n)], "#FF7FA0", line="#D9506E", smooth=False)
        ln(k, [(0, hy + 32), (-16, hy + 48), (-30, hy + 44)], BL, w=LINE)
        ln(k, [(0, hy + 32), (16, hy + 48), (30, hy + 44)], BL, w=LINE)
        shape(k, [(-10, hy + 46), (10, hy + 46), (8, hy + 64), (-8, hy + 64)], "#FFFFFF", line=BL, smooth=False)   # dentinhos
        for s_ in (-1, 1):                                                  # bigodes
            for dy in (-6, 6):
                ln(k, [(s_ * 30, hy + 30 + dy), (s_ * 100, hy + 22 + dy * 1.6)], BL, w=LINE * 0.6)
        if P["ovo"] > 0.5:                                                  # mostra um ovinho na mão
            shape(k, ellipse_pts(110 * sx, y0 - 230, 30, 30, 0, 14), B, line=BL)
            _ovo(k, 120 * sx, y0 - 290, 1.1, 3)


PROPS.update({"grilo": Grilo, "tatu": Tatu, "elefante": Elefante, "ovinho": Ovinho, "cesta": Cesta, "coelhinho": Coelhinho})


# ───────────────────────── 24 Pão de Queijo ─────────────────────────

def _paozinho(k, x, y, s=1.0, mordido=0.0):
    """Pão de queijo redondinho, dourado, com rachadinhas; `mordido` tira um pedaço (aparece o miolo de queijo)."""
    shape(k, ellipse_pts(x, y, 62 * s, 52 * s, 0, 26), "#F2B45A", line="#B9762A")
    shape(k, ellipse_pts(x - 10 * s, y - 14 * s, 30 * s, 16 * s, -0.3, 14), "#F8D08C")
    for a, b in ((-0.6, 0.2), (0.4, 1.1)):
        ln(k, [(x + math.cos(a) * 40 * s, y - 10 * s + math.sin(a) * 20 * s), (x + math.cos(b) * 30 * s, y + math.sin(b) * 22 * s)], "#C9862E", w=LINE * 0.7)
    if mordido > 0.5:
        shape(k, ellipse_pts(x + 42 * s, y - 22 * s, 30 * s, 26 * s, 0, 18), "#FFF3C4", line="#E0C060")


class PaoQueijo(_Prop):
    """Pão de queijo GRANDE (o do Luisinho) com o fio de queijo que ESTICA: `estica` 0→1 tamanho do fio (até 900),
    `dir` direção do fio em voltas (0 = para cima, 0.25 = para a direita, −0.25 = esquerda), `mordido` 0/1,
    `vapor` fumacinha de quentinho."""

    def __init__(self):
        super().__init__("pao_queijo", "Pão de queijo", (1200, 1000), (600, 960), 300,
                         {"estica": 0.0, "dir": 0.0, "mordido": 0.0, "vapor": 1.0, "onda": 0.0})

    def paint(self, k, P):
        cx, cy = 0, -110
        e = max(0.0, min(1.0, P["estica"]))
        if e > 0.02:                                                     # o fio de queijo (ondulado), saindo da mordida
            L = 120 + 520 * e                                         # cabe no quadro do objeto
            a = 2 * math.pi * P["dir"] - math.pi / 2
            pts = []
            for i in range(31):
                u = i / 30
                px = cx + 40 + math.cos(a) * L * u - math.sin(a) * 18 * math.sin(u * 9 + P["onda"] * 6) * u
                py = cy - 20 + math.sin(a) * L * u + math.cos(a) * 18 * math.sin(u * 9 + P["onda"] * 6) * u
                pts.append((px, py))
            ln(k, pts, "#E0B030", w=LINE * 5.5)
            ln(k, pts, "#FFE27A", w=LINE * 3.6)
            q = pts[-1]
            shape(k, ellipse_pts(q[0], q[1], 26, 20, 0, 16), "#FFE27A", line="#E0B030")
        _paozinho(k, cx, cy, 1.9, P["mordido"])
        if P["vapor"] > 0.3:
            for j, x in enumerate((-50, 0, 50)):
                ln(k, [(cx + x, cy - 110), (cx + x + 14, cy - 150), (cx + x - 8, cy - 190), (cx + x + 6, cy - 230)], "#FFFFFF", w=LINE * 1.4, alpha=0.75)
        _carinha(k, cx - 15, cy + 5, {"lid": 0.0, "boca": 0.4 if P["mordido"] > 0.5 else 0.0}, "#8A5520", "#FF9A7A", esc=0.9)


class Tabuleiro(_Prop):
    """Tabuleiro (assadeira) com a fornada de pães de queijo fumegando. `quantos` 0→1 (vão sumindo quando comem),
    `vapor` fumacinha."""

    def __init__(self):
        super().__init__("tabuleiro", "Tabuleiro de pão de queijo", (1000, 600), (500, 560), 200, {"quantos": 1.0, "vapor": 1.0})

    def paint(self, k, P):
        box(k, -330, -60, 330, 0, "#9AA6B4", line="#5E6B7C", r=14)
        n = int(round(9 * max(0.0, min(1.0, P["quantos"]))))
        pos = [(-240 + i * 120, -95) for i in range(5)] + [(-180 + i * 120, -165) for i in range(4)]
        for i, (x, y) in enumerate(pos[:n]):
            _paozinho(k, x, y, 0.9)
        if P["vapor"] > 0.3:
            for x in (-180, 0, 180):
                ln(k, [(x, -200), (x + 16, -250), (x - 8, -300), (x + 8, -350)], "#FFFFFF", w=LINE * 1.3, alpha=0.7)


PROPS.update({"pao_queijo": PaoQueijo, "tabuleiro": Tabuleiro})
PROPS.update({"bateria_show": BateriaShow})


class Polvo(_Prop):
    """Polvo de Oito Braços (25): cabeção redondo rosa com topetinho, olhões e bochechas, 8 braços grossos com ventosas.
    Canais: `onda` fase contínua (os braços ondulam), `agita` 0→1 CONFUSÃO (os braços mexem para todo lado), `conta`
    0→8 braços levantados um a um (ponte: um, dois…), `abraco` 0→1 os braços se cruzam na frente (abraço de polvo),
    `tambor`/`pao`/`pente` 0/1 cada um num braço (toca tambor, come pão, penteia o topete), `tchau` 0→1 todos os braços
    acenando, `cor` 0→1 muda de cor (o polvo muda de cor para se esconder), `boca` 0→1, `lid` piscar."""

    def __init__(self):
        super().__init__("polvo", "Polvo", (1400, 1200), (700, 1150), 460,
                         {"onda": 0.0, "agita": 0.0, "conta": 0.0, "abraco": 0.0, "tambor": 0.0, "pao": 0.0, "pente": 0.0,
                          "tchau": 0.0, "cor": 0.0, "boca": 0.0, "lid": 0.0})

    @staticmethod
    def _braco(k, x0, y0, head, bend, tip, L, cor, linha, ventosa, onda, ag, i, K=1.0, r0=46.0):
        """Braço grosso que afina até uma pontinha redonda: direção = head + bend·s + tip·s³ (a ponta ENROLA) + uma onda
        que corre do corpo para a ponta, quase em fase entre os braços (dança junto, não embola)."""
        N = 22
        amp = 0.10 + 0.32 * ag
        pts = [(x0, y0)]
        for j in range(1, N + 1):
            s = j / N
            h = head + bend * s + tip * s ** 3 + amp * s * math.sin(2 * math.pi * onda - s * 2.6 + i * 0.7)
            x, y = pts[-1]
            pts.append((x + math.cos(h) * L / N, y + math.sin(h) * L / N))

        def raio(s):
            return (r0 * (1 - s) ** 0.85 + 7 * s) * K
        lado_a, lado_b, normais = [], [], []
        for j, (x, y) in enumerate(pts):
            a_, b_ = pts[max(0, j - 1)], pts[min(N, j + 1)]
            dx, dy = b_[0] - a_[0], b_[1] - a_[1]
            n_ = math.hypot(dx, dy) or 1
            nx, ny = -dy / n_, dx / n_
            normais.append((nx, ny))
            r = raio(j / N)
            lado_a.append((x + nx * r, y + ny * r))
            lado_b.append((x - nx * r, y - ny * r))
        tx, ty = pts[-1]
        shape(k, lado_a + [(tx + math.cos(h) * raio(1), ty + math.sin(h) * raio(1))] + lado_b[::-1], cor, line=linha)
        lado_v = 1 if tip >= 0 else -1                                     # ventosas do lado de DENTRO da curva
        for j in range(3, N - 1, 2):
            s = j / N
            r = raio(s)
            (x, y), (nx, ny) = pts[j], normais[j]
            k.shape(ellipse_pts(x + nx * r * 0.5 * lado_v, y + ny * r * 0.5 * lado_v, r * 0.3, r * 0.3, 0, 10), fill=_rgba(ventosa), line=0)
        return pts[-1], h

    def paint(self, k, P):
        cor = _mix("#F27BAE", "#6FCF7A", P["cor"])
        linha = dark(cor, 0.62)
        ventosa = _mix("#FFD1E3", "#C9F2CC", P["cor"])
        on, ag = P["onda"], max(0.0, min(1.0, P["agita"]))
        conta, ab, tc = max(0.0, min(8.0, P["conta"])), max(0.0, min(1.0, P["abraco"])), max(0.0, min(1.0, P["tchau"]))
        K = 0.84                                                           # cabe no quadro do nível (topete abaixo de −900)
        cx, cy = 0.0, -490.0 * K                                           # centro da cabeça (pernas novas: as pontinhas no chão)
        pontas, na_frente = {}, []
        ordem = (0, 7, 1, 6, 2, 5, 3, 4)                                   # desenha de fora para dentro
        for i in ordem:
            u = (i - 3.5) / 3.5                                            # −1 (esquerda) … +1 (direita)
            lado = 1 if u > 0 else -1
            # 20/11 (usuário: "melhore as pernas"): pernas em LEQUE que não se cruzam — descem, abrem pelo chão e a
            # pontinha enrola para cima; as do meio mais curtas, as de fora mais compridas
            x0, y0 = cx + u * 175 * K, cy + (175 + 45 * (1 - abs(u))) * K
            head = math.pi / 2 - u * 0.75
            bend = -u * 0.85
            tip = -lado * (1.3 + 0.6 * abs(u))
            L = (300 + 90 * abs(u)) * K
            sobe = max(0.0, min(1.0, conta - [3, 4, 2, 5, 1, 6, 0, 7].index(i)))   # contagem: de dentro para fora
            sobe = max(sobe, tc)
            if sobe > 0:                                                   # braço levantado (contagem / tchau): sai do lado da cabeça
                alvo = -math.pi / 2 + lado * (0.2 + 1.05 * abs(u))         # em leque: os de dentro mais para cima
                head = head + (alvo - head) * sobe
                bend = bend * (1 - sobe) + 0.25 * lado * sobe
                tip = tip * (1 - sobe) + 1.1 * lado * sobe
                bx, by = cx + lado * (205 - 25 * abs(u)) * K, cy + (110 + 60 * abs(u)) * K   # nasce na borda da cabeça
                x0, y0 = x0 + (bx - x0) * sobe, y0 + (by - y0) * sobe
                L = L * (1 - 0.1 * sobe)
            if ab > 0 and i in (0, 1, 6, 7):                               # abraço: os braços de FORA abrem e envolvem quem está do lado
                alvo = math.pi + 0.35 if lado < 0 else -0.35
                head = head + (alvo - head) * ab
                bend = bend * (1 - ab) + 1.5 * lado * ab                      # curva para baixo e de volta para o corpo
                tip = tip * (1 - ab) + (1.1 if lado > 0 else -1.1) * ab
                bx, by = cx + lado * 200 * K, cy + (120 + (60 if i in (1, 6) else 0)) * K
                x0, y0 = x0 + (bx - x0) * ab, y0 + (by - y0) * ab
                L = L * (1 + 0.1 * ab) if i in (0, 7) else L * (1 - 0.05 * ab)
            if P["tambor"] > 0.5 and i == 0:
                head, bend, tip = math.pi * 0.95, -0.25, -0.2
            if P["pao"] > 0.5 and i == 7:                                  # sobe pela lateral e leva o pão para perto da boca
                head, bend, tip = -0.5, -0.9, -0.5
                x0, y0 = cx + 205 * K, cy + 120 * K
            if P["pente"] > 0.5 and i == 6:                                # sobe pela lateral e penteia o TOPETE (não passa no rosto)
                head, bend, tip = -math.pi / 2 + 0.15, -1.1, -0.9
                x0, y0 = cx + 215 * K, cy + 40 * K
                L = 330 * K
            if sobe > 0.3 or (ab > 0.5 and i in (0, 1, 6, 7)) or (P["pao"] > 0.5 and i == 7) or (P["pente"] > 0.5 and i == 6):
                na_frente.append((i, x0, y0, head, bend, tip, L))         # levantado/abraçando: POR CIMA da cabeça
                continue
            pontas[i] = self._braco(k, x0, y0, head, bend, tip, L, cor, linha, ventosa, on, ag, i, K)
        shape(k, ellipse_pts(cx, cy, 240 * K, 255 * K, 0, 40), cor, line=linha)                       # cabeça
        shape(k, ellipse_pts(cx - 80 * K, cy - 120 * K, 70 * K, 40 * K, -0.5, 20), _mix(cor, "#FFFFFF", 0.35))  # brilho
        for dx, h_ in ((-22, 70), (0, 90), (24, 66)):                                        # topetinho
            ln(k, [(cx + dx * K, cy - 245 * K), (cx + dx * 1.6 * K, cy - (245 + h_ * 0.6) * K), (cx + dx * 0.4 * K, cy - (245 + h_) * K)], linha, w=LINE * 1.3)
        for s_ in (-1, 1):                                                                    # olhões
            ex, ey = cx + s_ * 82 * K, cy - 10 * K
            if P["lid"] > 0.5:
                ln(k, [(ex - 36 * K, ey), (ex, ey - 22 * K), (ex + 36 * K, ey)], "#2B2B3A", w=LINE * 1.3)
            else:
                shape(k, ellipse_pts(ex, ey, 44 * K, 54 * K, 0, 22), "#FFFFFF", line=linha)
                k.dot(ex + (6 + 8 * math.sin(2 * math.pi * on * 0.5) * ag) * K, ey + 10 * K, 22 * K, _rgba("#2B2B3A"))
                k.dot(ex + 14 * K, ey - 2 * K, 7 * K, _rgba("#FFFFFF"))
            k.shape(ellipse_pts(cx + s_ * 150 * K, cy + 70 * K, 34 * K, 22 * K, 0, 14), fill=_rgba("#FF6F91", 0.55), line=0)
        b = max(0.0, min(1.0, P["boca"]))
        if b < 0.15:
            ln(k, [(cx - 50 * K, cy + 82 * K), (cx, cy + 118 * K), (cx + 50 * K, cy + 82 * K)], "#8A2E2E", w=LINE * 1.3)
        else:
            shape(k, [(cx - 58 * K, cy + 78 * K), (cx + 58 * K, cy + 78 * K), (cx + 30 * K, cy + (90 + 70 * b) * K), (cx - 30 * K, cy + (90 + 70 * b) * K)],
                  "#8A2E2E", line=linha)
            shape(k, ellipse_pts(cx, cy + (92 + 52 * b) * K, 24 * K, (12 * b + 4) * K, 0, 12), "#FF8FA8")
        for i, x0, y0, head, bend, tip, L in na_frente:
            pontas[i] = self._braco(k, x0, y0, head, bend, tip, L, cor, linha, ventosa, on, 0.15 + ag, i, K, r0=40.0)
        if P["tambor"] > 0.5 and 0 in pontas:                              # tamborzinho na ponta do braço 0
            (tx, ty), _ = pontas[0]
            box(k, tx - 70 * K, ty - 40 * K, tx + 70 * K, ty + 40 * K, "#E9545D", line="#B83A42", r=12)
            shape(k, ellipse_pts(tx, ty - 40 * K, 70 * K, 16 * K, 0, 20), "#FFF6E8", line="#E0C9A6")
            for dx in (-40, 0, 40):
                ln(k, [(tx + dx * K, ty - 30 * K), (tx + (dx + 20) * K, ty + 34 * K)], "#FFD23F", w=LINE)
        if P["pao"] > 0.5 and 7 in pontas:
            (tx, ty), _ = pontas[7]
            _paozinho(k, tx, ty, 0.9 * K, 1.0)
        if P["pente"] > 0.5 and 6 in pontas:
            (tx, ty), _ = pontas[6]
            box(k, tx - 60 * K, ty - 12 * K, tx + 60 * K, ty + 12 * K, "#3C8BF0", line="#2A64B8", r=6)
            for j in range(9):
                ln(k, [(tx + (-52 + j * 13) * K, ty + 10 * K), (tx + (-52 + j * 13) * K, ty + 34 * K)], "#3C8BF0", w=LINE * 0.9)


PROPS.update({"polvo": Polvo})


class Gelatina(_Prop):
    """Gelatina da vovó (26): pudim de forma canelada, vermelho translúcido com brilho, carinha. Canais: `fase` contínua
    (linear) que move o balanço, `treme` 0→1 amplitude do treme-treme, `mole` 0→1 amolece (abaixa e esparrama — "fica
    molinho"), `congela` 0→1 fica azul de gelo, durinha, com cristais ("congelou!"), `pernas` 0/1 perninhas para correr
    (fase `anda`), `prato` 0/1 o pratinho embaixo, `boca` 0→1, `lid` 0/1, `olha` −1..1 para onde olha."""

    def __init__(self):
        super().__init__("gelatina", "Gelatina", (1000, 900), (500, 840), 380,
                         {"fase": 0.0, "treme": 0.0, "mole": 0.0, "congela": 0.0, "pernas": 0.0, "anda": 0.0, "prato": 1.0,
                          "boca": 0.3, "lid": 0.0, "olha": 0.0})

    @staticmethod
    def _mix(a: str, b: str, t: float) -> str:
        ca, cb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
        return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(ca, cb))

    def paint(self, k, P):
        c = max(0.0, min(1.0, P["congela"]))
        m = max(0.0, min(1.0, P["mole"]))
        amp = max(0.0, min(1.0, P["treme"])) * (1.0 - c)
        ph = P["fase"] * 2 * math.pi
        cor = self._mix("#F0384F", "#8FD3F4", c)
        cor2 = self._mix("#FF7085", "#C9ECFB", c)
        linha = self._mix("#A81E33", "#3F86BC", c)
        base = 0.0
        pe = P["pernas"] > 0.5
        if pe:                                                     # perninhas correndo (tênis brancos)
            base = -110.0
            for s_, d_ in ((-1, 0.0), (1, 0.5)):
                a = math.sin((P["anda"] + d_) * 2 * math.pi)
                x0, y0 = s_ * 60, base + 5
                x1, y1 = x0 + 50 * a, -14 - 26 * max(0.0, -a)
                ln(k, [(x0, y0), (x1, y1)], linha, w=LINE * 5.6)
                ln(k, [(x0, y0), (x1, y1)], cor, w=LINE * 3.8)
                shape(k, ellipse_pts(x1 + 12, y1 + 4, 30, 15, 0, 14), "#FFFFFF", line="#9FB3C8")
        elif P["prato"] > 0.5:
            shape(k, ellipse_pts(0, -12, 260 + 40 * m, 34, 0, 28), "#FFFFFF", line="#9FB3C8")
            shape(k, ellipse_pts(0, -18, 190 + 40 * m, 18, 0, 24), "#EEF4FA", line="#C3D2E0", w=LINE * 0.6)
        H = 300 * (1.0 - 0.38 * m)
        Wf = 1.0 + 0.32 * m
        sq = 1.0 + 0.06 * amp * math.cos(2 * ph)

        def tf(x, h):                                              # h 0 (base) → 1 (topo): o topo balança mais
            sx = (1.0 + 0.05 * amp * math.sin(2 * ph) * h) * Wf / sq ** 0.5
            return (x * sx + 46 * amp * math.sin(ph) * h * h, base - 28 - h * H * sq)

        # perfil: 3 andares canelados (largura em função da altura)
        prof = [(0.0, 190), (0.42, 168), (0.48, 150), (0.80, 128), (0.86, 108), (1.0, 70)]

        def w_at(h):
            for (h0, w0), (h1, w1) in zip(prof, prof[1:]):
                if h <= h1:
                    return w0 + (w1 - w0) * (h - h0) / (h1 - h0)
            return prof[-1][1]
        dir_ = [tf(w_at(i / 40), i / 40) for i in range(41)]
        topo = [tf(70 * math.cos(math.pi * i / 12), 1.0 + 0.10 * math.sin(math.pi * i / 12)) for i in range(1, 12)]
        esq = [tf(-w_at(i / 40), i / 40) for i in range(40, -1, -1)]
        shape(k, dir_ + topo + esq, cor, line=linha)
        for h in (0.45, 0.83):                                     # degraus dos andares
            ln(k, [tf(x, h) for x in np.linspace(-w_at(h) + 6, w_at(h) - 6, 16)], linha, w=LINE * 0.8)
        for x in (-0.55, 0.0, 0.55):                               # caneluras
            ln(k, [tf(x * w_at(h), h) for h in np.linspace(0.04, 0.42, 6)], linha, w=LINE * 0.6, alpha=0.6)
            ln(k, [tf(x * w_at(h), h) for h in np.linspace(0.50, 0.80, 5)], linha, w=LINE * 0.6, alpha=0.6)
        bx, by = tf(-95, 0.62)                                     # brilho
        k.shape(ellipse_pts(bx, by, 22, 52, 0.25, 16), fill=_rgba("#FFFFFF", 0.75), line=0)
        tx, ty = tf(-30, 1.03)
        k.shape(ellipse_pts(tx, ty, 26, 10, 0.0, 12), fill=_rgba(cor2, 0.95), line=0)
        if c > 0.4:                                                # cristais de gelo
            for (x, h, r) in ((-150, 0.2, 22), (140, 0.35, 18), (60, 0.95, 16), (-90, 0.88, 14), (175, 0.05, 14)):
                px, py = tf(x * w_at(h) / 190 if abs(x) > 100 else x, h)
                for a in (0, math.pi / 3, 2 * math.pi / 3):
                    ln(k, [(px - r * math.cos(a), py - r * math.sin(a)), (px + r * math.cos(a), py + r * math.sin(a))], "#FFFFFF", w=LINE * 0.9)
        fx, fy = tf(0, 0.27)
        _carinha(k, fx + 14 * P["olha"], fy, {"lid": P["lid"], "boca": P["boca"] if c < 0.5 else 0.45}, linha,
                 "#FFC2CC" if c < 0.5 else "#FFFFFF", esc=1.55)


PROPS.update({"gelatina": Gelatina})


def _limao(k: Ink, x: float, y: float, r: float, ang: float = 0.0, folha: bool = True) -> None:
    """limão desenhado em pé (oval com biquinhos), `r` = meia-largura."""
    pts = []
    for i in range(24):
        a = 2 * math.pi * i / 24
        bico = 1.0 + 0.22 * max(0.0, math.cos(a)) ** 8 + 0.22 * max(0.0, -math.cos(a)) ** 8
        px, py = math.cos(a) * r * 1.18 * bico, math.sin(a) * r * 0.9
        pts.append((x + px * math.cos(ang) - py * math.sin(ang), y + px * math.sin(ang) + py * math.cos(ang)))
    shape(k, pts, "#C8E64C", line="#6E9A1E")
    k.shape(ellipse_pts(x - r * 0.4, y - r * 0.38, r * 0.3, r * 0.13, -0.4, 10), fill=_rgba("#FFFFFF", 0.65), line=0)
    if folha:
        shape(k, ellipse_pts(x + r * 0.3, y - r * 1.0, r * 0.5, r * 0.2, -0.6, 12), "#3FAE3A", line="#2A7A28")


class Limoeiro(_Prop):
    """Pé de limão da vovó (27): tronco, copa redonda verde com limõezinhos. `balanco` fase (a copa balança),
    `cai` 0→1 um limão cai do galho até o chão (quica), `quantos` 0→1 limões na copa. Desenho × K = 0,8 para caber no
    quadro do nível (o roteiro compensa na profundidade: `LIMOEIRO_K`)."""

    K = 0.8

    def __init__(self):
        super().__init__("limoeiro", "Limoeiro", (1300, 1300), (650, 1240), 720, {"balanco": 0.0, "cai": 0.0, "quantos": 1.0})

    def paint(self, k, P):
        K = self.K
        sw = math.sin(P["balanco"] * 2 * math.pi) * 14 * K

        def Q(pts):
            return [(x * K, y * K) for x, y in pts]
        shape(k, Q([(-50, 0), (50, 0), (38, -330), (90, -430), (60, -445), (10, -360), (-20, -460), (-50, -450), (-36, -330)]),
              "#9A6A3E", line="#6E4826", smooth=False)
        for (cx, cy, rx, ry) in ((-230, -560, 230, 190), (220, -560, 230, 190), (0, -700, 280, 220), (-120, -470, 220, 140),
                                 (140, -470, 220, 140)):
            shape(k, ellipse_pts((cx + sw / K * (1 + (-cy - 450) / 300)) * K, cy * K, rx * K, ry * K, 0, 30), "#4DBB4A", line="#2E8A30")
        lim = [(-280, -560), (-150, -680), (40, -780), (210, -650), (300, -520), (-40, -560), (120, -480), (-220, -440),
               (-80, -440), (260, -400)]
        n = int(round(len(lim) * max(0.0, min(1.0, P["quantos"]))))
        for i, (x, y) in enumerate(lim[:n]):
            _limao(k, (x + sw / K * (1 + (-y - 450) / 300)) * K, y * K, 34 * K, ang=0.3 * ((i % 3) - 1), folha=i % 2 == 0)
        c = max(0.0, min(1.0, P["cai"]))
        if c > 0.0:                                            # o limão que cai do galho e quica
            u = min(1.0, c / 0.75)
            y = -470 + (470 - 40) * u * u
            if c > 0.75:
                q = (c - 0.75) / 0.25
                y = -40 - 90 * math.sin(math.pi * q)
            _limao(k, 230 * K, y * K, 40 * K, ang=c * 3.0)


class LimaoCara(_Prop):
    """Limão grande com carinha (objeto-personagem da 27): `careta` 0→1 também fica azedo (olhos "> <", boca torta,
    treme), `pulo` 0→1 dá um pulinho, `boca` 0→1, `lid`, `fase` (linear) para tremer."""

    def __init__(self):
        super().__init__("limao_cara", "Limão com carinha", (800, 760), (400, 700), 300,
                         {"careta": 0.0, "pulo": 0.0, "boca": 0.3, "lid": 0.0, "fase": 0.0})

    def paint(self, k, P):
        c = P["careta"] > 0.5
        dx = math.sin(P["fase"] * 2 * math.pi * 6) * 6 if c else 0.0
        y = -150 - 90 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        _limao(k, dx, y, 140)
        if c:
            for sd in (-1, 1):
                ex, ey = dx + sd * 48, y - 20
                ln(k, [(ex + sd * 22, ey - 16), (ex - sd * 12, ey), (ex + sd * 22, ey + 16)], "#2A4A10", w=LINE * 1.2)
            ln(k, [(dx - 34 + 68 * i / 6, y + 40 + (6 if i % 2 else -6) + (i - 3) * 2) for i in range(7)], "#2A4A10", w=LINE * 1.2)
            for sd in (-1, 1):                                  # risquinhos de tremedeira
                ln(k, [(dx + sd * 190, y - 40), (dx + sd * 215, y - 60)], "#6E9A1E", w=LINE)
                ln(k, [(dx + sd * 195, y + 10), (dx + sd * 225, y + 4)], "#6E9A1E", w=LINE)
        else:
            _carinha(k, dx, y + 10, {"lid": P["lid"], "boca": P["boca"]}, "#2A4A10", "#FF9A7A", esc=1.4)


PROPS.update({"limoeiro": Limoeiro, "limao_cara": LimaoCara})


def _estrela(k: Ink, x: float, y: float, r: float, cor: str, ang: float = 0.0) -> None:
    pts = [(x + math.cos(ang + i * math.pi / 5 - math.pi / 2) * (r if i % 2 == 0 else r * 0.45),
            y + math.sin(ang + i * math.pi / 5 - math.pi / 2) * (r if i % 2 == 0 else r * 0.45)) for i in range(10)]
    shape(k, pts, cor, smooth=False)


class Destaque(_Prop):
    """Marcador de PARTE DO CORPO (28 "Do Pé à Cabeça"): anel de estrelinhas girando e pulsando em volta do ponto.
    `giro` fase (linear), `pulso` 0→1 (cresce na batida), `cor` 0..4. A origem é o CENTRO do anel."""

    CORES = ("#FFD23F", "#FF6FA8", "#3C8BF0", "#2DB34A", "#B865E6")

    def __init__(self):
        super().__init__("destaque", "Destaque de parte do corpo", (700, 700), (350, 350), 300, {"giro": 0.0, "pulso": 0.0, "cor": 0.0})

    def paint(self, k, P):
        cor = self.CORES[int(round(P["cor"])) % len(self.CORES)]
        R_ = 120 * (1.0 + 0.18 * max(0.0, min(1.0, P["pulso"])))
        g = P["giro"] * 2 * math.pi
        for i in range(6):
            a = g + i * math.pi / 3
            _estrela(k, math.cos(a) * R_, math.sin(a) * R_, 26 if i % 2 else 34, cor, ang=a)
        for i in range(6):
            a = -g * 0.7 + (i + 0.5) * math.pi / 3
            k.dot(math.cos(a) * R_ * 0.72, math.sin(a) * R_ * 0.72, 7, _rgba("#FFFFFF", 0.9))


PROPS.update({"destaque": Destaque})


class Lanterna(_Prop):
    """Lanterna de mão GRANDE (Fofolucos 01: "mas se acende a lanterna…"): corpo amarelo, vidro, botão. `liga` 0→1 acende o
    facho de luz (cone amarelo-claro transparente), `dir` em voltas (0 = para a direita, −0.25 = para cima)."""

    def __init__(self):
        super().__init__("lanterna", "Lanterna", (1400, 900), (700, 840), 260, {"liga": 0.0, "dir": 0.0})

    def paint(self, k, P):
        a = 2 * math.pi * P["dir"]
        def R(x, y):
            return (x * math.cos(a) - y * math.sin(a), -120 + x * math.sin(a) + y * math.cos(a))
        lg = max(0.0, min(1.0, P["liga"]))
        if lg > 0.02:                                           # facho de luz
            pts = [R(110, -38), R(110 + 520, -230), R(110 + 560, 0), R(110 + 520, 230), R(110, 38)]
            shape(k, pts, "#FFF6A8", line="#FFF6A8", alpha=0.55 * lg, w=0.0)
        shape(k, [R(-120, -34), R(60, -34), R(60, 34), R(-120, 34)], "#FFC93C", line="#C98A1E", smooth=False)
        shape(k, [R(60, -50), R(112, -50), R(112, 50), R(60, 50)], "#FF8A3D", line="#C9561A", smooth=False)
        shape(k, [R(104, -42), R(118, -42), R(118, 42), R(104, 42)], "#FFF6A8" if lg > 0.5 else "#CFE8FA", line="#9FB3C8", smooth=False)
        shape(k, ellipse_pts(*R(-20, -34), 16, 9, a, 12), "#E9433F", line="#A82A26")


PROPS.update({"lanterna": Lanterna})


class EspelhoReflexo(_Prop):
    """Espelho de pé da Vila Monstrinha (Fofolucos 02, "o Bilu treinou no espelho a careta mais feroz… mas o espelho fez
    igual"): moldura roxa com chifrinhos, pezinhos, e DENTRO o REFLEXO de verdade de um monstrinho (desenhado pelo próprio
    personagem, virado para quem está na frente e recortado no vidro).
    Canais: `quem` 0–5 (bilu, teco, gogo, mimi, zuzu, nhoque), `rawr` 0→1 (o reflexo faz o RAWR: garras, dentes,
    sobrancelha brava), `susto` 0→1 (olhão arregalado), `fofo` 0→1 (carinha fofinho), `vira` (virada do reflexo:
    −0,45 = olhando para a esquerda, para quem está na frente), `brilho` 0→1 (estrelinha no vidro), `tam` escala do reflexo."""
    QUEM = ("bilu", "teco", "gogo", "mimi", "zuzu", "nhoque")

    def __init__(self):
        super().__init__("espelho_reflexo", "Espelho com reflexo", (700, 900), (350, 860), 760,
                         {"quem": 0.0, "rawr": 0.0, "susto": 0.0, "fofo": 0.0, "vira": -0.45, "brilho": 0.0, "tam": 0.95})

    def paint(self, k, P):
        from ..core.registry import character
        from .base import expression
        cx, cy, rx, ry = 0.0, -470.0, 190.0, 255.0                     # vidro (oval)
        moldura, sombra = "#7B4BE0", "#5B31B5"
        for sx in (-1, 1):                                              # pezinhos e chifrinhos da moldura
            shape(k, [(sx * 105, -215), (sx * 145, -215), (sx * 178, 0), (sx * 118, 0)], sombra, smooth=False)
            shape(k, [(sx * 100, cy - ry - 18), (sx * 78, cy - ry - 110), (sx * 42, cy - ry - 12)], "#FFD23F")
        shape(k, ellipse_pts(cx, cy, rx + 34, ry + 34, 0, 48), moldura)
        shape(k, ellipse_pts(cx, cy + 10, rx + 34, ry + 26, 0, 48), sombra, alpha=0.35)
        shape(k, ellipse_pts(cx, cy, rx, ry, 0, 48), "#BFE6FF")
        for j in range(5):                                              # bolinhas na moldura (Vila Monstrinha)
            a = -math.pi / 2 + (j - 2) * 0.55
            shape(k, ellipse_pts(cx + (rx + 17) * math.cos(a), cy + (ry + 17) * math.sin(a), 9, 9, 0, 12),
                  ("#FF6FB1", "#FFD23F", "#38C44F", "#2F9BF0", "#FF8A2B")[j])
        # reflexo: o próprio monstrinho, recortado no vidro
        cid = self.QUEM[int(round(max(0, min(5, P["quem"]))))]
        ch = character(cid)
        rw, su, fo = (max(0.0, min(1.0, P[c])) for c in ("rawr", "susto", "fofo"))
        pose = {**expression("happy"), "turn": P["vira"], "mouth": "X"}
        if fo > 0.01:
            pose = {**pose, **expression("fofinho", fo)}
        if su > 0.01:
            pose = {**pose, **expression("shock", su), "mouth": "O" if su > 0.5 else "X"}
        if rw > 0.01:
            garras = {"hand_n_x": -125, "hand_n_y": -115, "hand_n_bend": 0.6, "paw_n": 3, "hand_f_x": 125, "hand_f_y": -115,
                      "hand_f_bend": -0.6, "paw_f": 3}
            pose = {**pose, **{c: pose.get(c, 0.0) + (v - pose.get(c, 0.0)) * rw for c, v in garras.items() if c.startswith("hand")},
                    "paw_n": 3 if rw > 0.5 else 0, "paw_f": 3 if rw > 0.5 else 0,
                    "brow_l": 0.85 * rw, "brow_r": 0.85 * rw, "jaw": 0.4 * rw, "smile": 0.6,
                    "mouth": "D" if rw > 0.4 else pose["mouth"], "eyes_happy": 0.0, "lid": 0.0}
        c = k.c
        c.save()
        clip = skia.Path()
        clip.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
        c.clipPath(clip, skia.ClipOp.kIntersect, True)
        tam = P["tam"]
        c.translate(cx + 10, cy + ry * 1.32)                             # reflexo grande: o pé fica abaixo do vidro (cabeça e garras enchem o espelho)
        c.scale(tam, tam)
        ch.draw(k, ch.pose(**pose))
        c.restore()
        c.save()
        c.clipPath(clip, skia.ClipOp.kIntersect, True)
        for dx, wd in ((-120, 34), (-60, 16)):                           # faixas de brilho do vidro (por cima do reflexo)
            shape(k, [(cx + dx, cy - ry), (cx + dx + wd, cy - ry), (cx + dx + wd + 260, cy + ry), (cx + dx + 260, cy + ry)],
                  "#FFFFFF", alpha=0.28, smooth=False)
        c.restore()
        if P["brilho"] > 0.05:
            _estrela(k, cx + 120, cy - 170, 34 * P["brilho"], "#FFFFFF")


PROPS.update({"espelho_reflexo": EspelhoReflexo})


class LogoPNG(_Prop):
    """Logo do canal a partir do PNG aprovado (Fofolucos: library/brand/fofolucos/logo.png) para a vinheta.
    Canais: `escala` (entra com "pop"), `giro` (balanço). Cabe no quadro padrão dos níveis (1300×1000): 1100 de largura."""
    _cache: dict = {}

    def __init__(self):
        super().__init__("logo_png", "Logo do canal (PNG)", (1300, 1000), (650, 900), 600, {"escala": 1.0, "giro": 0.0})

    def paint(self, k, P):
        s = max(0.0, P["escala"])
        if s < 0.02:
            return
        from ..core.canal import atual
        arq = str(atual().logo_png or "")
        img = self._cache.get(arq)
        if img is None:
            img = self._cache[arq] = skia.Image.open(arq)
        W = 1100.0
        Hh = W * img.height() / img.width()
        k.c.save()
        k.c.translate(0, -510)
        k.c.rotate(math.degrees(P["giro"]))
        k.c.scale(s, s)
        k.c.drawImageRect(img, skia.Rect(-W / 2, -Hh / 2, W / 2, Hh / 2),
                          skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True))
        k.c.restore()


PROPS.update({"logo_png": LogoPNG})


class Pena(_Prop):
    """Pena de cosquinha (Fofolucos 03): pena comprida e fofinha, levemente curvada, com farpinhas por dentro e penugem na
    base. `giro` (rad) inclina; `mexe` cresce com o tempo e faz a pena ABANAR (cosquinha: sin(2π·mexe) · 0,35 rad);
    `cor` 1 rosa · 2 lilás · 3 amarelo. A origem é a ponta de baixo da haste (onde a mão segura)."""
    CORES = {1: ("#FF6FB5", "#FFB8DC"), 2: ("#A77BFF", "#D9C6FF"), 3: ("#FFC93D", "#FFE9A6")}

    def __init__(self):
        super().__init__("pena", "Pena de cosquinha", (1100, 720), (550, 660), 300, {"giro": 0.0, "mexe": 0.0, "cor": 1.0})

    def paint(self, k, P):
        c0, c1 = self.CORES.get(int(round(P["cor"])), self.CORES[1])
        ang = P["giro"] + 0.35 * math.sin(2 * math.pi * P["mexe"])
        k.c.save()
        k.c.rotate(math.degrees(ang), 0, 0)
        L, base = 400.0, -60.0

        def eixo(u):                                          # haste levemente curvada
            return 28 * math.sin(math.pi * u * 0.9), base - u * L

        esq, dir_ = [], []
        for j in range(31):
            u = j / 30
            cx, cy = eixo(u)
            w = 92 * (math.sin(math.pi * min(1.0, u ** 0.75)) ** 0.65) * (1 - 0.15 * u)
            esq.append((cx - w, cy))
            dir_.append((cx + w * 0.85, cy))
        shape(k, esq + list(reversed(dir_)), c0)
        for j in range(2, 12):                                # farpinhas claras (da haste para fora, inclinadas para cima)
            u = j / 13
            cx, cy = eixo(u)
            w = 92 * (math.sin(math.pi * u ** 0.75) ** 0.65) * (1 - 0.15 * u)
            ln(k, [(cx - 6, cy), (cx - w * 0.75, cy - 38)], c1, w=LINE * 1.4)
            ln(k, [(cx + 6, cy), (cx + w * 0.65, cy - 34)], c1, w=LINE * 1.4)
        for dx, dy, r in ((-26, -46, 22), (22, -50, 20), (-4, -34, 18), (-40, -70, 16), (34, -74, 15)):   # penugem
            shape(k, ellipse_pts(dx, dy, r, r, 0, 18), c1)
        ln(k, [(0, 0)] + [eixo(j / 20 * 0.97) for j in range(21)], "#FFFFFF", w=LINE * 2.0)        # haste
        k.c.restore()


class Mosquinha(_Prop):
    """Mosquinha fofa (Fofolucos 03, pousa no chifrinho do Zuzu): bolinha azul-escura com olhões brancos e sorriso,
    asinhas transparentes que BATEM com `asa` (cresce com o tempo: sin(2π·asa·…)); `pousada` 0→1 fecha as asinhas.
    A origem é o pezinho (para pousar onde a chave mandar)."""

    def __init__(self):
        super().__init__("mosquinha", "Mosquinha", (360, 360), (180, 300), 120, {"asa": 0.0, "pousada": 0.0, "giro": 0.0})

    def paint(self, k, P):
        k.c.save()
        k.c.rotate(math.degrees(P["giro"]), 0, -60)
        pous = max(0.0, min(1.0, P["pousada"]))
        bat = (1 - pous) * math.sin(2 * math.pi * P["asa"])
        for s_ in (-1, 1):                                      # asinhas (atrás do corpo)
            a = s_ * (0.5 + 0.45 * bat) * (1 - 0.6 * pous)
            pts = ellipse_pts(s_ * 48, -118, 52, 30, a, 24)
            shape(k, pts, "#DDF3FF", alpha=0.75)
        for s_ in (-1, 1):                                      # perninhas
            ln(k, [(s_ * 14, -30), (s_ * 22, -4)], "#2C2F66", w=LINE * 1.4)
        shape(k, ellipse_pts(0, -70, 52, 48, 0, 32), "#3B3F7A")                       # corpo
        shape(k, ellipse_pts(-12, -86, 14, 9, -0.5, 16), "#5A60A8")                   # brilho do corpo
        for s_ in (-1, 1):                                      # olhões
            shape(k, ellipse_pts(s_ * 20, -84, 17, 19, 0, 24), "#FFFFFF")
            shape(k, ellipse_pts(s_ * 20 + 3, -82, 8, 9, 0, 16), "#1E1E3A")
            k.dot(s_ * 20 + 6, -87, 3, _rgba("#FFFFFF", 1.0))
        ln(k, [(-12, -52), (0, -46), (12, -52)], "#FF9AC8", w=LINE * 1.3)              # sorrisinho
        k.c.restore()


PROPS.update({"pena": Pena, "mosquinha": Mosquinha})


def _roda(k, x, y, r, giro):
    """Roda de brinquedo: pneu escuro, calota clara e 4 raios que giram com `giro` (voltas)."""
    shape(k, ellipse_pts(x, y, r, r, 0, 28), "#3A3F4B", line=dark("#3A3F4B"))
    shape(k, ellipse_pts(x, y, r * 0.55, r * 0.55, 0, 22), "#D8DEE8", line=dark("#D8DEE8"))
    for j in range(4):
        a = 2 * math.pi * (giro + j / 4)
        ln(k, [(x, y), (x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a))], "#8E98A8", w=LINE * 0.9)


class Semaforo(_Prop):
    """Semáforo de rua (Laurinha 30): poste, caixa com 3 luzes; `luz` 0 vermelho · 1 amarelo · 2 verde (a acesa brilha,
    as outras ficam apagadinhas). A origem é o pé do poste."""

    def __init__(self):
        super().__init__("semaforo", "Semáforo", (420, 1000), (210, 960), 420, {"luz": 0.0})

    def paint(self, k, P):
        k.c.save()
        k.c.scale(0.8, 0.8)                                        # cabe no quadro fixo dos níveis (LEVEL_CANVAS)
        try:
            self._paint(k, P)
        finally:
            k.c.restore()

    def _paint(self, k, P):
        shape(k, [(-14, 0), (14, 0), (14, -560), (-14, -560)], "#5E6678", line=dark("#5E6678"), smooth=False)
        shape(k, [(-70, -560), (70, -560), (70, -900), (-70, -900)], "#2F3542", line=dark("#2F3542"))
        acesa = int(round(max(0.0, min(2.0, P["luz"]))))
        for j, (cor, apagada) in enumerate((("#FF4B4B", "#6E2B2B"), ("#FFD43B", "#6E5E2B"), ("#3DDC6B", "#2B5E3A"))):
            y = -845 + j * 110
            if j == acesa:
                shape(k, ellipse_pts(0, y, 62, 62, 0, 24), cor, alpha=0.35)        # brilho em volta
            shape(k, ellipse_pts(0, y, 42, 42, 0, 24), cor if j == acesa else apagada, line=dark("#2F3542"))
            if j == acesa:
                shape(k, ellipse_pts(-12, y - 14, 12, 8, -0.5, 12), "#FFFFFF", alpha=0.8)


class CarrinhoAberto(_Prop):
    """Carrinho aberto de criança (Laurinha 30, "saí no meu carrinho"), de lado, virado para a DIREITA: lataria rosa
    arredondada, volante, farol, 2 rodas que giram com `roda` (voltas). O personagem fica ATRÁS (z menor) no mesmo x:
    aparece do peito para cima, "sentado" dirigindo. `cor` 1 rosa · 2 azul · 3 amarelo."""
    CORES = {1: "#FF7FB3", 2: "#5DADF0", 3: "#FFC93D"}

    def __init__(self):
        super().__init__("carrinho_aberto", "Carrinho aberto", (1000, 560), (500, 520), 300, {"roda": 0.0, "cor": 1.0})

    def paint(self, k, P):
        cor = self.CORES.get(int(round(P["cor"])), self.CORES[1])
        corpo = [(-330, -35), (-340, -200), (-250, -260), (-60, -250), (40, -300), (250, -290), (330, -200), (340, -35)]   # desce até perto do chão: os pés do motorista não aparecem
        shape(k, corpo, cor, line=dark(cor))
        ln(k, [(40, -300), (90, -380)], "#5E6678", w=LINE * 2.2)                          # coluna do volante
        shape(k, ellipse_pts(95, -390, 50, 18, -0.4, 20), "#3A3F4B", line=dark("#3A3F4B"))   # volante
        shape(k, ellipse_pts(318, -220, 26, 22, 0, 16), "#FFF3B0", line=dark("#FFD43B"))      # farol
        shape(k, [(-345, -150), (-320, -150), (-320, -110), (-345, -110)], "#FF4B4B", line=dark("#FF4B4B"), smooth=False)  # lanterna
        ln(k, [(-200, -200), (180, -200)], dark(cor, 0.85), w=LINE * 1.2)                  # frisinho
        _roda(k, -210, -70, 80, P["roda"])
        _roda(k, 210, -70, 80, P["roda"])


class Onibus(_Prop):
    """Ônibus amarelo de cidade (Laurinha 30), de lado, virado para a DIREITA: janelas, porta, farol e rodas (`roda`)."""

    def __init__(self):
        super().__init__("onibus", "Ônibus", (1500, 760), (750, 720), 420, {"roda": 0.0})

    def paint(self, k, P):
        k.c.save()
        k.c.scale(0.8, 0.8)                                        # cabe no quadro fixo dos níveis (LEVEL_CANVAS)
        try:
            self._paint(k, P)
        finally:
            k.c.restore()

    def _paint(self, k, P):
        corpo = []
        for (cx, cy, r), t0 in (((590, -140, 50), 0.0), ((-590, -140, 50), math.pi / 2),           # cantos arredondados
                                ((-590, -510, 50), math.pi), ((550, -470, 90), 1.5 * math.pi)):  # (frente mais redonda)
            corpo += [(cx + r * math.cos(t0 + q * math.pi / 12), cy + r * math.sin(t0 + q * math.pi / 12)) for q in range(7)]
        shape(k, corpo, "#FFC93D", line=dark("#FFC93D"), smooth=False)
        for j in range(5):                                                                  # janelas
            x0 = -590 + j * 220
            shape(k, [(x0, -500), (x0 + 180, -500), (x0 + 180, -360), (x0, -360)], "#9BD3FF", line=dark("#9BD3FF"), smooth=False)
        shape(k, [(500, -500), (600, -500), (630, -420), (630, -360), (500, -360)], "#9BD3FF", line=dark("#9BD3FF"), smooth=False)
        shape(k, [(380, -340), (470, -340), (470, -120), (380, -120)], "#F2A93B", line=dark("#F2A93B"), smooth=False)   # porta
        ln(k, [(-640, -300), (640, -300)], "#FF7A3D", w=LINE * 3)                         # faixa
        shape(k, ellipse_pts(622, -170, 22, 20, 0, 14), "#FFF3B0", line=dark("#FFD43B"))
        _roda(k, -400, -90, 95, P["roda"])
        _roda(k, 400, -90, 95, P["roda"])


class Moto(_Prop):
    """Motinha de entrega (Laurinha 30, "e atrás uma motinha"), de lado, virada para a DIREITA: rodinhas (`roda`),
    guidão, banco e baú vermelho. O personagem fica ATRÁS (z menor), "montado"."""

    def __init__(self):
        super().__init__("moto", "Motinha", (900, 560), (450, 520), 260, {"roda": 0.0})

    def paint(self, k, P):
        shape(k, [(-220, -60), (-240, -210), (-60, -230), (120, -200), (200, -60)], "#7ED99B", line=dark("#7ED99B"))   # desce: esconde os pés
        shape(k, [(-270, -230), (-160, -230), (-160, -300), (-270, -300)], "#FF5A6E", line=dark("#FF5A6E"), smooth=False)   # baú (baixinho: não tampa o rosto)
        shape(k, [(-90, -230), (60, -230), (60, -255), (-90, -255)], "#3A3F4B", line=dark("#3A3F4B"), smooth=False)        # banco
        ln(k, [(150, -200), (210, -340)], "#5E6678", w=LINE * 2.2)
        ln(k, [(180, -345), (250, -335)], "#3A3F4B", w=LINE * 2.6)                         # guidão
        shape(k, ellipse_pts(228, -250, 22, 18, 0, 14), "#FFF3B0", line=dark("#FFD43B"))
        _roda(k, -170, -80, 72, P["roda"])
        _roda(k, 170, -80, 72, P["roda"])


PROPS.update({"semaforo": Semaforo, "carrinho_aberto": CarrinhoAberto, "onibus": Onibus, "moto": Moto})


# ───────────────────────── Fofolucos 05: futebol ─────────────────────────
class BolaFutebol(_Prop):
    """Bola de futebol (Fofolucos 05): branca com gomos roxo-escuros (pentágono no meio e meios-gomos na borda); `giro`
    (voltas) gira a bola rolando/voando; `amassa` 0→1 achata no chute/quique; `tipo` 1 = a "bola de TRAVESSEIRO"
    (travesseirinho creme com babadinho, o goleiro pega até ela). A origem é o pé da bola (no chão), raio 80."""
    R = 80.0

    def __init__(self):
        super().__init__("bola_futebol", "Bola de futebol", (400, 400), (200, 360), 160, {"giro": 0.0, "amassa": 0.0, "tipo": 0.0})

    def paint(self, k, P):
        r = self.R
        am = max(0.0, min(1.0, P["amassa"]))
        k.c.save()
        k.c.translate(0, 0)
        k.c.scale(1 + 0.22 * am, 1 - 0.22 * am)                     # achata a partir do chão
        k.c.translate(0, -r)
        if P["tipo"] > 0.5:
            self._travesseiro(k, P)
        else:
            self._bola(k, P, r)
        k.c.restore()

    def _bola(self, k, P, r):
        shape(k, ellipse_pts(0, 0, r, r, 0, 40), "#FFFFFF", line="#C9CFE0")
        k.c.save()
        clip = skia.Path()
        clip.addCircle(0, 0, r - 1.5)
        k.c.clipPath(clip, skia.ClipOp.kIntersect, True)
        a0 = 2 * math.pi * P["giro"]
        gomo = "#3A2A6B"

        def pent(cx, cy, rr, ang):
            return [(cx + rr * math.cos(ang + j * 2 * math.pi / 5 - math.pi / 2), cy + rr * math.sin(ang + j * 2 * math.pi / 5 - math.pi / 2))
                    for j in range(5)]
        shape(k, pent(0, 0, r * 0.34, a0), gomo, smooth=False)
        for j in range(5):
            a = a0 + j * 2 * math.pi / 5 - math.pi / 2
            cx, cy = math.cos(a) * r * 0.98, math.sin(a) * r * 0.98
            shape(k, pent(cx, cy, r * 0.3, a + math.pi / 5), gomo, smooth=False)
            ln(k, [(math.cos(a) * r * 0.34, math.sin(a) * r * 0.34), (math.cos(a) * r * 0.72, math.sin(a) * r * 0.72)], "#B9BFD6", w=LINE * 0.9)
        k.c.restore()
        shape(k, ellipse_pts(-r * 0.38, -r * 0.42, r * 0.2, r * 0.12, -0.6, 16), "#FFFFFF", alpha=0.85)   # brilho

    def _travesseiro(self, k, P):
        a = 0.35 * math.sin(2 * math.pi * P["giro"])
        k.c.save()
        k.c.rotate(math.degrees(a), 0, 0)
        pts = []
        for j in range(48):                                              # almofadinha de cantos fofos
            t = 2 * math.pi * j / 48
            c, s = math.cos(t), math.sin(t)
            pts.append((115 * math.copysign(abs(c) ** 0.55, c), 72 * math.copysign(abs(s) ** 0.55, s)))
        shape(k, pts, "#FFF1C9", line="#E6CF8F")
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):              # pontinhas
            shape(k, ellipse_pts(sx * 108, sy * 64, 16, 12, sx * sy * 0.7, 12), "#FFE39A")
        ln(k, [(-70, 0), (-35, -10), (0, 0), (35, 10), (70, 0)], "#F2D88E", w=LINE * 1.2)
        shape(k, ellipse_pts(-50, -36, 22, 10, -0.3, 14), "#FFFFFF", alpha=0.8)
        k.c.restore()


class Trave(_Prop):
    """Trave do gol (Fofolucos 05): dois postes e o travessão brancos (com sombrinha azulada), a REDE atrás em
    perspectiva (quadriculado branco translúcido). `rede` 0→1 = força do balanço da rede no GOL; `onda` cresce com o tempo
    (fase da balançada). A origem é o meio da linha do gol (no chão); 1000 de largura × 560 de altura."""

    def __init__(self):
        super().__init__("trave", "Trave do gol", (1300, 1000), (650, 900), 560, {"rede": 0.0, "onda": 0.0})

    def paint(self, k, P):
        Lx, Ht, T = 500.0, 560.0, 16.0                                   # meia largura, altura, meia espessura
        bx, bt, bb = 430.0, 470.0, -40.0                                  # fundo da rede (mais estreito, mais baixo, recuado)
        amp = 60.0 * max(0.0, min(1.0, P["rede"]))
        fase = 2 * math.pi * P["onda"]

        def rede(u, v):                                                   # u 0→1 (esq→dir), v 0→1 (alto→chão) no fundo
            x = -bx + 2 * bx * u
            y = -bt + (bt + bb) * v
            b = amp * math.sin(math.pi * u) * math.sin(math.pi * min(1.0, v * 1.1)) * math.cos(fase)
            return x + b * 0.25 * math.sin(fase * 0.5 + u * 3), y + b * 0.35 - b * 0.5
        fundo = [rede(u / 12, 0) for u in range(13)] + [rede(1, v / 8) for v in range(9)] + \
                [rede(1 - u / 12, 1) for u in range(13)] + [rede(0, 1 - v / 8) for v in range(9)]
        shape(k, fundo, "#FFFFFF", line="#FFFFFF", alpha=0.18, w=0.0)
        for s_ in (-1, 1):                                                # laterais da rede (do poste ao fundo)
            shape(k, [(s_ * Lx, -Ht), rede(0.5 + s_ * 0.5, 0), rede(0.5 + s_ * 0.5, 1), (s_ * Lx, 0)], "#FFFFFF", line="#FFFFFF", alpha=0.12, w=0.0)
        shape(k, [(-Lx, -Ht), (Lx, -Ht), rede(1, 0), rede(0, 0)], "#FFFFFF", line="#FFFFFF", alpha=0.12, w=0.0)
        for i in range(1, 12):                                            # quadriculado
            ln(k, [rede(i / 12, v / 10) for v in range(11)], "#FFFFFF", w=LINE * 0.8, alpha=0.6)
        for j in range(1, 9):
            ln(k, [rede(u / 14, j / 9) for u in range(15)], "#FFFFFF", w=LINE * 0.8, alpha=0.6)
        for s_ in (-1, 1):                                                # cordinhas do poste ao fundo
            for j in range(0, 5):
                v = j / 4
                ln(k, [(s_ * Lx, -Ht + (Ht) * v), rede(0.5 + s_ * 0.5, v)], "#FFFFFF", w=LINE * 0.8, alpha=0.6)
        for u in range(0, 7):
            ln(k, [(-Lx + 2 * Lx * u / 6, -Ht), rede(u / 6, 0)], "#FFFFFF", w=LINE * 0.8, alpha=0.6)
        for s_ in (-1, 1):                                                # postes
            shape(k, [(s_ * Lx - T, 0), (s_ * Lx + T, 0), (s_ * Lx + T, -Ht), (s_ * Lx - T, -Ht)], "#FFFFFF", line="#C9D3E6", smooth=False)
            shape(k, [(s_ * Lx + T * 0.2, 0), (s_ * Lx + T, 0), (s_ * Lx + T, -Ht + T), (s_ * Lx + T * 0.2, -Ht + T)], "#DCE4F2", smooth=False)
        shape(k, [(-Lx - T, -Ht - T), (Lx + T, -Ht - T), (Lx + T, -Ht + T), (-Lx - T, -Ht + T)], "#FFFFFF", line="#C9D3E6", smooth=False)
        shape(k, [(-Lx + T, -Ht + T * 0.2), (Lx - T, -Ht + T * 0.2), (Lx - T, -Ht + T), (-Lx + T, -Ht + T)], "#DCE4F2", smooth=False)


PROPS.update({"bola_futebol": BolaFutebol, "trave": Trave})


# ─── Laurinha 31: chulé de sapo ───
class Bota(_Prop):
    """Botina marrom do sapo (Laurinha 31), de perfil: cano, bico arredondado, sola escura e cadarço. `gira` (voltas)
    roda a bota voando; `cheiro` 0→1 solta as ondinhas verdes do chulé (fase em `onda`). Origem = sola, no chão."""

    def __init__(self):
        super().__init__("bota", "Botina", (720, 720), (360, 520), 230, {"gira": 0.0, "cheiro": 0.0, "onda": 0.0})

    def paint(self, k, P):
        k.c.save()
        k.c.rotate(360 * P["gira"], 0, -110)
        cou, esc = "#B8743A", "#7A4A22"
        shape(k, [(-70, -230), (40, -230), (46, -96), (150, -80), (176, -40), (170, -6), (-80, -6), (-84, -120)], cou, line=esc)
        shape(k, [(-86, -8), (178, -8), (178, 10), (-86, 10)], "#5A3A22", smooth=False)
        shape(k, [(-74, -232), (44, -232), (46, -206), (-76, -206)], "#8E5426", smooth=False)
        for j in range(3):
            y = -180 + j * 34
            ln(k, [(-10, y), (40, y + 12)], "#FFE7B8", w=LINE * 1.1)
        shape(k, ellipse_pts(110, -64, 26, 10, -0.2, 12), "#D99A5E", alpha=0.8)
        k.c.restore()
        _cheiro(k, P["cheiro"], P["onda"], 0, -240, 3)


def _cheiro(k, forca, onda, x, y, n, larg=70):
    """Ondinhas verdes de chulé subindo de (x, y): `forca` 0→1 (alfa e altura), `onda` fase."""
    f = max(0.0, min(1.0, forca))
    if f <= 0.02:
        return
    for j in range(n):
        x0 = x + (j - (n - 1) / 2) * larg
        pts = []
        for i in range(14):
            v = i / 13
            pts.append((x0 + 22 * math.sin(2 * math.pi * (v * 1.6 + onda + j * 0.3)), y - v * 230 * f))
        ln(k, pts, "#7BC043", w=LINE * 2.2, alpha=0.85 * f)


class NuvemChule(_Prop):
    """Nuvenzinha verde de CHULÉ (Laurinha 31): bolhas verdes fofas com carinha de 'eca' (olhinhos em X, língua de fora),
    ondinhas de cheiro saindo; `tam` 0→1 cresce, `onda` fase das ondinhas e do balanço, `cara` 0 sem carinha.
    Origem = base da nuvem."""

    def __init__(self):
        super().__init__("nuvem_chule", "Nuvem de chulé", (900, 760), (450, 640), 300, {"tam": 1.0, "onda": 0.0, "cara": 1.0})

    def paint(self, k, P):
        s = max(0.05, min(1.2, P["tam"]))
        bal = 10 * math.sin(2 * math.pi * P["onda"])
        k.c.save()
        k.c.scale(s, s)
        for (bx, by, r) in ((-150, -120, 110), (150, -120, 110), (-70, -200, 130), (80, -210, 125), (0, -110, 150)):
            shape(k, ellipse_pts(bx + bal * 0.5, by, r, r * 0.86, 0, 28), "#A6D96A", line="#6FA83A")
        for (bx, by, r) in ((-90, -230, 34), (60, -250, 28)):
            shape(k, ellipse_pts(bx, by, r, r * 0.6, -0.3, 14), "#D4F0A8", alpha=0.8)
        if P["cara"] > 0.5:
            for sx in (-1, 1):
                cx, cy = sx * 52 + bal * 0.5, -150
                ln(k, [(cx - 16, cy - 16), (cx + 16, cy + 16)], "#3E5E20", w=LINE * 1.4)
                ln(k, [(cx - 16, cy + 16), (cx + 16, cy - 16)], "#3E5E20", w=LINE * 1.4)
            shape(k, [(-34, -96), (34, -96), (20, -84), (-20, -84)], "#3E5E20", smooth=False)
            shape(k, ellipse_pts(10, -76, 16, 18, 0, 14), "#FF8FAE", line="#D8607F")
        k.c.restore()
        _cheiro(k, 1.0, P["onda"], 0, -300 * s, 3, larg=110 * s)


class Gamba(_Prop):
    """Gambá sentado (Laurinha 31): corpo preto-azulado, faixa branca da testa até o rabão felpudo, focinho rosado;
    `tapa` 0→1 a patinha sobe e TAPA O NARIZ (olhos apertados de 'que fedor!'); `rabo` fase do balanço do rabo.
    Origem = entre as patinhas, no chão."""

    def __init__(self):
        super().__init__("gamba", "Gambá", (760, 800), (380, 740), 420, {"tapa": 0.0, "rabo": 0.0})

    def paint(self, k, P):
        pr, esc, br = "#3B3A5A", "#24233A", "#FFFFFF"
        t = max(0.0, min(1.0, P["tapa"]))
        ba = 0.12 * math.sin(2 * math.pi * P["rabo"])
        k.c.save()                                               # rabão atrás, subindo pela direita
        k.c.rotate(math.degrees(ba), 120, -80)
        rabo = [(80, -60), (200, -120), (250, -260), (210, -400), (140, -430), (120, -350), (160, -250), (120, -150), (60, -110)]
        shape(k, rabo, pr, line=esc)
        ln(k, [(110, -90), (190, -150), (215, -260), (180, -380)], br, w=LINE * 5)
        k.c.restore()
        shape(k, ellipse_pts(0, -150, 140, 150, 0, 32), pr, line=esc)            # corpo
        shape(k, ellipse_pts(0, -110, 80, 90, 0, 24), "#5A5980", line=esc)        # barriga
        for sx in (-1, 1):                                                         # patinhas de baixo
            shape(k, ellipse_pts(sx * 60, -10, 40, 22, 0, 16), pr, line=esc)
        hy = -330
        for sx in (-1, 1):                                                         # orelhas
            shape(k, ellipse_pts(sx * 70, hy - 80, 30, 34, sx * 0.3, 16), pr, line=esc)
            shape(k, ellipse_pts(sx * 70, hy - 78, 16, 20, sx * 0.3, 12), "#F7A8C4")
        shape(k, ellipse_pts(0, hy, 120, 105, 0, 32), pr, line=esc)               # cabeça
        shape(k, [(-14, hy - 104), (14, hy - 104), (8, hy - 30), (-8, hy - 30)], br, smooth=True)   # faixa branca
        shape(k, ellipse_pts(0, hy + 40, 54, 40, 0, 20), "#5A5980", line=esc)     # focinho
        for sx in (-1, 1):
            ex, ey = sx * 46, hy - 14
            if t > 0.3:                                                            # olhos apertados (que fedor!)
                ln(k, [(ex - 18, ey - 10), (ex + 2 * sx, ey), (ex - 18, ey + 10)] if sx < 0 else
                   [(ex + 18, ey - 10), (ex - 2, ey), (ex + 18, ey + 10)], "#FFFFFF", w=LINE * 1.3)
            else:
                shape(k, ellipse_pts(ex, ey, 20, 24, 0, 16), "#FFFFFF", line=esc)
                k.dot(ex + 3, ey + 4, 9, _rgba("#111111"))
            k.shape(ellipse_pts(sx * 82, hy + 30, 16, 10, 0, 12), fill=_rgba("#FF8FB0", 0.7), line=0)
        shape(k, ellipse_pts(0, hy + 22, 18, 13, 0, 12), "#FF8FB0", line="#D8607F")   # nariz
        if t > 0.3:
            shape(k, ellipse_pts(0, hy + 66, 24, 14 + 6 * t, 0, 14), "#7A2E3E", line=esc)
        else:
            ln(k, [(-20, hy + 62), (0, hy + 70), (20, hy + 62)], "#FFFFFF", w=LINE)
        # bracinho direito sobe e tapa o nariz
        ax, ay = 110, -230
        px, py = lerp(150, 12, t), lerp(-150, hy + 24, t)
        shape(k, [(ax - 26, ay), (ax + 26, ay), (px + 22, py + 10), (px - 22, py + 10)], "#4A4970", line=esc)
        shape(k, ellipse_pts(px, py, 36, 30, 0, 16), "#4A4970", line="#9A99C8")
        for dx in (-14, 0, 14):
            k.dot(px + dx, py - 16, 5, _rgba("#F7A8C4"))
        shape(k, ellipse_pts(-110, -200, 28, 50, 0.3, 16), pr, line=esc)          # bracinho esquerdo


class Meia(_Prop):
    """Meia (Laurinha 31): meia branca com listras coloridas, de pé no chão como se tivesse dormido ali; `suja` 0→1 deixa
    a meia encardida (manchas marrons, cor mais amarelada) e solta o chulé (ondinhas verdes, fase em `onda`);
    `cor` 1 listras azuis · 2 vermelhas. Origem = calcanhar no chão."""

    def __init__(self):
        super().__init__("meia", "Meia", (520, 620), (260, 560), 300, {"suja": 0.0, "onda": 0.0, "cor": 1.0})

    def paint(self, k, P):
        s = max(0.0, min(1.0, P["suja"]))
        base = _mix("#FFFFFF", "#E8D9A6", s)
        lis = "#3C8BF0" if P["cor"] < 1.5 else "#E9545D"
        pts = [(-60, -300), (40, -300), (40, -110), (150, -70), (170, -30), (150, 0), (-50, 0), (-70, -40)]
        shape(k, pts, base, line=dark(base))
        for y in (-280, -250):
            shape(k, [(-62, y), (42, y), (42, y + 16), (-62, y + 16)], lis, smooth=False)
        ponta = _mix(lis, "#8A6A3A", s * 0.6)
        shape(k, [(110, -84), (150, -70), (170, -30), (150, 0), (104, 0)], ponta, line=dark(ponta))
        shape(k, [(-50, 0), (-70, -40), (-66, -60), (-20, -60), (-14, 0)], ponta, line=dark(ponta))
        if s > 0.05:
            for (mx, my, r) in ((-20, -170, 24), (60, -60, 30), (10, -230, 14), (100, -30, 18)):
                k.shape(ellipse_pts(mx, my, r, r * 0.7, 0.4, 14), fill=_rgba("#9A7A44", 0.55 * s), line=0)
        _cheiro(k, s, P["onda"], -10, -320, 3, larg=60)


def _mix(a: str, b: str, t: float) -> str:
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(round(x + (y - x) * t)):02X}" for x, y in zip(ca, cb))


class Roseira(_Prop):
    """Roseira num vasinho (Laurinha 31): três rosas vermelhas em caules com folhas; `murcha` 0→1 MURCHA tudo — os caules
    tombam, as rosas pendem, a cor apaga e pétalas caem. Origem = base do vaso."""

    def __init__(self):
        super().__init__("roseira", "Roseira", (1000, 820), (500, 760), 460, {"murcha": 0.0})

    def paint(self, k, P):
        m = max(0.0, min(1.0, P["murcha"]))
        shape(k, [(-110, -150), (110, -150), (86, 0), (-86, 0)], "#E07A4A", line="#A84E2A", smooth=False)
        shape(k, [(-122, -170), (122, -170), (122, -140), (-122, -140)], "#F0925F", line="#A84E2A", smooth=False)
        folha = _mix("#3FAF4A", "#9A8A3A", m)
        rosa = _mix("#E9384D", "#8A4A5A", m)
        for j, (dx, h, lado) in enumerate(((-60, 300, -1), (0, 380, 0), (60, 300, 1))):
            dobra = m * (1.2 if lado else 1.0) * (lado or 1)
            pts = []
            for i in range(10):
                v = i / 9
                ang = dobra * v * v * 1.3
                pts.append((dx + math.sin(ang) * h * v * 0.9, -170 - math.cos(ang) * h * v))
            ln(k, pts, "#2E8B3E", w=LINE * 2.2)
            fx, fy = pts[4]
            shape(k, ellipse_pts(fx + 30 * (lado or 1), fy, 34, 16, 0.5 * (lado or 1) + m, 14), folha, line=dark(folha))
            tx, ty = pts[-1]
            k.c.save()
            k.c.rotate(math.degrees(dobra * 1.1), tx, ty)
            shape(k, ellipse_pts(tx, ty - 30 * (1 - m * 0.4), 52, 46 * (1 - 0.3 * m), 0, 24), rosa, line=dark(rosa))
            ln(k, [(tx - 26, ty - 34), (tx, ty - 50), (tx + 22, ty - 30), (tx, ty - 16)], dark(rosa), w=LINE)
            k.c.restore()
        if m > 0.4:                                                                  # pétalas caindo
            for j, (px, py) in enumerate(((-160, -60), (150, -100), (-40, -30), (110, -20))):
                shape(k, ellipse_pts(px, py + 40 * (m - 0.4), 16, 9, 0.6 * j, 10), rosa, line=dark(rosa))


PROPS.update({"bota": Bota, "nuvem_chule": NuvemChule, "gamba": Gamba, "meia": Meia, "roseira": Roseira})


# ─── Fofolucos 06: esconde-esconde ───
class Moita(_Prop):
    """Moita redonda e fofa (Fofolucos 06, esconderijo): bolotas de folhas verdes em dois tons; `balanca` 0→1 sacode
    (alguém mexeu lá atrás!), `onda` fase. Origem = base, no chão; ~360 de altura × 760 de largura."""

    def __init__(self):
        super().__init__("moita", "Moita", (1000, 640), (500, 600), 360, {"balanca": 0.0, "onda": 0.0})

    def paint(self, k, P):
        b = 14 * max(0.0, min(1.0, P["balanca"])) * math.sin(2 * math.pi * P["onda"] * 3)
        for (bx, by, r, c) in ((-280, -120, 130, "#2F9E52"), (280, -120, 130, "#2F9E52"), (-150, -220, 160, "#36B25C"),
                               (150, -220, 160, "#36B25C"), (0, -250, 180, "#3DC266"), (-200, -90, 120, "#36B25C"),
                               (200, -90, 120, "#36B25C"), (0, -110, 170, "#3DC266")):
            shape(k, ellipse_pts(bx + b * (1 if bx >= 0 else -1), by, r, r * 0.82, 0, 28), c)
        for (bx, by) in ((-160, -280), (90, -320), (220, -200), (-60, -170)):
            shape(k, ellipse_pts(bx + b, by, 36, 20, -0.4, 14), "#6EDB8E", alpha=0.7)


class Muro(_Prop):
    """Murinho de tijolos (Fofolucos 06, esconderijo): tijolinhos em tons de pêssego com rejunte claro e beiral em cima;
    ~1000 de largura × 330 de altura. Origem = meio da base."""

    def __init__(self):
        super().__init__("muro", "Muro", (1300, 560), (650, 500), 330, {})

    def paint(self, k, P):
        W2, H = 500.0, 330.0
        shape(k, [(-W2, 0), (W2, 0), (W2, -H), (-W2, -H)], "#F3D1B8", smooth=False)
        cores = ("#F2A07B", "#EE9268", "#F5B08E")
        tw, th = 100.0, 50.0
        for r in range(int(H // th)):
            y1 = -r * th - 6
            off = 0 if r % 2 == 0 else tw / 2
            x = -W2 - off
            j = 0
            while x < W2:
                x0, x1 = max(-W2 + 4, x + 5), min(W2 - 4, x + tw - 5)
                if x1 - x0 > 10:
                    shape(k, [(x0, y1), (x1, y1), (x1, y1 - th + 10), (x0, y1 - th + 10)], cores[(r + j) % 3], smooth=False)
                x += tw
                j += 1
        shape(k, [(-W2 - 20, -H - 4), (W2 + 20, -H - 4), (W2 + 20, -H - 34), (-W2 - 20, -H - 34)], "#E0E6F2", smooth=False)


class Canteiro(_Prop):
    """Canteiro de flores (Fofolucos 06): caixinha de terra com muitas flores coloridas (rosa, amarelas, brancas, lilás)
    de alturas diferentes; `vento` fase do balanço. ~900 de largura, flores até ~300. Origem = meio da base."""

    def __init__(self):
        super().__init__("canteiro", "Canteiro de flores", (1200, 620), (600, 560), 320, {"vento": 0.0})

    def paint(self, k, P):
        cores = ("#FF6AB2", "#FFD23F", "#FFFFFF", "#B98CFF", "#FF8A5C")
        for j in range(15):
            x = -420 + j * 60
            h = 180 + 90 * ((j * 37) % 5) / 4
            a = 0.08 * math.sin(2 * math.pi * (P["vento"] + j * 0.13))
            tx, ty = x + math.sin(a) * h, -90 - math.cos(a) * h
            ln(k, [(x, -90), ((x + tx) / 2, (ty - 90) / 2), (tx, ty)], "#2E9E4A", w=LINE * 1.6)
            shape(k, ellipse_pts((x + tx) / 2 + 16, (ty - 90) / 2 + 10, 22, 10, 0.5, 12), "#3DC266")
            c = cores[(j * 3) % 5]
            for p in range(6):
                ang = 2 * math.pi * p / 6
                shape(k, ellipse_pts(tx + 26 * math.cos(ang), ty + 26 * math.sin(ang), 20, 16, ang, 12), c)
            shape(k, ellipse_pts(tx, ty, 16, 16, 0, 12), "#FFB23F" if c != "#FFD23F" else "#FF8A1F")
        shape(k, [(-460, -100), (460, -100), (440, 0), (-440, 0)], "#8A5A3A", smooth=False)
        shape(k, [(-470, -110), (470, -110), (470, -88), (-470, -88)], "#A8714A", smooth=False)


class Abobora(_Prop):
    """Abóbora laranja (Fofolucos 06, o esconderijo do Zuzu): gomos arredondados, cabinho verde com folhinha;
    `tam` escala, `tom` 0 laranja · 1 laranja-avermelhado · 2 amarelo-alaranjado. Origem = base."""

    def __init__(self):
        super().__init__("abobora", "Abóbora", (560, 460), (280, 400), 220, {"tam": 1.0, "tom": 0.0})

    def paint(self, k, P):
        s = max(0.3, P["tam"])
        cor = ("#FF9A2E", "#F57A28", "#FFB84A")[int(round(max(0, min(2, P["tom"]))))]
        k.c.save()
        k.c.scale(s, s)
        for (bx, r) in ((-110, 90), (110, 90), (-55, 110), (55, 110), (0, 118)):
            shape(k, ellipse_pts(bx, -110, r, 108, 0, 28), cor if abs(bx) != 55 else _mix(cor, "#FFFFFF", 0.08))
        shape(k, [(-12, -212), (12, -212), (20, -262), (4, -268)], "#3E8E3A", smooth=False)
        shape(k, ellipse_pts(40, -236, 36, 16, -0.4, 14), "#4FB84A")
        shape(k, ellipse_pts(-70, -170, 26, 14, -0.5, 12), "#FFFFFF", alpha=0.35)
        k.c.restore()


PROPS.update({"moita": Moita, "muro": Muro, "canteiro": Canteiro, "abobora": Abobora})


# ─── Fofolucos 07: festa surpresa ───
class Balao(_Prop):
    """Balão de festa (Fofolucos 07) com fitinha: `cor` 0 rosa · 1 azul · 2 amarelo · 3 lilás · 4 verde; `enche` 0→1 cresce
    (o Teco enchendo); `estoura` 0→1 = PLOC (estrelinha de pedaços); `balanco` fase. Origem = ponta da fitinha (embaixo)."""
    CORES = ("#FF6AB2", "#3AA6FF", "#FFD23F", "#B98CFF", "#46D677")

    def __init__(self):
        super().__init__("balao", "Balão", (420, 760), (210, 700), 520, {"cor": 0.0, "enche": 1.0, "estoura": 0.0, "balanco": 0.0})

    def paint(self, k, P):
        cor = self.CORES[int(round(max(0, min(4, P["cor"]))))]
        e = max(0.0, min(1.0, P["enche"]))
        est = max(0.0, min(1.0, P["estoura"]))
        b = 0.08 * math.sin(2 * math.pi * P["balanco"])
        cy = -330 - 80 * e
        ln(k, [(0, 0), (14 * math.sin(b * 5), -120), (-8, -220), (0, cy + 140 * (0.4 + 0.6 * e))], "#8A6A4A", w=LINE * 0.9)
        if est < 0.05:
            rx, ry = 40 + 85 * e, 50 + 105 * e
            k.c.save()
            k.c.rotate(math.degrees(b), 0, cy)
            shape(k, ellipse_pts(0, cy, rx, ry, 0, 36), cor)
            shape(k, [(-12, cy + ry - 2), (12, cy + ry - 2), (0, cy + ry + 18)], cor, smooth=False)
            shape(k, ellipse_pts(-rx * 0.38, cy - ry * 0.42, rx * 0.18, ry * 0.12, -0.6, 14), "#FFFFFF", alpha=0.7)
            k.c.restore()
        else:                                                    # PLOC: pedacinhos voando + estrelinha
            for j in range(8):
                a_ = 2 * math.pi * j / 8
                d = 60 + 170 * est
                x, y = math.cos(a_) * d, cy + math.sin(a_) * d
                shape(k, ellipse_pts(x, y, 22 * (1 - est * 0.5), 10, a_, 10), cor, alpha=1 - est * 0.6)
            _estrela(k, 0, cy, 70 * (1 - est * 0.3), "#FFF3B0")


class BoloAniversario(_Prop):
    """Bolo de aniversário (Fofolucos 07): dois andares com cobertura escorrendo, granulado e VELA com chama; `vela` 1 acesa ·
    0 apagada (fumacinha subindo, fase em `fumaca`); `amassa` 0→1 = caiu no chão (achatado, cobertura espalhada).
    Origem = meio do prato."""

    def __init__(self):
        super().__init__("bolo_aniversario", "Bolo de aniversário", (720, 760), (360, 700), 470,
                         {"vela": 1.0, "fumaca": 0.0, "amassa": 0.0})

    def paint(self, k, P):
        am = max(0.0, min(1.0, P["amassa"]))
        k.c.save()
        k.c.scale(1 + 0.35 * am, 1 - 0.45 * am)
        shape(k, ellipse_pts(0, -6, 270, 34, 0, 32), "#FFFFFF")                                  # prato
        shape(k, [(-210, -20), (210, -20), (200, -180), (-200, -180)], "#F5B7D0", smooth=False)     # andar de baixo
        shape(k, [(-140, -180), (140, -180), (130, -300), (-130, -300)], "#B98CFF", smooth=False)   # andar de cima
        for (x0, x1, y, cor) in ((-210, 210, -180, "#FFFFFF"), (-140, 140, -300, "#FFF4D6")):        # cobertura escorrendo
            pts = [(x0, y - 10), (x1, y - 10)]
            for j in range(9, -1, -1):
                x = x0 + (x1 - x0) * j / 9
                pts.append((x, y + (30 if j % 2 else 12)))
            shape(k, pts, cor)
        for j, (x, y) in enumerate(((-150, -100), (-60, -60), (40, -120), (130, -70), (-90, -240), (20, -220), (90, -260))):
            shape(k, ellipse_pts(x, y, 12, 5, 0.6 * j, 8), ("#FFD23F", "#3AA6FF", "#46D677", "#FF6AB2")[j % 4])
        k.c.restore()
        if am < 0.5:
            shape(k, [(-12, -300), (12, -300), (12, -400), (-12, -400)], "#3AA6FF", smooth=False)  # vela
            for y in (-320, -350, -380):
                ln(k, [(-12, y), (12, y - 10)], "#FFFFFF", w=LINE)
            if P["vela"] > 0.5:
                shape(k, [(0, -470), (16, -430), (0, -404), (-16, -430)], "#FFB23F")
                shape(k, ellipse_pts(0, -426, 7, 14, 0, 10), "#FFF3B0")
            else:
                f = P["fumaca"]
                ln(k, [(0, -404), (10 * math.sin(f * 6), -440), (-8, -480 - 20 * (f % 1)), (6, -520)], "#C9CFE0", w=LINE * 1.4, alpha=0.8)


class Sofa(_Prop):
    """Sofá amarelo (Fofolucos 07, esconderijo da festa surpresa): encosto alto com dois almofadões, braços redondos e
    pezinhos. ~1000 de largura × 420 de altura. Origem = meio da base."""

    def __init__(self):
        super().__init__("sofa", "Sofá", (1300, 640), (650, 580), 420, {})

    def paint(self, k, P):
        am, esc = "#FFD23F", "#F2B705"
        shape(k, [(-430, -150), (430, -150), (430, -420), (-430, -420)], am, smooth=True)              # encosto
        for sx in (-1, 1):
            shape(k, [(sx * 20, -170), (sx * 400, -170), (sx * 400, -390), (sx * 20, -390)], "#FFE066", smooth=True)
        shape(k, [(-470, 0), (470, 0), (470, -190), (-470, -190)], esc, smooth=False)                   # assento até o chão
        shape(k, [(-470, 0), (470, 0), (470, -34), (-470, -34)], "#D99E00", smooth=False)               # saia (esconde os pés)
        for sx in (-1, 1):                                                                               # braços
            shape(k, ellipse_pts(sx * 470, -150, 70, 150, 0, 24), am)


PROPS.update({"balao": Balao, "bolo_aniversario": BoloAniversario, "sofa": Sofa})


def _cor4(hexcor: str, a: float = 1.0):
    return skia.Color4f(*_rgba(hexcor, a))


class Sombra(_Prop):
    """SOMBRA NA PAREDE (Fofolucos 08, "Sombra de Monstrinho!"): silhueta escura e macia (camada única, borda borrada, sem
    contorno) feita "com a mão" na luz da lanterna — o antebraço sobe da parte de baixo, como no teatro de sombras.
    `forma`: 0 dragão (chifres, asa, rabo; `boca` abre a bocarra) · 1 coelho (orelhonas; `orelha` mexe uma orelha) ·
    2 jacaré (bocão comprido com dentes; `boca` 0→1 abre) · 3 borboleta (duas mãos cruzadas; `asas` = fase da batida) ·
    4 FORMIGA GIGANTE (a sombra assustadora da virada; `anda` = fase das perninhas). `liga` 0→1 a sombra aparece (luz
    acendendo), `treme` fase do balancinho, `escuro` opacidade (0,8), `tam` escala (a sombra CRESCE). Origem = meio de baixo (o pulso)."""

    def __init__(self):
        super().__init__("sombra", "Sombra na parede", (1300, 1000), (650, 900), 820,
                         {"forma": 0.0, "boca": 0.0, "orelha": 0.0, "asas": 0.0, "anda": 0.0, "liga": 1.0, "treme": 0.0,
                          "escuro": 0.8, "tam": 1.0})

    @staticmethod
    def _oval(c, x, y, rx, ry, ang=0.0, paint=None):
        c.save()
        c.translate(x, y)
        c.rotate(math.degrees(ang))
        c.drawOval(skia.Rect(-rx, -ry, rx, ry), paint)
        c.restore()

    @staticmethod
    def _poly(c, pts, paint):
        p = skia.Path()
        p.addPoly([skia.Point(*q) for q in pts], True)
        c.drawPath(p, paint)

    @staticmethod
    def _tubo(c, p0, p1, w, paint):
        q = skia.Paint(paint)
        q.setStyle(skia.Paint.kStroke_Style)
        q.setStrokeWidth(w)
        q.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawLine(*p0, *p1, q)

    def paint(self, k, P):
        lg = max(0.0, min(1.0, P["liga"]))
        if lg < 0.02:
            return
        c = k.c
        forma = int(round(max(0, min(4, P["forma"]))))
        tr = math.sin(2 * math.pi * P["treme"])
        cor = "#2B2140"
        f = skia.Paint(AntiAlias=True, Color4f=_cor4(cor))
        buraco = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear)
        lay = skia.Paint(Alphaf=max(0.0, min(1.0, P["escuro"])) * lg, ImageFilter=skia.ImageFilters.Blur(5.0, 5.0))
        c.saveLayer(None, lay)
        c.rotate(2.0 * tr, 0, 0)
        c.scale(max(0.05, P["tam"]), max(0.05, P["tam"]))
        O, Pl, T = self._oval, self._poly, self._tubo
        if forma == 0:                                                  # DRAGÃO
            bo = max(0.0, min(1.0, P["boca"]))
            T(c, (-40, 40), (40, -330), 150, f)                                     # antebraço/pescoço
            O(c, -40, -330, 230, 150, -0.15, f)                                     # corpo
            T(c, (80, -380), (230, -560), 120, f)                                   # pescoço
            O(c, 300, -590, 125, 78, 0.1, f)                                        # cabeça
            Pl(c, [(330, -640), (520, -610), (510, -575), (330, -560)], f)          # focinho de cima
            c.save(); c.rotate(math.degrees(0.45 * bo), 330, -560)
            Pl(c, [(320, -575), (490, -555), (470, -515), (320, -520)], f)          # queixo (abre)
            c.restore()
            for dx in (250, 320):                                                   # chifres
                Pl(c, [(dx - 30, -650), (dx + 10, -650), (dx - 60, -780)], f)
            Pl(c, [(-80, -440), (-330, -800), (-250, -640), (-170, -780), (-120, -630), (-20, -800), (40, -450)], f)  # asa
            Pl(c, [(-230, -360), (-500, -150), (-540, -190), (-460, -140), (-250, -260)], f)   # rabo (cabe no quadro do nível)
            Pl(c, [(-540, -190), (-580, -110), (-480, -150)], f)
            for x in (-160, 60):                                                    # perninhas
                T(c, (x, -230), (x + 20, -140), 70, f)
            O(c, 300, -615, 16, 16, 0, buraco)                                      # olho (furo de luz)
        elif forma == 1:                                                # COELHO
            ore = 0.35 * math.sin(2 * math.pi * P["orelha"])
            T(c, (0, 60), (0, -220), 170, f)
            O(c, 0, -320, 170, 150, 0, f)
            O(c, 130, -280, 80, 60, 0.2, f)                                         # focinho
            c.save(); c.rotate(math.degrees(-0.12), -50, -430)
            O(c, -60, -620, 52, 190, 0, f)
            c.restore()
            c.save(); c.rotate(math.degrees(0.15 + ore), 50, -430)
            O(c, 60, -620, 52, 190, 0, f)
            c.restore()
            O(c, 60, -360, 18, 22, 0, buraco)
        elif forma == 2:                                                # JACARÉ
            bo = max(0.0, min(1.0, P["boca"]))
            T(c, (-420, 60), (-200, -360), 170, f)
            yu = lambda x: -360 - 40 * (x + 240) / 680                              # beira de baixo do bocão de cima
            Pl(c, [(-260, -470), (420, -440), (440, yu(440)), (-240, yu(-240))], f)   # bocão de cima
            O(c, -110, -480, 60, 50, 0, f)                                          # olhão
            for j in range(9):                                                      # dentes de cima
                x = -160 + j * 62
                Pl(c, [(x, yu(x) - 2), (x + 36, yu(x + 36) - 2), (x + 18, yu(x + 18) + 38)], f)
            c.save(); c.rotate(math.degrees(0.42 * bo), -220, -380)
            Pl(c, [(-260, yu(-260) - 6), (400, yu(400) - 6), (410, yu(410) + 44), (-250, -280)], f)   # bocão de baixo
            for j in range(9):
                x = -150 + j * 62
                Pl(c, [(x, yu(x) + 6), (x + 36, yu(x + 36) + 6), (x + 18, yu(x + 18) - 34)], f)
            c.restore()
            O(c, -100, -488, 18, 18, 0, buraco)
        elif forma == 3:                                                # BORBOLETA (mãos cruzadas)
            ab = 0.3 + 0.7 * abs(math.cos(math.pi * P["asas"]))
            T(c, (-200, 60), (0, -380), 110, f)
            T(c, (200, 60), (0, -380), 110, f)
            O(c, 0, -420, 30, 170, 0, f)                                            # corpinho
            for sx in (-1, 1):
                O(c, sx * 190 * ab, -520, 190 * ab, 140, sx * 0.25, f)               # asas de cima
                O(c, sx * 130 * ab, -330, 120 * ab, 100, -sx * 0.3, f)               # asas de baixo
                T(c, (sx * 10, -580), (sx * 70, -720), 22, f)                        # anteninhas
                O(c, sx * 78, -728, 22, 22, 0, f)
                O(c, sx * 190 * ab, -530, 34 * ab, 30, 0, buraco)                    # furinho nas asas
        else:                                                           # FORMIGA GIGANTE (sombra da formiguinha)
            ph = 2 * math.pi * P["anda"]
            O(c, -230, -330, 200, 150, -0.2, f)                                     # bundão
            O(c, 40, -330, 95, 70, 0, f)                                            # tórax
            O(c, 260, -370, 120, 110, 0, f)                                         # cabeção
            for j, x in enumerate((-30, 50, 130)):                                  # 6 perninhas (andando)
                for sd in (0, 1):
                    d = 40 * math.sin(ph + j * 2.1 + sd * math.pi)
                    joelho = (x + (-60 if sd else 60) + d, -200)
                    T(c, (x, -300), joelho, 36, f)
                    T(c, joelho, (joelho[0] + (-30 if sd else 40) + d, -40 - max(0.0, 30 * math.cos(ph + j * 2.1 + sd * math.pi))), 30, f)
            for sd in (0, 1):                                                       # antenas
                a0 = (300 + sd * 40, -460)
                a1 = (360 + sd * 80, -640 + sd * 30)
                T(c, a0, a1, 28, f)
                T(c, a1, (460 + sd * 90, -680 + sd * 40), 26, f)
            Pl(c, [(360, -320), (450, -300), (380, -270)], f)                       # pinça
            O(c, 300, -400, 26, 26, 0, buraco)
        c.restore()


class Formiga(_Prop):
    """A FORMIGUINHA da virada da Fofolucos 08 ("era uma formiguinha na frente do lanternão!"): fofinha, vermelho-tijolo,
    chapada sem contorno, olhões, bochechinha rosa, anteninhas com bolinha e 6 perninhas. `aceno` 0→1 acena com a
    perninha da frente, `anda` fase das perninhas, `pulo` 0→1, `lado` 1 olha p/ direita · −1 p/ esquerda, `susto` 0→1
    (olhão, boca em O). Origem = entre os pezinhos."""

    def __init__(self):
        super().__init__("formiga", "Formiguinha", (600, 600), (300, 560), 260,
                         {"aceno": 0.0, "anda": 0.0, "pulo": 0.0, "lado": 1.0, "susto": 0.0})

    def paint(self, k, P):
        c01 = lambda v: max(0.0, min(1.0, v))
        sx = 1.0 if P["lado"] >= 0 else -1.0
        ac, su = c01(P["aceno"]), c01(P["susto"])
        ph = 2 * math.pi * P["anda"]
        y0 = -120 * math.sin(math.pi * c01(P["pulo"]))
        CO, CO2, CO3 = "#D2462E", "#A8301C", "#FF7A5C"

        def X(x, y):
            return (x * sx, y + y0)

        def ov(x, y, rx, ry, cor, a=0.0, al=1.0):
            q = X(x, y)
            shape(k, ellipse_pts(q[0], q[1], rx, ry, a * sx, 24), cor, alpha=al)

        for j, x in enumerate((-40, 0, 40)):                                       # perninhas
            for sd in (-1, 1):
                if j == 2 and sd > 0 and ac > 0.05:
                    continue
                d = 10 * math.sin(ph + j * 2.1 + (sd > 0) * math.pi)
                _capsula(k, X(x, -70), X(x + sd * 16 + d, -2), 7, CO2, CO2)
        ov(-95, -88, 62, 50, CO2)                                                    # bumbum
        ov(-90, -96, 52, 40, CO)
        ov(-100, -112, 16, 10, CO3, al=0.8)
        ov(0, -86, 34, 30, CO)                                                       # tórax
        if ac > 0.05:                                                                # acena com a perninha da frente
            w = math.sin(2 * math.pi * 3 * ac)
            _capsula(k, X(30, -96), X(78 + 10 * w, -170 - 20 * ac), 8, CO, CO)
            ov(80 + 10 * w, -176 - 20 * ac, 13, 13, CO)
        ov(78, -150, 66, 60, CO)                                                     # cabeção
        for sd in (-1, 1):                                                           # anteninhas
            a0, a1 = X(62 + sd * 22, -200), X(70 + sd * 46, -268)
            _capsula(k, a0, a1, 5, CO2, CO2)
            shape(k, ellipse_pts(a1[0], a1[1], 13, 13, 0, 16), CO2)
        r = 20 + 6 * su
        for ex in (62, 112):                                                         # olhões
            ov(ex, -160, r, r * 1.1, "#FFFFFF")
            ov(ex + 4, -156 + 2 * su, 11 - 3 * su, 12 - 3 * su, "#2A1630")
            ov(ex + 8, -162, 4, 4, "#FFFFFF")
        ov(46, -126, 13, 8, "#FF8FB8", al=0.85)                                      # bochechas
        ov(128, -126, 11, 7, "#FF8FB8", al=0.85)
        if su > 0.5:
            ov(88, -116, 11, 14, "#5A1020")
        else:
            q0, q1, q2 = X(72, -122), X(88, -110), X(104, -122)
            ln(k, [q0, q1, q2], "#5A1020", w=LINE * 0.9)


PROPS.update({"sombra": Sombra, "formiga": Formiga})


class BandejaBrigadeiro(_Prop):
    """Bandeja de docinhos da festa da vovó (33 Brigadeiro): bandeja prateada com forminhas e BRIGADEIROS com granulado
    colorido. `quantos` 0–12 docinhos na bandeja (12 = cheia; 0 = VAZIA, só as forminhas), `brilho` 0→1 estrelinhas
    (parece vir do céu!), `treme` fase (a bandeja balança). Origem = meio de baixo da bandeja."""

    def __init__(self):
        super().__init__("bandeja_brigadeiro", "Bandeja de brigadeiro", (900, 500), (450, 440), 260,
                         {"quantos": 12.0, "brilho": 0.0, "treme": 0.0})

    def paint(self, k, P):
        rot_ = 0.04 * math.sin(2 * math.pi * P["treme"])
        k.c.save()
        k.c.rotate(math.degrees(rot_), 0, -20)
        shape(k, ellipse_pts(0, -22, 330, 70, 0, 48), "#C9D3DC", line="#8A97A3")              # bandeja
        shape(k, ellipse_pts(0, -34, 290, 52, 0, 48), "#E9EEF2", line="#B7C2CC")
        n = int(round(max(0, min(12, P["quantos"]))))
        pos = [(-210 + 84 * (j % 6), -58 + 34 * (j // 6) - (0 if j % 6 in (0, 5) else 6)) for j in range(12)]
        pos = sorted(pos, key=lambda p_: p_[1])
        cores = ("#FFE14D", "#FF6FB1", "#7FE3FF", "#FFFFFF")
        for j, (x, y) in enumerate(pos):
            shape(k, ellipse_pts(x, y + 14, 36, 14, 0, 18), "#8A5A36", line="#5E3A1E")          # forminha
            if j < n:
                shape(k, ellipse_pts(x, y - 8, 30, 28, 0, 24), "#6B3A1E", line="#3E2010")
                for i in range(6):
                    a_ = i * 2.39 + j
                    rr = 18 * math.sqrt((i + 0.5) / 6)
                    px, py = x + rr * math.cos(a_), y - 10 + rr * math.sin(a_) * 0.9
                    ln(k, [(px - 4, py), (px + 4, py + 1)], cores[(i + j) % 4], w=LINE * 0.9)
        k.c.restore()
        b = max(0.0, min(1.0, P["brilho"]))
        if b > 0.05:
            for x, y, r in ((-250, -150, 26), (40, -190, 32), (270, -140, 22)):
                _estrela(k, x, y, r * b, "#FFF3B0")


class Pegadas(_Prop):
    """Trilha de PEGADAS DE CHOCOLATE no chão (33 Brigadeiro): pezinhos marrons alternados (esquerdo/direito) indo
    para a direita; `n` 0–7 quantas aparecem (a trilha "acende" uma por uma), `lado` 1 → para a direita, −1 ← esquerda,
    `brilho` 0→1 contorno amarelo de destaque (a lupa achou!). Origem = primeira pegada."""

    def __init__(self):
        super().__init__("pegadas", "Pegadas de chocolate", (1300, 400), (650, 300), 80, {"n": 7.0, "lado": 1.0, "brilho": 0.0})

    def paint(self, k, P):
        sx = 1.0 if P["lado"] >= 0 else -1.0
        n = max(0.0, min(7.0, P["n"]))
        b = max(0.0, min(1.0, P["brilho"]))
        for j in range(7):
            if j >= n:
                break
            a = min(1.0, n - j)
            x, y = sx * (-540 + j * 170), (-18 if j % 2 else 18)
            if b > 0.05:
                shape(k, ellipse_pts(x, y, 60, 30, 0, 24), "#FFE14D", line=None, alpha=0.6 * b)
            shape(k, ellipse_pts(x, y, 40, 17, 0, 20), "#6B3A1E", line=None, alpha=0.9 * a)                 # sola
            for i, (dx, dy, r) in enumerate(((46, -14, 8), (50, -2, 7), (48, 10, 6.5), (42, 19, 5.5))):     # dedinhos
                shape(k, ellipse_pts(x + sx * dx, y + dy, r, r * 0.85, 0, 10), "#6B3A1E", line=None, alpha=0.9 * a)


PROPS.update({"bandeja_brigadeiro": BandejaBrigadeiro, "pegadas": Pegadas})


class DenteMole(_Prop):
    """O DENTE MOLE do Nhoque (Fofolucos 09) em tamanho grande, com carinha (como um personagem): dentão de leite branco
    com brilho, na gengiva rosa. `balanca` = fase do balanço (pra lá e pra cá), `forca` 0→1 o quanto balança, `cai` 0→1 solta
    da gengiva e cai girando, `sorri` 0→1 (boquinha feliz; 0 = carinha de "ai!"), `susto` olhinhos arregalados,
    `gengiva` 1 mostra a gengiva, `brilho` estrelinha. Origem = meio de baixo da gengiva."""

    def __init__(self):
        super().__init__("dente", "Dente mole", (700, 820), (350, 760), 480,
                         {"balanca": 0.0, "forca": 1.0, "cai": 0.0, "sorri": 1.0, "susto": 0.0, "gengiva": 1.0, "brilho": 0.0})

    def paint(self, k, P):
        c01 = lambda v: max(0.0, min(1.0, v))
        fo, cai, so, su = c01(P["forca"]), c01(P["cai"]), c01(P["sorri"]), c01(P["susto"])
        ang = 0.22 * fo * math.sin(2 * math.pi * P["balanca"]) * (1 - cai) + 1.6 * cai
        dy = 300 * cai * cai
        if P["gengiva"] > 0.5:                                         # gengiva rosa (fica no lugar)
            shape(k, ellipse_pts(0, -40, 250, 70, 0, 36), "#FF8FA8")
            shape(k, ellipse_pts(0, -60, 210, 40, 0, 30), "#FFB3C4")
        k.c.save()
        k.c.translate(0, -60 + dy)
        k.c.rotate(math.degrees(ang))
        pts = [(-130, 0), (-150, -120), (-140, -300), (-90, -360), (0, -372), (90, -360), (140, -300), (150, -120), (130, 0),
               (60, 30), (0, 10), (-60, 30)]
        shape(k, pts, "#FFFFFF", line="#C9D6E0")                       # o dentão
        shape(k, [(-120, -40), (-128, -120), (-118, -280), (-96, -320), (-90, -300), (-104, -120)], "#E9F0F6", line=None)
        shape(k, ellipse_pts(70, -300, 26, 14, -0.6, 14), "#FFFFFF", line=None)
        r = 22 + 8 * su                                                 # carinha
        for ex in (-50, 50):
            shape(k, ellipse_pts(ex, -200, r * 0.8, r, 0, 18), "#2A1630")
            shape(k, ellipse_pts(ex + 6, -208, 7, 7, 0, 10), "#FFFFFF")
        for ex in (-85, 85):
            shape(k, ellipse_pts(ex, -150, 20, 12, 0, 14), "#FF9AB5", alpha=0.85)
        if su > 0.5:
            shape(k, ellipse_pts(0, -128, 18, 22, 0, 16), "#5A1020")
        elif so > 0.5:
            shape(k, [(-34, -140), (34, -140), (24, -112), (0, -104), (-24, -112)], "#5A1020", smooth=True)
        else:
            ln(k, [(-30, -120), (0, -134), (30, -120)], "#5A1020", w=LINE * 1.1)     # "ai!"
        k.c.restore()
        if fo > 0.3 and cai < 0.05:                                     # risquinhos de movimento
            for sd in (-1, 1):
                for j in range(2):
                    x = sd * (190 + j * 30)
                    ln(k, [(x, -300 + j * 40), (x + sd * 10, -240 + j * 40)], "#8A97A3", w=LINE * 0.8)
        b = c01(P["brilho"])
        if b > 0.05:
            _estrela(k, 150, -380, 46 * b, "#FFF3B0")


class Maca(_Prop):
    """MAÇÃ do lanche (Fofolucos 09): vermelha com folhinha e brilho. `mordida` 0→1 a mordidona (NHAC) do lado direito,
    `dente` 0→1 o dentinho grudado na mordida (a virada), `brilho` estrelinha, `rola` fase (balancinho). Origem = base."""

    def __init__(self):
        super().__init__("maca", "Maçã", (600, 640), (300, 600), 300, {"mordida": 0.0, "dente": 0.0, "brilho": 0.0, "rola": 0.0})

    def paint(self, k, P):
        c01 = lambda v: max(0.0, min(1.0, v))
        mo, de = c01(P["mordida"]), c01(P["dente"])
        k.c.save()
        k.c.rotate(4 * math.sin(2 * math.pi * P["rola"]), 0, -130)
        pts = [(math.cos(t) * 150 * (1 + 0.06 * math.cos(2 * t)), -150 + math.sin(t) * 140 - (18 if math.sin(t) < -0.85 else 0))
               for t in [i * 2 * math.pi / 40 for i in range(40)]]
        inteira = list(pts)
        if mo > 0.05:                                                   # mordida: arco de dentes no lado direito
            cx, cy, rr = 150, -170, 95 * mo
            pts = [q for q in pts if math.hypot(q[0] - cx, q[1] - cy) > rr]
        shape(k, pts, "#E9433F", line="#A82A26")
        if mo > 0.05:
            cx, cy, rr = 150, -170, 95 * mo
            k.c.save()                                                  # miolo recortado pelo formato da maçã inteira
            pth = skia.Path()
            pth.addPoly([skia.Point(*q) for q in inteira], True)
            k.c.clipPath(pth, doAntiAlias=True)
            shape(k, ellipse_pts(cx - rr * 0.1, cy, rr * 0.9, rr, 0, 24), "#F7D98B", line=None)   # miolo (mais escuro: o dente branco aparece)
            k.c.restore()
            if de > 0.05:                                               # o dentinho grudado! (grande o bastante para ver)
                q = (cx - rr * 0.5, cy)
                g = 1.7 * de
                dente = [(q[0] - 16 * g, q[1] + 22 * g), (q[0] - 18 * g, q[1] - 14 * g), (q[0], q[1] - 26 * g),
                         (q[0] + 18 * g, q[1] - 14 * g), (q[0] + 16 * g, q[1] + 22 * g)]
                shape(k, [(x + 5, y + 5) for x, y in dente], "#9FB3C8", line=None)          # sombrinha (sem contorno no canal)
                shape(k, dente, "#FFFFFF", line="#C9D6E0")
                _estrela(k, q[0] + 46, q[1] - 56, 30 * de, "#FFF3B0")
        shape(k, ellipse_pts(-70, -220, 30, 16, -0.5, 14), "#FF8A84", line=None, alpha=0.8)    # brilho
        k.c.restore()
        _capsula(k, (0, -270), (8, -320), 8, "#7A4A22", "#5E3014")      # cabinho
        shape(k, [(10, -300), (70, -340), (110, -318), (60, -290)], "#46D677", line="#2F9E3A")   # folhinha
        b = c01(P["brilho"])
        if b > 0.05:
            _estrela(k, -140, -300, 34 * b, "#FFF3B0")


PROPS.update({"dente": DenteMole, "maca": Maca})


class Panelao(_Prop):
    """PANELÃO de pipoca do vovô Ciço (Laurinha 34 "Pula Pipoca!"): panela grande de alumínio com alças, TAMPA e foguinho
    embaixo. `tampa` 0 fechada → 1 levantada (o vovô olha dentro), `ploc` fase das pipocas que pulam pra fora (0 = nenhuma),
    `cheio` 0→1 pipoca aparecendo na boca da panela, `fogo` 1 chamas embaixo (fase em `chama`), `treme` fase do tremor
    (o milho esquentando). `queimada` 0→1 (Laurinha 42, o papai queima a pipoca): as pipocas ficam pretinhas e sai
    fumaça cinza-escura da boca da panela (fase em `fumaca`). Origem = meio de baixo (o fogareiro)."""

    def __init__(self):
        super().__init__("panelao", "Panelão de pipoca", (1000, 900), (500, 840), 420,
                         {"tampa": 0.0, "ploc": 0.0, "cheio": 0.0, "fogo": 1.0, "chama": 0.0, "treme": 0.0,
                          "queimada": 0.0, "fumaca": 0.0})

    def paint(self, k, P):
        c01 = lambda v: max(0.0, min(1.0, v))
        tm = 6 * math.sin(2 * math.pi * P["treme"] * 3)
        if P["fogo"] > 0.5:                                             # fogareiro + chamas
            box(k, -170, -60, 170, 0, "#6B6B78", line="#3E3E48", r=10)
            ph = 2 * math.pi * P["chama"]
            for j, x in enumerate((-90, -30, 30, 90)):
                h = 70 + 18 * math.sin(ph * 3 + j * 1.7)
                shape(k, [(x - 26, -60), (x, -60 - h), (x + 26, -60)], "#FF8A1F", line="#E0561A")
                shape(k, [(x - 13, -60), (x, -60 - h * 0.55), (x + 13, -60)], "#FFD23F", line=None)
        k.c.save()
        k.c.translate(tm, 0)
        for sd in (-1, 1):                                              # alças
            _capsula(k, (sd * 230, -230), (sd * 280, -230), 18, "#9AA6B2", "#5E6A76")
        shape(k, [(-220, -300), (220, -300), (200, -70), (-200, -70)], "#C9D3DC", line="#6E7A86", smooth=False)   # corpo
        shape(k, [(-200, -290), (-150, -290), (-140, -80), (-180, -80)], "#E9EEF2", line=None, smooth=False)        # brilho
        ch = c01(P["cheio"])
        if ch > 0.02:                                                   # pipoca aparecendo na boca
            for j in range(9):
                x = -180 + j * 45
                _pipoca(k, x, -300 - 18 * ch - (j % 2) * 14 * ch, 26 + 6 * (j % 3), j, queimada=c01(P["queimada"]))
        ta = c01(P["tampa"])
        ang, dy = -0.5 * ta, -160 * ta
        k.c.save()
        k.c.translate(-200 * ta, dy)
        k.c.rotate(math.degrees(ang), 220, -300)
        shape(k, ellipse_pts(0, -306, 232, 30, 0, 32), "#B7C2CC", line="#6E7A86")   # tampa
        shape(k, ellipse_pts(0, -340, 40, 18, 0, 18), "#3E3E48", line="#22222A")    # pegador
        k.c.restore()
        k.c.restore()
        f = P["ploc"]
        if f > 0.01:                                                    # pipocas pulando pra fora (em arcos)
            for j in range(6):
                u = (f * 1.3 + j / 6) % 1.0
                sx = (-1 if j % 2 else 1) * (60 + 40 * j)
                x = sx * u
                y = -330 - 380 * math.sin(math.pi * u) + 80 * u
                _pipoca(k, x, y, 30, j, queimada=c01(P["queimada"]))
        q = c01(P["queimada"])
        if q > 0.02:                                                    # fumaça da pipoca queimada (cinza-escura, subindo)
            for j in range(4):
                fase = (P["fumaca"] + j / 4) % 1.0
                x = -110 + j * 75 + 40 * math.sin(fase * 6 + j)
                y = -360 - 420 * fase
                shape(k, ellipse_pts(x, y, 55 + 60 * fase, 45 + 45 * fase, 0, 18), "#5A5560", line=None,
                      alpha=0.75 * q * (1 - fase))


def _pipoca(k, x, y, r, semente=0, miolo=True, queimada=0.0):
    """uma pipoca estourada: nuvenzinha branca-creme de 4 bolinhas com o miolo amarelinho (sem miolo quando tem carinha)."""
    for i, (dx, dy, rr) in enumerate(((-0.45, 0.1, 0.62), (0.45, 0.05, 0.6), (0.0, -0.45, 0.66), (0.0, 0.35, 0.58))):
        a = (semente * 1.3) % 6.28
        rx = dx * math.cos(a) - dy * math.sin(a)
        ry = dx * math.sin(a) + dy * math.cos(a)
        cor, lin = ("#FFF8E1", "#D9C49A") if queimada < 0.5 else ("#4A3A30", "#2A201A")
        shape(k, ellipse_pts(x + rx * r, y + ry * r, rr * r, rr * r, 0, 14), cor, line=lin)
    if miolo and queimada < 0.5:
        shape(k, ellipse_pts(x + 0.1 * r, y + 0.1 * r, 0.25 * r, 0.2 * r, 0, 10), "#FFD86B", line=None)


class Pipoca(_Prop):
    """Uma PIPOCA grande (closes, e a que pula no bigodão do vovô): `tam` escala, `gira` volta em torno de si,
    `pulo` 0→1 arco para cima, `cara` 1 com olhinhos e sorriso. Origem = embaixo da pipoca."""

    def __init__(self):
        super().__init__("pipoca", "Pipoca", (400, 500), (200, 440), 120, {"tam": 1.0, "gira": 0.0, "pulo": 0.0, "cara": 0.0})

    def paint(self, k, P):
        t = max(0.05, P["tam"])
        y = -60 * t - 200 * math.sin(math.pi * max(0.0, min(1.0, P["pulo"])))
        k.c.save()
        k.c.translate(0, y)
        k.c.rotate(360 * P["gira"])
        _pipoca(k, 0, 0, 60 * t, 1, miolo=P["cara"] <= 0.5)
        if P["cara"] > 0.5:
            for ex in (-18, 18):
                shape(k, ellipse_pts(ex * t, -6 * t, 6 * t, 8 * t, 0, 10), "#2A1630", line=None)
            ln(k, [(-12 * t, 10 * t), (0, 18 * t), (12 * t, 10 * t)], "#5A1020", w=LINE * 0.8)
        k.c.restore()


class Fogueira(_Prop):
    """FOGUEIRA de São João: lenha cruzada e chamas que dançam (`chama` = fase), faisquinhas. Origem = base."""

    def __init__(self):
        super().__init__("fogueira", "Fogueira", (700, 800), (350, 740), 420, {"chama": 0.0})

    def paint(self, k, P):
        ph = 2 * math.pi * P["chama"]
        for a in (-0.35, 0.35, 0.0):                                    # lenha
            k.c.save()
            k.c.rotate(math.degrees(a), 0, -40)
            box(k, -170, -70, 170, -20, "#8A5A2B", line="#5E3A1E", r=18)
            k.c.restore()
        for j, (x, h, w) in enumerate(((-80, 230, 70), (0, 330, 90), (80, 250, 70))):
            hh = h + 30 * math.sin(ph * 2 + j * 1.9)
            shape(k, [(x - w, -60), (x - w * 0.5, -60 - hh * 0.6), (x, -60 - hh), (x + w * 0.5, -60 - hh * 0.6), (x + w, -60)], "#FF5C1F", line="#D9381A")
            shape(k, [(x - w * 0.55, -60), (x, -60 - hh * 0.62), (x + w * 0.55, -60)], "#FFB21F", line=None)
            shape(k, [(x - w * 0.25, -60), (x, -60 - hh * 0.32), (x + w * 0.25, -60)], "#FFF06B", line=None)
        for j in range(5):                                              # faíscas
            u = (P["chama"] * 1.5 + j / 5) % 1.0
            x = (j - 2) * 50 + 20 * math.sin(ph + j)
            shape(k, ellipse_pts(x, -380 - 260 * u, 8 * (1 - u) + 2, 8 * (1 - u) + 2, 0, 8), "#FFD23F", line=None, alpha=1 - u)


PROPS.update({"panelao": Panelao, "pipoca": Pipoca, "fogueira": Fogueira})



# ───────────────────────── Fofolucos 10 "Banho de Monstrinho!" ─────────────────────────

class Banheira(_Prop):
    """BANHEIRA de pezinho (Banho de Monstrinho): louça branca com borda azul-clara e pezinhos dourados; quem toma banho
    fica ATRÁS (z menor) e aparece da barriga para cima. Canais: `espuma` 0→1 montanha de espuma na borda (cresce);
    `bolhas` fase contínua (bolhinhas subindo e estourando); `respingo` 0→1 respingos de água (sacudiu/pulou);
    `patinho` 1 = patinho de borracha boiando na espuma. Origem = chão, no meio da banheira."""

    def __init__(self):
        super().__init__("banheira", "Banheira", (1400, 900), (700, 840), 330,
                         {"espuma": 1.0, "bolhas": 0.0, "respingo": 0.0, "patinho": 1.0})

    def paint(self, k, P):
        for x in (-250, 250):                                                       # pezinhos dourados
            shape(k, [(x - 34, -40), (x + 34, -40), (x + 22 * (1 if x > 0 else -1) + 10, 0), (x - 10, 0)], "#F2B632", line="#C98A1A")
        corpo = [(-370, -300), (370, -300), (360, -200), (320, -90), (240, -40), (-240, -40), (-320, -90), (-360, -200)]
        shape(k, corpo, "#FFFFFF", line="#B8D4E8")
        shape(k, [(-300, -250), (-250, -110), (-200, -90)], "#EEF6FC", line=None)
        box(k, -395, -330, 395, -290, "#BFE3FF", line="#8FC3E8", r=20)               # borda
        e = max(0.0, min(1.0, P["espuma"]))
        if e > 0.02:                                                                 # montanha de espuma na borda
            for j, (x, r) in enumerate(((-330, 44), (-260, 58), (-180, 50), (-100, 64), (-20, 56), (60, 66), (140, 52),
                                        (220, 60), (300, 48), (350, 36))):
                rr = r * (0.45 + 0.55 * e)
                y = -330 - rr * 0.55 - 26 * e * (0.5 + 0.5 * math.sin(j * 1.7))
                shape(k, ellipse_pts(x, y, rr, rr * 0.9, 0, 18), "#FFFFFF", line="#D6E8F5")
        if P.get("patinho", 0.0) > 0.5:                                              # patinho de borracha na espuma
            px, py = 250, -360 - 30 * e
            shape(k, ellipse_pts(px, py, 52, 34, 0, 18), "#FFD23F", line="#E0A800")
            shape(k, ellipse_pts(px + 30, py - 40, 28, 26, 0, 16), "#FFD23F", line="#E0A800")
            shape(k, [(px + 52, py - 44), (px + 82, py - 36), (px + 52, py - 30)], "#FF8A3D", line=None)
            shape(k, ellipse_pts(px + 36, py - 46, 5, 6, 0, 8), "#2A1630", line=None)
        ph = P["bolhas"]
        for j in range(6):                                                            # bolhinhas subindo
            u = (ph * 0.6 + j / 6) % 1.0
            x = -300 + j * 120 + 30 * math.sin(ph * 3 + j)
            y = -400 - 420 * u
            r = 16 + 10 * (j % 3)
            if u < 0.92:
                shape(k, ellipse_pts(x, y, r, r, 0, 16), "#DFF3FF", line="#9CCDF0", alpha=0.75)
                ln(k, [(x - r * 0.4, y - r * 0.3), (x - r * 0.1, y - r * 0.55)], "#FFFFFF", w=LINE * 0.7)
        s = max(0.0, min(1.0, P["respingo"]))
        if 0.02 < s < 0.98:                                                          # respingos de água
            for j in range(10):
                a = math.pi * (0.08 + 0.84 * j / 9)
                rr = 120 + 320 * s
                x = math.cos(a) * rr
                y = -360 - math.sin(a) * rr * 0.9 + 300 * s * s
                shape(k, ellipse_pts(x, y, 14, 18, 0, 12), "#9CD8FF", line="#4A9BE0")


PROPS.update({"banheira": Banheira})



class Moldura(_Prop):
    """MOLDURA DE ESPELHO de pé (Laurinha 36 "Espelho, Espelhinho"): moldura dourada grande com pezinhos e o centro VAZADO —
    quem fica ATRÁS dela (z menor) aparece como o "reflexo". `vidro` 0→1 põe o brilho de espelho (faixas claras
    transparentes; 0 = sem vidro: era só uma moldurinha!); `brilho` 0→1 estrelinhas no canto. Origem = chão, no meio."""

    def __init__(self):
        super().__init__("moldura", "Moldura de espelho", (900, 1200), (450, 1150), 560, {"vidro": 1.0, "brilho": 0.0})

    def paint(self, k, P):
        W2, H0, H1 = 230, -70, -560                                      # vão interno (o "vidro")
        for x in (-150, 150):                                             # pezinhos
            box(k, x - 22, -70, x + 22, 0, "#C98A1A", r=10)
        borda = 46
        for (x0, y0, x1, y1) in ((-W2 - borda, H1 - borda, W2 + borda, H1), (-W2 - borda, H0, W2 + borda, H0 + borda),
                                 (-W2 - borda, H1 - borda, -W2, H0 + borda), (W2, H1 - borda, W2 + borda, H0 + borda)):
            box(k, x0, y0, x1, y1, "#F2B632", line="#C98A1A", r=14)
        for (x, y) in ((-W2 - 23, H1 - 23), (W2 + 23, H1 - 23), (-W2 - 23, H0 + 23), (W2 + 23, H0 + 23)):
            shape(k, ellipse_pts(x, y, 30, 30, 0, 18), "#FFD95A", line="#C98A1A")
        shape(k, ellipse_pts(0, H1 - borda - 10, 60, 34, 0, 18), "#FFD95A", line="#C98A1A")   # enfeite no alto
        v = max(0.0, min(1.0, P["vidro"]))
        if v > 0.02:
            shape(k, [(-W2, H1), (W2, H1), (W2, H0), (-W2, H0)], "#DFF1FF", line=None, alpha=0.18 * v, smooth=False)
            for dx, w_, h_ in ((-150, 34, 170), (-95, 20, 110)):           # reflexos do vidro: só no canto de cima (o rosto fica limpo)
                shape(k, [(dx, H1 + 24), (dx + w_, H1 + 24), (dx + w_ - 60, H1 + 24 + h_), (dx - 60, H1 + 24 + h_)], "#FFFFFF",
                      line=None, alpha=0.4 * v, smooth=False)
        b = max(0.0, min(1.0, P["brilho"]))
        if b > 0.02:
            for (x, y, r) in ((W2 - 30, H1 + 40, 22), (W2 - 70, H1 + 90, 12)):
                shape(k, [(x, y - r), (x + r * 0.3, y - r * 0.3), (x + r, y), (x + r * 0.3, y + r * 0.3), (x, y + r),
                          (x - r * 0.3, y + r * 0.3), (x - r, y), (x - r * 0.3, y - r * 0.3)], "#FFF5A0", line="#E0C000", alpha=b)


PROPS.update({"moldura": Moldura})


class Canguru(_Prop):
    """DONA CANGURU (Laurinha 37 "Dança do Canguru") no estilo da turma (29/11, "melhore o canguru"): DE FRENTE, cabeçona
    redonda, orelhas compridas, olhos grandes com brilho e cílios, bochecha rosada, laço rosa, patinhas gordinhas e a BOLSA
    em "U" na barriga com o FILHOTE espiando. Canais: `filhote` 0→1 (o filhote espia da bolsa), `aceno` fase (acena),
    `boxe` 0→1 (soquinho no ar), `pulo` 0→1 (agachadinha → esticada: o roteiro sobe e desce o `y`), `lado` ±1 (para onde
    olha: rosto e rabo), `rabo` fase (o rabo balança como mola). Origem = chão, entre os pés."""
    COR, BARRIGA, ROSA = "#E8A060", "#FBE0BE", "#F6B3C0"

    def __init__(self):
        super().__init__("canguru", "Dona Canguru", (900, 1100), (450, 1060), 520,
                         {"filhote": 1.0, "aceno": 0.0, "boxe": 0.0, "pulo": 0.0, "lado": 1.0, "rabo": 0.0})

    def paint(self, k, P):
        cor, bar, esc = self.COR, self.BARRIGA, dark(self.COR, 0.72)
        ld = 1.0 if P["lado"] >= 0 else -1.0
        pl = max(0.0, min(1.0, P["pulo"]))
        sq = 1.0 - 0.08 * (1 - pl) + 0.05 * pl
        rb = 0.18 * math.sin(2 * math.pi * P["rabo"])
        # rabo grosso atrás, do lado oposto ao olhar
        s_ = -ld
        rabo = [(s_ * 40, -150), (s_ * 170, -120 + 30 * rb), (s_ * 290, -60 + 60 * rb), (s_ * 330, -14 + 60 * rb),
                (s_ * 300, -6 + 50 * rb), (s_ * 180, -50 + 20 * rb), (s_ * 30, -80)]
        shape(k, rabo, dark(cor, 0.9), line=esc)
        for sx in (-1, 1):                                                                  # coxas e pezões
            shape(k, ellipse_pts(sx * 78, -118 * sq, 78, 88 * sq, 0, 24), dark(cor, 0.93), line=esc)
            shape(k, ellipse_pts(sx * 100, -22, 92, 28, sx * 0.12, 20), dark(cor, 0.86), line=esc)
        cy = -320 * sq
        shape(k, ellipse_pts(0, cy, 138, 170 * sq, 0, 32), cor, line=esc)                    # corpo gordinho
        shape(k, ellipse_pts(0, cy + 22, 100, 128 * sq, 0, 28), bar, line=dark(bar, 0.82))  # barriga
        f = max(0.0, min(1.0, P["filhote"]))
        rim = cy + 30                                                                       # borda da bolsa
        bolsa = [(-84, rim), (-70, rim + 70), (-30, rim + 110), (30, rim + 110), (70, rim + 70), (84, rim)]
        if f > 0.02:                                                                        # FILHOTE espiando (atrás da borda)
            hy = rim - 8 - 52 * f
            for ex, ang in ((-24, -0.25), (24, 0.25)):
                shape(k, ellipse_pts(ex, hy - 50, 13, 32, ang, 14), cor, line=esc)
                shape(k, ellipse_pts(ex, hy - 48, 6, 20, ang, 10), self.ROSA, line=None)
            shape(k, ellipse_pts(0, hy, 46, 42, 0, 24), cor, line=esc)
            shape(k, ellipse_pts(0, hy + 14, 24, 17, 0, 16), bar, line=dark(bar, 0.82))
            shape(k, ellipse_pts(0, hy + 6, 7, 5, 0, 10), "#3A2A30", line=None)
            for ex in (-17, 17):
                shape(k, ellipse_pts(ex + ld * 2, hy - 8, 9, 11, 0, 12), "#FFFFFF", line="#3A2A30", w=LINE * 0.6)
                shape(k, ellipse_pts(ex + ld * 3, hy - 6, 5, 6, 0, 10), "#3A2A30", line=None)
            for px in (-34, 34):                                                            # patinhas na borda
                shape(k, ellipse_pts(px, rim + 2, 14, 11, 0, 12), cor, line=esc)
        shape(k, bolsa, dark(bar, 0.93), line=dark(bar, 0.7))                               # a bolsa em U
        ln(k, [(-84, rim), (-40, rim + 10), (40, rim + 10), (84, rim)], dark(bar, 0.6), w=LINE * 1.1)
        # bracinhos gordinhos
        sy = cy - 120 * sq
        bx = max(0.0, min(1.0, P["boxe"]))
        a_ac = P["aceno"]
        for sx in (-1, 1):
            base = (sx * 108, sy)
            if sx == ld and a_ac > 0.01:                                                    # acenando
                w = 0.4 * math.sin(2 * math.pi * a_ac * 2)
                m = (sx * (175 + 30 * w), sy - 150)
            elif bx > 0.01:                                                                 # soquinho no ar
                m = (sx * (70 - 30 * bx) + ld * 60 * bx, sy - 40 - 120 * bx)
            else:                                                                           # patinhas na frente do peito
                m = (sx * 74, sy + 34)
            ln(k, [base, ((base[0] + m[0]) / 2 + sx * 14, (base[1] + m[1]) / 2), m], dark(cor, 0.9), w=LINE * 5.5)
            shape(k, ellipse_pts(m[0], m[1], 24, 21, 0, 14), dark(cor, 0.9), line=esc)
        # cabeçona redonda
        hx, hy0 = ld * 10, cy - 300 * sq
        for ex, ang in ((-62, -0.22), (62, 0.22)):                                          # orelhas compridas
            shape(k, ellipse_pts(hx + ex, hy0 - 150, 38, 104, ang, 22), cor, line=esc)
            shape(k, ellipse_pts(hx + ex, hy0 - 144, 20, 74, ang, 18), self.ROSA, line=None)
        shape(k, ellipse_pts(hx, hy0, 148, 132, 0, 34), cor, line=esc)
        fx = hx + ld * 14                                                                   # o rosto vira um pouquinho
        shape(k, ellipse_pts(fx, hy0 + 52, 74, 54, 0, 26), bar, line=dark(bar, 0.82))      # focinho
        shape(k, ellipse_pts(fx, hy0 + 26, 22, 15, 0, 14), "#3A2A30", line=None)            # narizinho
        shape(k, ellipse_pts(fx - 6, hy0 + 21, 6, 4, 0, 8), "#FFFFFF", line=None, alpha=0.8)
        ln(k, [(fx - 26, hy0 + 66), (fx, hy0 + 80), (fx + 26, hy0 + 66)], esc, w=LINE * 1.1)    # sorriso
        for sx in (-1, 1):                                                                  # olhos grandes com brilho e cílios
            ex, ey = fx + sx * 58, hy0 - 26
            shape(k, ellipse_pts(ex, ey, 30, 37, 0, 20), "#FFFFFF", line="#3A2A30", w=LINE * 0.9)
            shape(k, ellipse_pts(ex + ld * 6, ey + 6, 18, 22, 0, 16), "#3A2A30", line=None)
            shape(k, ellipse_pts(ex + ld * 6 - 6, ey - 2, 6, 7, 0, 10), "#FFFFFF", line=None)
            for j in range(3):
                a0 = math.pi * (1.15 + 0.25 * j) if sx < 0 else -math.pi * (0.15 + 0.25 * j)
                bx0, by0 = ex + math.cos(a0) * 28, ey + math.sin(a0) * 34
                ln(k, [(bx0, by0), (bx0 + math.cos(a0) * 16, by0 + math.sin(a0) * 16)], "#3A2A30", w=LINE * 0.8)
            shape(k, ellipse_pts(ex + sx * 30, ey + 60, 26, 16, 0, 14), "#FF9AB0", line=None, alpha=0.75)   # bochecha
        lx, ly = hx + 70, hy0 - 112                                                         # laço rosa
        shape(k, [(lx, ly), (lx + 46, ly - 26), (lx + 46, ly + 26)], "#FF6AB2", line=dark("#FF6AB2"), smooth=False)
        shape(k, [(lx, ly), (lx - 46, ly - 26), (lx - 46, ly + 26)], "#FF6AB2", line=dark("#FF6AB2"), smooth=False)
        shape(k, ellipse_pts(lx, ly, 12, 12, 0, 12), "#FFC2D6", line=dark("#FF6AB2"))


class FilhoteCanguru(_Prop):
    """O BEBÊ CANGURU sozinho (Laurinha 37, a virada: ele estava dentro da MOCHILA da Laurinha), no mesmo estilo da mãe:
    de frente, cabeçona, olhos grandes com brilho. Desenhado da cintura pra cima, espiando de uma borda: `pulo` 0→1 sobe
    da borda, `aceno` fase (acena), `lado` ±1. Origem = a borda (de onde ele sai)."""
    COR, BARRIGA, ROSA = "#E8A060", "#FBE0BE", "#F6B3C0"

    def __init__(self):
        super().__init__("filhote_canguru", "Bebê canguru", (500, 520), (250, 480), 230, {"pulo": 1.0, "aceno": 0.0, "lado": 1.0})

    def paint(self, k, P):
        cor, bar, esc = self.COR, self.BARRIGA, dark(self.COR, 0.72)
        ld = 1.0 if P["lado"] >= 0 else -1.0
        up = 150 * max(0.0, min(1.0, P["pulo"]))
        hy = 40 - up - 90
        shape(k, ellipse_pts(0, hy + 120, 66, 84, 0, 24), cor, line=esc)                     # corpinho
        shape(k, ellipse_pts(0, hy + 128, 44, 58, 0, 20), bar, line=dark(bar, 0.82))
        for ex, ang in ((-34, -0.25), (34, 0.25)):
            shape(k, ellipse_pts(ex, hy - 86, 22, 56, ang, 18), cor, line=esc)
            shape(k, ellipse_pts(ex, hy - 82, 11, 38, ang, 14), self.ROSA, line=None)
        shape(k, ellipse_pts(0, hy, 74, 66, 0, 28), cor, line=esc)
        fx = ld * 8
        shape(k, ellipse_pts(fx, hy + 28, 38, 28, 0, 20), bar, line=dark(bar, 0.82))
        shape(k, ellipse_pts(fx, hy + 14, 11, 8, 0, 10), "#3A2A30", line=None)
        ln(k, [(fx - 13, hy + 34), (fx, hy + 41), (fx + 13, hy + 34)], esc, w=LINE * 0.9)
        for sx in (-1, 1):
            ex, ey = fx + sx * 30, hy - 14
            shape(k, ellipse_pts(ex, ey, 17, 21, 0, 16), "#FFFFFF", line="#3A2A30", w=LINE * 0.8)
            shape(k, ellipse_pts(ex + ld * 3, ey + 4, 10, 13, 0, 12), "#3A2A30", line=None)
            shape(k, ellipse_pts(ex + ld * 3 - 3, ey - 1, 4, 4, 0, 8), "#FFFFFF", line=None)
            shape(k, ellipse_pts(ex + sx * 16, ey + 32, 13, 8, 0, 10), "#FF9AB0", line=None, alpha=0.75)
        a_ac = P["aceno"]
        for sx in (-1, 1):
            if sx == ld and a_ac > 0.01:
                w = 0.35 * math.sin(2 * math.pi * a_ac * 2)
                m = (sx * (90 + 24 * w), hy - 40)
            else:
                m = (sx * 34, hy + 88)
            shape(k, ellipse_pts(m[0], m[1], 17, 15, 0, 12), cor, line=esc)


PROPS.update({"canguru": Canguru, "presente": Presente, "filhote_canguru": FilhoteCanguru})
PROPS.update({"varal": Varal})


class CarroPamonha(_Prop):
    """CARRO DA PAMONHA (Laurinha 38 "Olha a Pamonha!"), de lado, virado para a DIREITA: furgãozinho amarelo-milho com faixa
    verde, ESPIGA DE MILHO pintada na lateral, ALTO-FALANTE no teto e a caçamba de trás cheia de pamonhas na palha.
    Canais: `roda` fase das rodas, `buzina` 0→1 (ondinhas de som saindo do alto-falante: "bi-bi! olha a pamonha!")."""

    def __init__(self):
        super().__init__("carro_pamonha", "Carro da pamonha", (1500, 900), (750, 860), 460, {"roda": 0.0, "buzina": 0.0})

    def paint(self, k, P):
        k.c.save()
        k.c.scale(0.8, 0.8)
        try:
            self._paint(k, P)
        finally:
            k.c.restore()

    def _paint(self, k, P):
        am, vd = "#FFD84A", "#4FB54A"
        box(k, -600, -470, 120, -110, am, line=dark(am), r=40)                               # baú
        box(k, 100, -400, 560, -110, am, line=dark(am), r=60)                                # cabine
        shape(k, [(330, -380), (500, -380), (545, -260), (330, -260)], "#9BD3FF", line=dark("#9BD3FF"), smooth=False)   # para-brisa
        box(k, 160, -380, 300, -260, "#9BD3FF", line=dark("#9BD3FF"), r=14)                 # janelinha
        ln(k, [(-600, -200), (560, -200)], vd, w=LINE * 4)                                   # faixa verde
        for sx in (-1, 1):                                                                   # folhas ATRÁS da espiga
            shape(k, [(-215 + sx * 8, -225), (-215 + sx * 95, -300), (-215 + sx * 70, -360), (-215 + sx * 25, -290)], vd, line=dark(vd))
        shape(k, ellipse_pts(-250, -340, 58, 110, 0.35, 22), am, line="#D9A520")             # espiga pintada
        shape(k, ellipse_pts(-250, -340, 46, 96, 0.35, 22), "#FFE98A", line=None)
        for j in range(5):
            cx = -250 + math.sin(0.35) * (-70 + 35 * j)
            cy = -340 - math.cos(0.35) * (-70 + 35 * j)
            ln(k, [(cx - 30, cy - 10), (cx + 30, cy + 10)], "#E6B532", w=LINE * 0.8)
        for j in range(5):                                                                   # pamonhas na caçamba de trás
            x = -560 + j * 70
            shape(k, [(x - 26, -470), (x + 26, -470), (x + 30, -530), (x, -560), (x - 30, -530)], "#8CCB5E", line="#5E9A3A")
            ln(k, [(x - 26, -505), (x + 26, -505)], "#E8D9A8", w=LINE)
        box(k, 120, -520, 180, -470, "#9AA4B2", line=dark("#9AA4B2"), r=8)                  # alto-falante no teto
        shape(k, [(170, -540), (280, -580), (280, -420), (170, -460)], "#C9D1DC", line=dark("#C9D1DC"), smooth=False)
        bz = max(0.0, min(1.0, P["buzina"]))
        if bz > 0.02:
            for j in range(3):
                r_ = 60 + 45 * j + 30 * bz
                pts = [(280 + r_ * math.cos(a), -500 + r_ * math.sin(a)) for a in [(-0.5 + 0.1 * q) for q in range(11)]]
                ln(k, pts, "#FF6A3D", w=LINE * 1.4, alpha=bz * (1 - 0.25 * j))
        shape(k, ellipse_pts(552, -170, 20, 18, 0, 14), "#FFF3B0", line=dark("#FFD43B"))     # farol
        _roda(k, -380, -90, 95, P["roda"])
        _roda(k, 360, -90, 95, P["roda"])


PROPS.update({"carro_pamonha": CarroPamonha})


class Gosma(_Prop):
    """A GOSMA (Fofolucos 13 "Dança da Gosma!"): bolha verde-água MOLENGA e risonha (a invenção do Teco), no estilo da
    turma — chapada, sem contorno, olhos grandes com brilho, bochecha. Canais: `derrete` 0→1 (vai derretendo até virar
    uma poça no chão, olhinhos por cima), `estica` 0→1 (fica alta e fininha), `pulo` 0→1 (esticada no ar, com gotinhas),
    `sorri` 0→1 (boca aberta), `lado` ±1 (para onde olha). Origem = chão, no meio."""
    COR, CLARA, ESC = "#3DDBC6", "#9BF2E4", "#20A895"

    def __init__(self):
        super().__init__("gosma", "Gosma", (900, 900), (450, 860), 360,
                         {"derrete": 0.0, "estica": 0.0, "pulo": 0.0, "sorri": 1.0, "lado": 1.0})

    def paint(self, k, P):
        de = max(0.0, min(1.0, P["derrete"])); es = max(0.0, min(1.0, P["estica"])); pu = max(0.0, min(1.0, P["pulo"]))
        ld = 1.0 if P["lado"] >= 0 else -1.0
        w = 210 * (1 + 0.9 * de - 0.35 * es - 0.2 * pu)                     # largura
        h = 300 * (1 - 0.72 * de + 0.75 * es + 0.35 * pu)                   # altura
        cor, clara, esc = self.COR, self.CLARA, self.ESC
        pts = []                                                            # corpo: gota molenga com a base esparramada
        for i in range(48):
            a = 2 * math.pi * i / 48
            x, y = math.cos(a) * w, math.sin(a) * h
            if y > 0:                                                       # metade de baixo achatada no chão
                y *= 0.25
                x *= 1.0 + 0.18 * (1 - abs(math.cos(a)))
            pts.append((x, y - h * 0.25 - 4))
        shape(k, pts, cor, line=None)
        for dx in (-0.62, 0.0, 0.55):                                      # pinguinhos escorrendo na base
            shape(k, ellipse_pts(dx * w, -6, 26 + 18 * de, 14, 0, 14), cor, line=None)
        shape(k, ellipse_pts(-w * 0.35, -h * 0.85, w * 0.22, h * 0.14, -0.4, 16), clara, line=None, alpha=0.8)   # brilho
        shape(k, ellipse_pts(-w * 0.5, -h * 0.55, w * 0.07, h * 0.06, 0, 10), "#FFFFFF", line=None, alpha=0.8)
        fy = -h * 0.62 if de < 0.75 else -h * 0.95 - 30 * de                # rosto (na poça, os olhos ficam por cima)
        fx = ld * 18
        for sx in (-1, 1):
            ex, ey = fx + sx * 64, fy
            shape(k, ellipse_pts(ex, ey, 44, 52, 0, 22), "#FFFFFF", line=None)
            shape(k, ellipse_pts(ex + ld * 8, ey + 8, 25, 30, 0, 18), "#24343A", line=None)
            shape(k, ellipse_pts(ex + ld * 8 - 8, ey - 2, 9, 10, 0, 12), "#FFFFFF", line=None)
            shape(k, ellipse_pts(ex + sx * 30, ey + 52, 22, 13, 0, 12), "#FF9CB8", line=None, alpha=0.8)
        so = max(0.0, min(1.0, P["sorri"]))
        my = fy + 62
        if so > 0.5:                                                         # bocão aberto, sorrindo
            shape(k, [(fx - 38, my), (fx + 38, my), (fx + 24, my + 26), (fx - 24, my + 26)], "#2A4A4E", line=None, smooth=True)
            shape(k, ellipse_pts(fx, my + 18, 16, 8, 0, 10), "#FF8FA8", line=None)
        else:
            ln(k, [(fx - 30, my), (fx, my + 14), (fx + 30, my)], "#2A4A4E", w=LINE * 1.3)
        if pu > 0.05:                                                        # gotinhas voando no pulo
            for sx, gy in ((-1, 30), (1, 10), (-0.3, 60)):
                shape(k, ellipse_pts(sx * (w + 40), gy, 14, 18, 0, 12), cor, line=None, alpha=pu)


PROPS.update({"gosma": Gosma})


class GuardaChuva(_Prop):
    """GUARDA-CHUVA COLORIDO aberto, fincado no chão do jardim da vovó (Laurinha 41 "Isso é Flor?": a abelhinha sem óculos
    pousa nele achando que é flor). Seis gomos de cores (vermelho, laranja, amarelo, verde, azul, lilás), cabo de
    bengala. `balanca` 0→1 o guarda-chuva sacode (pousaram nele) · `fase` contínua (balanço leve do vento).
    Origem = ponta do cabo no chão."""

    def __init__(self):
        super().__init__("guarda_chuva", "Guarda-chuva colorido", (900, 900), (450, 860), 620, {"balanca": 0.0, "fase": 0.0})

    def paint(self, k, P):
        TOPO, R_ = -600, 300
        ang = 4 * math.sin(P["fase"] * 2 * math.pi) + 9 * P["balanca"] * math.sin(P["fase"] * 2 * math.pi * 5)
        k.c.save()
        k.c.rotate(ang, 0, 0)
        box(k, -9, TOPO + 10, 9, -60, "#8A6A4E", line="#5E4632", r=4)                  # a haste
        ln(k, [(0, -70), (0, -30), (8, -8), (30, 0), (52, -10), (56, -34)], "#C0392B", w=LINE * 2.6)   # cabo de bengala
        cores = ("#F2414F", "#FF8A3D", "#FFD23F", "#5CC96B", "#3C8BF0", "#9B6BD9")
        n, base = len(cores), TOPO + 190

        def costura(xe):                                                           # do biquinho até a borda, em cúpula
            return [(xe * math.sin(t / 10 * math.pi / 2), TOPO + (base - TOPO) * (t / 10) ** 2) for t in range(11)]

        for j, cor in enumerate(cores):                                                # os gomos
            x0, x1 = -R_ + j * 2 * R_ / n, -R_ + (j + 1) * 2 * R_ / n
            pts = costura(x0) + [((x0 + x1) / 2, base + 30)] + costura(x1)[::-1]
            shape(k, pts, cor)
        shape(k, ellipse_pts(0, TOPO - 6, 16, 16, 0, 14), "#F2F2F2", line="#B0B0B0")    # biquinho de cima
        for j in range(n + 1):                                                         # varetas (pontinhas)
            x = -R_ + j * 2 * R_ / n
            k.dot(x, base, 7, _rgba("#F2F2F2"))
        k.c.restore()


class Caracol(_Prop):
    """CARACOL do jardim (Laurinha 41: com os óculos de sol "ficou tudo escurinho: pousou no caracol!"). Casco em
    espiral laranja/amarelo, corpinho verde-claro com dois olhinhos nas anteninhas e sorriso. `esconde` 0→1 o corpinho
    entra no casco (susto!) · `anda` fase contínua (o corpinho estica e encolhe devagar). Origem = meio de baixo."""

    def __init__(self):
        super().__init__("caracol", "Caracol", (900, 700), (450, 640), 300, {"esconde": 0.0, "anda": 0.0})

    def paint(self, k, P):
        es = max(0.0, min(1.0, P["esconde"]))
        st = 1 + 0.06 * math.sin(P["anda"] * 2 * math.pi)
        corpo, corpo2 = "#BFE39A", "#7FB45A"
        if es < 0.98:                                                                  # o corpinho (sai pela frente)
            L_ = (230 * st) * (1 - es)
            shape(k, [(-150, 0), (-150, -60), (60 + L_ * 0.4, -70), (60 + L_, -150 + 60 * es), (110 + L_, -150 + 60 * es),
                      (130 + L_, -40), (120 + L_, 0)], corpo, line=corpo2)
            hx = 95 + L_
            for dx, h in ((-18, 120), (24, 100)):                                      # anteninhas com olhinho
                hh = h * (1 - es)
                ln(k, [(hx + dx * 0.4, -140 + 60 * es), (hx + dx, -140 - hh + 60 * es)], corpo2, w=LINE * 1.4)
                y = -140 - hh + 60 * es
                shape(k, ellipse_pts(hx + dx, y, 20, 20, 0, 16), "#FFFFFF", line="#534946")
                k.dot(hx + dx + 4, y + 2, 9, _rgba("#534946"))
                k.dot(hx + dx + 7, y - 2, 3, _rgba("#FFFFFF"))
            if es < 0.5:
                ln(k, [(hx - 18, -100), (hx + 2, -86), (hx + 22, -100)], "#534946", w=LINE * 0.9)
                k.shape(ellipse_pts(hx - 30, -108, 13, 9, 0, 12), fill=_rgba("#FF9AAE", 0.8), line=0)
        shape(k, ellipse_pts(-40, -150, 150, 140, 0, 40), "#FF9F43", line="#C96A1E")   # o casco
        sp = [(-40 + (118 - 13 * t) * math.cos(t) * 0.85, -150 + (118 - 13 * t) * math.sin(t) * 0.8) for t in
              [i * 0.25 for i in range(34)]]
        ln(k, sp, "#C96A1E", w=LINE * 1.6)
        shape(k, ellipse_pts(-90, -215, 30, 16, -0.6, 14), "#FFD9A8", line=None, alpha=0.8)   # brilho
        if es > 0.3:                                                                   # olhinhos espiando de dentro do casco
            for dx in (-12, 18):
                k.dot(70 + dx, -140, 8, _rgba("#534946", min(1.0, (es - 0.3) * 2)))


PROPS.update({"guarda_chuva": GuardaChuva, "caracol": Caracol})


class Zzz(_Prop):
    """Fofolucos 17: o "Zzz" de quem dorme — três Z (pequeno → grande) subindo em diagonal e sumindo, em ciclo.
    `fase` 0→1 anda o ciclo (no roteiro: linear do começo ao fim do plano, ex.: 0 → 2,5 voltas); `lado` 1/-1."""

    def __init__(self):
        super().__init__("zzz", "Zzz", (420, 520), (60, 500), 300, {"fase": 0.0, "lado": 1.0})

    def paint(self, k, P):
        lado = 1.0 if P.get("lado", 1.0) >= 0 else -1.0
        for j in range(3):
            u = (P["fase"] + j / 3.0) % 1.0                      # cada Z nasce embaixo, sobe e some
            a = max(0.0, min(1.0, u * 5.0, (1.0 - u) * 3.0))
            if a <= 0.01:
                continue
            size = 70 + 90 * u
            x, y = lado * (40 + 200 * u), -40 - 380 * u
            cor = _rgba("#FFFFFF", a)
            _texto(k, "Z", x, y, size, cor, contorno=_rgba("#5A4FCF", a), borda=0.14)


PROPS.update({"zzz": Zzz})


class Abajur(_Prop):
    """Fofolucos 17 ("Deixa a luz acesa!"): criado-mudo com ABAJUR de cúpula amarela. `liga` 0 = apagado → 1 = aceso
    (cúpula clara e halo de luz em volta)."""

    def __init__(self):
        super().__init__("abajur", "Abajur", (700, 760), (350, 720), 380, {"liga": 1.0})

    def paint(self, k, P):
        lg = max(0.0, min(1.0, P["liga"]))
        if lg > 0.02:
            shape(k, ellipse_pts(0, -330, 230, 210, 0, 36), "#FFF3B0", line=None, alpha=0.38 * lg)
            shape(k, ellipse_pts(0, -330, 140, 125, 0, 30), "#FFF6C9", line=None, alpha=0.4 * lg)
        box(k, -150, -190, 150, 0, "#8E6BD8", r=14)                     # criado-mudo lilás com gavetinha
        box(k, -120, -150, 120, -80, "#A98BEA", r=10)
        shape(k, ellipse_pts(0, -115, 12, 12, 0, 12), "#FFD23F")
        shape(k, ellipse_pts(0, -200, 60, 16, 0, 20), "#5B4AA0")         # pé do abajur
        box(k, -10, -300, 10, -200, "#5B4AA0", r=5)
        off, on = "#C9A93A", "#FFE066"
        cor = "#%02X%02X%02X" % tuple(round(int(off[i:i + 2], 16) + (int(on[i:i + 2], 16) - int(off[i:i + 2], 16)) * lg) for i in (1, 3, 5))
        shape(k, [(-110, -290), (110, -290), (70, -410), (-70, -410)], cor, smooth=False)     # cúpula
        shape(k, [(-110, -290), (110, -290), (106, -278), (-106, -278)], dark(cor, 0.85), smooth=False)


PROPS.update({"abajur": Abajur})


class Pelucia(_Prop):
    """Fofolucos 17: o URSINHO do Zuzu solto, sentadinho na cama. `pulo` 0→1 = sobe (quando o Zuzu pula na cama o colchão
    afunda e o ursinho quica junto)."""

    def __init__(self):
        super().__init__("pelucia", "Ursinho solto", (420, 560), (210, 520), 300, {"pulo": 0.0})

    def paint(self, k, P):
        draw_item(k, "ursinho", (0.0, -60.0 - 170.0 * max(-0.2, min(1.2, P["pulo"]))), f=1.0)


PROPS.update({"pelucia": Pelucia})


class Brinquedo(_Prop):
    """Laurinha 43: um objeto SOLTO no chão ou voando — `tipo` 0 carrinho · 1 pião · 2 sanduíche · 3 ursinho ·
    4 livrinho; `tam` escala do desenho (contorno igual); `ang` gira o objeto (voando); `fase` faz o pião girar
    (listras andando) e balançar. Origem = onde o objeto toca o chão."""

    TIPOS = ("carrinho", "piao", "sanduiche", "ursinho", "livrinho")

    def __init__(self):
        super().__init__("brinquedo", "Brinquedo solto", (700, 700), (350, 520), 200,
                         {"tipo": 0.0, "tam": 1.5, "ang": 0.0, "fase": 0.0})

    def paint(self, k, P):
        t = int(round(max(0, min(len(self.TIPOS) - 1, P["tipo"]))))
        tam = max(0.3, P["tam"])
        if t == 1:                                                     # pião rodando de pé, bambeando
            u = ITEM_SCALE * tam
            k.c.save()
            k.c.rotate(math.degrees(P["ang"] + 0.12 * math.sin(P["fase"] * 2 * math.pi * 0.25)), 0, 0)
            _piao(k, 0, -40 * u, u, P["fase"])
            k.c.restore()
            return
        _item_grande(k, self.TIPOS[t], 0, 0, tam, P["ang"])


class Comoda(_Prop):
    """Laurinha 43 ("carrinho na gaveta"): cômoda de três gavetas; `gaveta` 0→1 a de cima ABRE (sai pra frente) e
    `carrinho` 1 mostra o carrinho dentro dela; `meia` 1 = uma meia pendurada pra fora da gaveta do meio."""

    def __init__(self):
        super().__init__("comoda", "Cômoda", (800, 800), (400, 740), 520, {"gaveta": 0.0, "carrinho": 1.0, "meia": 0.0})

    def paint(self, k, P):
        cor, cor2 = "#7FC8F8", "#A9DBFF"
        box(k, -230, -500, 230, 0, cor, r=18)                                                       # corpo
        box(k, -250, -530, 250, -490, dark(cor, 0.9), r=12)                                         # tampo
        for x in (-200, 200):                                                                       # pezinhos
            box(k, x - 20, -10, x + 20, 20, PAL["madeira"], r=6)
        for j, y in enumerate((-470, -320, -170)):                                                  # gavetas
            box(k, -200, y, 200, y + 130, cor2, r=12)
            shape(k, ellipse_pts(0, y + 65, 16, 16, 0, 14), "#FFD23F")
        if P["meia"] > 0.5:
            _meia_mini(k, 120, -240, 1.0, 2.6)
        g = max(0.0, min(1.0, P["gaveta"]))
        if g > 0.02:                                                                                # a gaveta de cima aberta
            dy = 70 * g
            box(k, -214, -470 + dy - 18, 214, -470 + dy + 130, dark(cor2, 0.75), r=12)              # fundo/lados
            if P["carrinho"] > 0.5:
                _item_grande(k, "carrinho", 20, -470 + dy + 30, 1.35)
            box(k, -224, -470 + dy + 40, 224, -470 + dy + 150, cor2, r=12)                          # frente da gaveta
            shape(k, ellipse_pts(0, -470 + dy + 95, 16, 16, 0, 14), "#FFD23F")


PROPS.update({"brinquedo": Brinquedo, "comoda": Comoda})

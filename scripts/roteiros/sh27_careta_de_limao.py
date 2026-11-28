"""Roteiro PRÓPRIO do Short 27 "Careta de Limão!" (27/11, mesmo jeito dos Shorts 17–20).

O QUINTAL da vovó com o pé de limão: quem morde o limãozinho faz a CARETA DE AZEDO (ação `careta`) — e o LIMÃO COM
CARINHA acima da cabeça faz careta junto. "Mostra a careta, vizinho!": a formiguinha e a joaninha por cima da cerquinha,
a mamãe e a vovó também fazem careta. No intervalo os limões caem do pé e a Laurinha faz LIMONADA (bebe e sorri). Lugares
de verdade; uma da dupla por plano; pés no chão; sem texto por cima do joinha/botão.

Base: `toonstudio short laurinha/ep27-careta-de-limao --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh27_careta_de_limao.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep27-careta-de-limao-short" / "episode.json"
JA, COZ, CASA = "plano_jardim", "plano_cozinha", "plano_casa_frente"
VO, FO, JO, MA = "vovo", "formiguinha", "joaninha", "mamae"
CX = 1300.0
LA, LU = "laurinha", "luisinho"


def cam(*keys):
    out = []
    for i, k in enumerate(keys):
        t, x, z = k[:3]
        y = k[3] if len(k) > 3 else 544.0
        out.append({"t": round(t, 3), "x": x, "y": y, "zoom": z, **({"ease": "inout"} if i else {})})
    return out


def per(x, turn=0.15, y=990, depth=1.0, acts=(), keys=(), expr="happy", z=3, **st):
    d = {"start": {"x": x, "y": y, "turn": turn, "expr": expr, "z": z, "depth": depth, **st}, "exposure": 1,
         "actions": [dict(a) for a in acts]}
    if keys:
        d["keys"] = list(keys)
    return d


def A(do, t, dur, **kw):
    return {"do": do, "t": round(t, 3), "dur": round(max(0.3, dur), 3), **kw}


def k(t, ease=None, **pose):
    d = {"t": round(max(0.0, t), 3), "pose": pose}
    if ease:
        d["ease"] = ease
    return d


def olhos(*trocas):
    """trocas: (t, 1=fecha | 0=abre) — o olhinho dorme e acorda."""
    return [k(0, "step", lid=float(trocas[0][1]) if trocas and trocas[0][0] <= 0.05 else 0.0)] + \
           [k(t, "step", lid=float(v)) for t, v in trocas]


def lua(trocas, x=CX, y=330, depth=0.42, z=4):
    ks = [k(0, "step", lid=0.0, boca=0.0, brilho=1.0)] + [k(t, "step", lid=float(v)) for t, v in trocas]
    return {"lua": {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def cama(x=CX, t_bagunca=None, key="c0"):
    ks = [k(0, "step", arrumado=1.0)] + ([k(t_bagunca, "out", arrumado=0.0)] if t_bagunca is not None else [])
    return {key: {"start": {"x": x, "y": 930, "z": 1, "depth": 0.8}, "exposure": 1},
            "l" + key[1:]: {"start": {"x": x, "y": 930, "z": 5, "depth": 0.75}, "exposure": 1, "keys": ks}}


def call(t, text, color):
    return [{"t": round(t, 2), "text": text, "dur": 1.3, "color": color, "y": 170}]


def limao(x=CX, y=470, depth=0.45, d=3.0, z=4, key="l", careta=(), pulos=()):
    ks = [k(0, "step", careta=0.0, pulo=0.0, boca=0.3, lid=0.0, fase=0.0), k(d, "linear", fase=round(d * 3, 2))]
    for t in careta:
        ks += [k(t, "out", careta=1.0), k(t + 1.2, "inout", careta=0.0)]
    for t in pulos:
        ks += [k(t, pulo=0.0), k(t + 0.2, "out", pulo=1.0), k(t + 0.4, "in", pulo=0.0)]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def cerca(x=CX, key="ce"):
    return {key: {"start": {"x": x, "y": 1010, "z": 4, "depth": 0.75}, "exposure": 1}}


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 14, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)
    D = [s["duration"] for s in sc]
    P = {}
    CARETA = lambda t, d: A("careta", t, d, item="limao", volta=1)

    # 1 "Careta de limão!" — a Laurinha morde o limãozinho e faz a careta; o LIMÃO acima da cabeça faz careta junto
    tl = loc(0, 1.77)
    P[0] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX, acts=[CARETA(max(0.1, tl - 0.6), D[0] - max(0.1, tl - 0.6) - 0.05)])},
                props=limao(d=D[0], careta=(tl,)), sing=LA, calls=call(loc(0, 0.05), "CARETA DE LIMÃO!", "verde"))
    # 2 "Ui, que azedinho!" — close na careta da Laurinha
    P[1] = dict(bg=JA, cam=cam((0, CX, 2.2, 600), (D[1], CX, 2.35, 600)),
                chars={LA: per(CX, acts=[A("careta", 0.0, D[1] - 0.05, volta=0)])}, props={}, sing=LA, calls=call(loc(1, 2.67), "UI!", "amarelo"))
    # 3 "Careta de limão! / Mostra a careta, vizinho!" — o Luisinho morde, faz careta e chama a criança
    tl, tv = loc(2, 6.23), loc(2, 8.21)
    P[2] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={LU: per(CX, acts=[CARETA(max(0.1, tl - 0.6), tv - max(0.1, tl - 0.6) - 0.1), A("apontar_camera", tv, D[2] - tv - 0.05)])},
                props=limao(d=D[2], careta=(tl,), pulos=(tv,)), sing=LU, calls=call(tv, "MOSTRA A CARETA!", "verde"))
    # 4 "Careta de limão! / Ui, que azedinho!" — a FORMIGUINHA, por cima da cerquinha, faz careta; a Laurinha ri
    tu = loc(3, 11.43)
    P[3] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[3], CX, 1.808)),
                chars={LA: per(CX - 150, 0.3, acts=[A("point", 0.2, tu - 0.3), A("laugh", tu + 0.3, D[3] - tu - 0.35)]),
                       FO: per(CX + 150, -0.3, y=960, depth=0.85, z=2, acts=[A("careta", tu - 0.3, D[3] - tu + 0.25, item="limao")])},
                props=cerca(CX + 150), sing=LA, calls=call(tu, "UI, QUE AZEDINHO!", "amarelo"))
    # 5 "Careta de limão! / Mostra a careta, vizinho!" — a JOANINHA mostra a careta por cima da cerquinha; o Luisinho ri
    tv = loc(4, 17.11)
    P[4] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[4], CX, 1.808)),
                chars={LU: per(CX - 150, 0.3, acts=[A("point", 0.2, 1.5), A("laugh", 2.0, D[4] - 2.05)]),
                       JO: per(CX + 150, -0.3, y=960, depth=0.85, z=2, acts=[A("careta", 0.8, D[4] - 0.85, item="limao")])},
                props=cerca(CX + 150), sing=LU, calls=call(tv, "VIZINHO!", "rosa"))
    # 6 (intervalo) — o PÉ DE LIMÃO balança e os limões caem; a Laurinha pega um
    P[5] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)),
                chars={LA: per(CX - 160, 0.3, acts=[A("look_around", 0.1, 1.2), A("take", 1.4, D[5] - 1.45)])},
                props={"a": {"start": {"x": CX + 130, "y": 980, "z": 1, "depth": 0.42}, "exposure": 1,
                             "keys": [k(0, "step", balanco=0.0, cai=0.0, quantos=1.0), k(D[5], "linear", balanco=3.0),
                                      k(0.6, "out", cai=1.0), k(D[5], "inout", quantos=0.6)]}},
                sing=None, calls=call(0.6, "CAIU!", "verde"))
    # 7 (intervalo) — na cozinha a Laurinha faz LIMONADA: bebe… e sorri (agora é doce!)
    P[6] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[6], CX, 1.95)),
                chars={LA: per(CX, acts=[A("beber", 0.2, 1.6), A("zum", 1.9, D[6] - 1.95)], holding="limonada")},
                props={}, sing=None, fx=["coracoes"], calls=call(0.3, "LIMONADA!", "amarelo"))
    # 8 "Gostou da careta?" — close no LIMÃO com carinha, que faz careta e pula
    P[7] = dict(bg=JA, cam=cam((0, CX, 2.0, 560), (D[7], CX, 2.15, 560)), chars={},
                props=limao(y=1000, depth=0.7, d=D[7], careta=(0.4,), pulos=(1.4,)), sing=None, calls=call(0.2, "GOSTOU?", "rosa"))
    # 9 "Dá um joinha!" — o Luisinho com o JOINHA acima da cabeça
    P[8] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)), chars={LU: per(CX, acts=[A("bacana", 0.1, D[8] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LU, fx=["estrelas"], calls=[])
    # 10 "Chama o papai e a mamãe" — a mamãe chega… e faz careta também!
    P[9] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[9], CX, 1.808)),
                chars={LA: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[9] - 0.35)]),
                       MA: per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("careta", 0.9, D[9] - 0.95, volta=1)])},
                props={}, sing=LA, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 11 "Pra se inscrever no canal!" — o botão é clicado; a Laurinha aponta
    tc = loc(10, 32.57)
    P[10] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[10], CX, 1.808)),
                 chars={LA: per(CX, acts=[A("point", 0.2, D[10] - 0.25)])},
                 props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                  "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0), k(tc + 0.3, "in", aperta=0.0)]}},
                 sing=LA, fx=["coracoes"], calls=[])
    # 12 "Zum, zum!" — o Luisinho faz o ZUM embaixo do botão (que afunda nos dois "zum")
    z1, z2 = max(0.05, loc(11, 33.29)), loc(11, 35.47)
    P[11] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[11], CX, 1.9)),
                 chars={LU: per(CX, acts=[A("zum", z1, 1.5), A("zum", max(z1 + 1.55, z2 - 0.1), D[11] - max(z1 + 1.55, z2 - 0.1) - 0.05)])},
                 props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                  "keys": [k(0, aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0),
                                           k(z2, "out", aperta=1.0), k(z2 + 0.3, "in", aperta=0.0)]}},
                 sing=LU, fx=["coracoes"], calls=[])
    # 13 "Careta de limão! Tchau!" — a VOVÓ faz a careta e dá tchau
    tl, tt = loc(12, 37.27), loc(12, 38.23)
    P[12] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[12], CX, 1.9)),
                 chars={VO: per(CX, expr="joy", acts=[A("careta", max(0.1, tl - 0.5), tt - max(0.1, tl - 0.5) - 0.05, item="limao"), A("wave", tt, D[12] - tt - 0.05)])},
                 props={}, sing=None, calls=call(tt, "TCHAU!", "amarelo"))
    # 14 "Ui!" — a Laurinha e o LIMÃO acima da cabeça fazem a última careta… e riem
    tu = loc(13, 39.37)
    P[13] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[13], CX, 1.95)),
                 chars={LA: per(CX, acts=[A("careta", max(0.05, tu - 0.3), 1.2, volta=1), A("laugh", tu + 1.0, D[13] - tu - 1.05)])},
                 props=limao(d=D[13], careta=(tu,), pulos=(tu + 1.1,)), sing=LA, calls=call(tu, "UI!", "amarelo"))

    for i, s in enumerate(sc):
        p = P[i]
        s["background"] = p["bg"]
        s.pop("panels", None)
        s.pop("layout", None)
        s["camera"] = {"keys": p["cam"], "beat": s.get("camera", {}).get("beat", {"pulse": 0.0, "bar_zoom": 0.04, "sway": 6, "bounce": 0})}
        s["characters"] = p["chars"]
        s["props"] = p["props"]
        s["fx"] = p.get("fx", [])
        s["callouts"] = p["calls"]
        quem = p["sing"]
        s["sing"] = [{**x, "who": quem} for x in s.get("sing", [])] if quem else []
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

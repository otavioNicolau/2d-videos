"""Roteiro PRÓPRIO do Short 24 "Pão de Queijo" (27/11, mesmo jeito dos Shorts 17–20).

A COZINHA da vovó: ela traz o TABULEIRO fumegando acima da cabeça; a mordida e o fio de queijo ESTICA, estica e não sai
(prop `pao_queijo`, o fio vai na direção de quem puxa); o GATO puxa o fio e leva um susto; "Mais um, vovó!" e o tabuleiro
vai esvaziando… no fim ACABOU e o gato fica com o último. Lugares de verdade; uma da dupla por plano; pés no chão; sem
texto por cima do joinha/botão.

Base: `toonstudio short laurinha/ep24-pao-de-queijo --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh24_pao_de_queijo.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep24-pao-de-queijo-short" / "episode.json"
COZ, SALA, CASA = "plano_cozinha", "plano_sala", "plano_casa_frente"
VO = "vovo"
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


def pao(x, y=990, depth=0.8, d=2.4, esticas=(), solta=None, dir_=-0.22, mordido=1.0, key="p", z=4):
    """o pão de queijo com o FIO que estica nos tempos `esticas` (e volta em `solta`)."""
    ks = [k(0, "step", estica=0.0, dir=dir_, mordido=mordido, vapor=1.0, onda=0.0), k(d, "linear", onda=round(d * 1.5, 2))]
    for t in esticas:
        ks += [k(t, "out", estica=0.45), k(t + 0.5, "out", estica=0.9)]
    if solta is not None:
        ks += [k(solta, "back", estica=0.0)]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def tabuleiro(x, y, depth=0.55, quantos=(1.0, 1.0), d=2.4, key="t", z=4):
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1,
                  "keys": [k(0, "step", quantos=quantos[0], vapor=1.0), k(d, "inout", quantos=quantos[1])]}}


def gato(x, y=1000, depth=0.5, lado=-1.0, assusta=(), miau=(), key="g", z=3):
    ks = [k(0, "step", lado=lado, rabo=0.0, miau=0.0, assusta=0.0), k(3.0, "linear", rabo=4.0)]
    for t in assusta:
        ks += [k(t, "back", assusta=1.0, y=y - 120), k(t + 0.4, "in", assusta=0.0, y=y)]
    for t in miau:
        ks += [k(t, miau=1.0), k(t + 0.4, miau=0.0)]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth, "lado": lado}, "exposure": 1, "keys": ks}}


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 17, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)
    D = [s["duration"] for s in sc]
    P = {}
    UAI = lambda i, tg: call(loc(i, tg), "UAI, UAI!", "laranja")

    # 1 "Pão de queijo, uai, uai!" — a vovó traz o TABULEIRO fumegando acima da cabeça
    P[0] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={VO: per(CX, expr="joy", acts=[A("dance", 0.0, D[0], style="balanco")])},
                props=tabuleiro(CX, 520), sing=None, calls=UAI(0, 1.8))
    # 2 "Estica, estica e não sai!" — o Luisinho morde e o FIO estica… e não sai!
    te, ts = loc(1, 2.51), loc(1, 4.37)
    P[1] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={LU: per(CX - 140, 0.3, acts=[A("puxar", 0.1, D[1] - 0.15)])},
                props=pao(CX + 150, d=D[1], esticas=(te,), dir_=-0.25), sing=LU, calls=call(ts, "E NÃO SAI!", "vermelho"))
    # 3 "Pão de queijo, uai, uai!" — close na Laurinha comendo o pão de queijo
    P[2] = dict(bg=COZ, cam=cam((0, CX, 2.2, 600), (D[2], CX, 2.35, 600)),
                chars={LA: per(CX, acts=[A("eat", 0.2, 1.2), A("laugh", 1.5, D[2] - 1.55)], holding="pao_queijo_mordido")},
                props={}, sing=LA, calls=UAI(2, 6.77))
    # 4 "Mais um, vovó! Vai, vai!" — a Laurinha pede e a vovó chega com o tabuleiro
    P[3] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[3], CX, 1.808)),
                chars={LA: per(CX - 140, 0.3, acts=[A("cheguei", 0.1, 1.2), A("dance", 1.4, D[3] - 1.45, style="festa")]),
                       VO: per(CX + 380, -0.3, depth=0.9, expr="joy", acts=[A("walk", 0.2, 1.0, to_x=CX + 160)])},
                props=tabuleiro(CX + 160, 600, depth=0.45, d=D[3], key="t2", z=5) | {"t2": {**tabuleiro(CX + 160, 600, depth=0.45, d=D[3], key="t2", z=5)["t2"],
                       "keys": [k(0, "step", quantos=1.0, vapor=1.0, x=CX + 380), k(1.2, "inout", x=CX + 160)]}},
                sing=LA, calls=call(loc(3, 7.21), "MAIS UM, VOVÓ!", "rosa"))
    # 5 "Pão de queijo, uai, uai!" — na sala o Luisinho dança com o pão de queijo na mão
    P[4] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={LU: per(CX, acts=[A("dance", 0.0, 1.5, style="cabeca"), A("eat", 1.5, D[4] - 1.55)], holding="pao_queijo")},
                props={}, sing=LU, calls=UAI(4, 11.59))
    # 6 "Estica, estica e não sai!" — o GATO puxa o fio do outro lado… e leva um susto
    te, ts = loc(5, 12.07), loc(5, 14.07)
    P[5] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)),
                chars={LA: per(CX - 160, 0.3, acts=[A("puxar", 0.1, D[5] - 0.15)])},
                props={**pao(CX + 20, depth=0.6, d=D[5], esticas=(te,), solta=ts, dir_=0.25, z=4), **gato(CX + 190, assusta=(ts,))},
                sing=LA, calls=call(ts, "E NÃO SAI!", "vermelho"))
    # 7 "Pão de queijo, uai, uai!" — close no Luisinho: nhac!
    P[6] = dict(bg=COZ, cam=cam((0, CX, 2.2, 600), (D[6], CX, 2.35, 600)),
                chars={LU: per(CX, acts=[A("eat", 0.1, 1.2), A("laugh", 1.4, D[6] - 1.45)], holding="pao_queijo_mordido")},
                props={}, sing=LU, calls=UAI(6, 16.22))
    # 8 "Mais um, vovó! Vai, vai!" — close na vovó dançando com o tabuleiro acima da cabeça (vai esvaziando)
    P[7] = dict(bg=COZ, cam=cam((0, CX, 1.95, 580), (D[7], CX, 2.05, 580)),
                chars={VO: per(CX, expr="joy", acts=[A("dance", 0.0, D[7], style="cabeca")])},
                props=tabuleiro(CX, 520, quantos=(0.8, 0.5), d=D[7]), sing=None, calls=call(loc(7, 16.85), "MAIS UM, VOVÓ!", "rosa"))
    # 9 (intervalo) — a Laurinha dança na cozinha e o gato rebola
    P[8] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)),
                chars={LA: per(CX - 120, 0.3, acts=[A("dance", 0.0, D[8], style="cintura")])},
                props=gato(CX + 170, miau=(0.6, 1.8)), sing=None, fx=["estrelas"], calls=[])
    # 10 (intervalo) — o Luisinho dança e o fio de queijo faz ONDA no ar; fecha com o ZUM
    P[9] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LU: per(CX - 115, 0.3, acts=[A("dance", 0.0, 1.0, style="cabeca"), A("zum", 1.05, D[9] - 1.1)])},
                props=pao(CX + 150, d=D[9], esticas=(0.1,), dir_=-0.25), sing=None, calls=[])
    # 11 "Gostou do pão de queijo?" — close no Luisinho com o pão na mão falando com a criança
    P[10] = dict(bg=COZ, cam=cam((0, CX, 2.2, 600), (D[10], CX, 2.35, 600)),
                 chars={LU: per(CX, acts=[A("apontar_camera", 0.1, D[10] - 0.15)], holding="pao_queijo")}, props={}, sing=LU,
                 calls=call(0.1, "GOSTOU?", "rosa"))
    # 12 "Dá um joinha!" — a Laurinha com o JOINHA acima da cabeça
    P[11] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[11], CX, 1.808)), chars={LA: per(CX, acts=[A("bacana", 0.1, D[11] - 0.15)])},
                 props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                   "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LA, fx=["estrelas"], calls=[])
    # 13 "Chama o papai e a mamãe" — a mamãe entra na cozinha acenando; o Luisinho aponta
    P[12] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[12], CX, 1.808)),
                 chars={LU: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[12] - 0.35)]),
                        "mamae": per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[12] - 0.9)])},
                 props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 14 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e o Luisinho faz o ZUM
    tc, z1, z2 = loc(13, 31.47), loc(13, 32.67), loc(13, 33.55)
    P[13] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[13], CX, 1.9)),
                 chars={LU: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[13] - z1 + 0.05)])},
                 props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                  "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                           k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0),
                                           k(z2, "out", aperta=1.0), k(z2 + 0.3, "in", aperta=0.0)]}},
                 sing=LU, fx=["coracoes"], calls=[])
    # 15 "Pão de queijo! Tchau!" — a Laurinha dá tchau com o pão de queijo na mão
    tt = loc(14, 35.29)
    P[14] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[14], CX, 1.9)),
                 chars={LA: per(CX, acts=[A("dance", 0.0, max(0.4, tt - 0.05), style="festa"), A("wave", tt, D[14] - tt - 0.05)], holding="pao_queijo")},
                 props={}, sing=LA, calls=call(tt, "TCHAU!", "amarelo"))
    # 16 "Uai!" — a vovó olha o tabuleiro VAZIO: acabou! e ri
    P[15] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[15], CX, 1.95)),
                 chars={VO: per(CX, expr="surprised", acts=[A("take", 0.1, 0.8), A("laugh", 1.0, D[15] - 1.05)])},
                 props=tabuleiro(CX, 520, quantos=(0.0, 0.0), d=D[15]), sing=None, calls=call(0.2, "ACABOU!", "vermelho"))
    # 17 (fim) — o GATO ficou com o último pão de queijo: o fio estica até ele, miau!
    P[16] = dict(bg=SALA, cam=cam((0, CX, 1.95, 580), (D[16], CX, 2.05, 580)), chars={},
                 props={**pao(CX - 120, depth=0.6, d=D[16], esticas=(0.5,), dir_=0.25), **gato(CX + 150, depth=0.55, miau=(1.2, 2.6))},
                 sing=None, fx=["coracoes"], calls=call(1.2, "MIAU!", "laranja"))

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
    ELENCO = {"t2": "tabuleiro", "g": "gato", "p": "pao_queijo", "t": "tabuleiro"}
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

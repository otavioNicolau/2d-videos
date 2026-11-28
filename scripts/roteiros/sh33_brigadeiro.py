"""Roteiro PRÓPRIO do Short 33 "Brigadeiro" (27/11, mesmo jeito dos Shorts 17–20).

O MISTÉRIO DO BRIGADEIRO na festa da vovó: a BANDEJA aparece VAZIA acima da cabeça da Laurinha; ela vira DETETIVE com a
LUPA, interroga o vovô Ciço e a criança ("foi você?"), acha as PEGADAS DE CHOCOLATE… era o Luisinho, de boca suja — e ele
guardou o último brigadeiro pra ela. "Divide o seu?" Sala com balões, frente de casa; uma da dupla por plano; pés no
chão; sem texto por cima do joinha/botão.

Base: `toonstudio short laurinha/ep33-brigadeiro --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh33_brigadeiro.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep33-brigadeiro-short" / "episode.json"
SALA, CASA = "plano_sala", "plano_casa_frente"
VC, VO, MA = "vovo_cico", "vovo", "mamae"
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


def bandeja(x=CX, y=430, depth=0.42, quantos=0.0, brilho=0.0, d=3.0, key="bdj", z=4, treme=True):
    ks = [k(0, "step", quantos=quantos, brilho=brilho, treme=0.0)]
    if treme:
        ks.append(k(d, "linear", treme=round(d * 2, 2)))
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def baloes(d, j=0):
    return {f"bal{i}": {"start": {"x": (CX - 230, CX + 230)[i], "y": 520, "z": 1, "depth": 0.35}, "exposure": 1,
                        "keys": [k(0, "step", cor=float((i + j) % 5), balanco=0.0, enche=1.0), k(d, "linear", balanco=round(d, 1))]}
            for i in range(2)}


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 11, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)
    D = [s["duration"] for s in sc]
    P = {}

    # 1 "Brigadeiro! / Quem comeu o brigadeiro?" — a BANDEJA VAZIA acima da cabeça da Laurinha, que pega a LUPA
    tq = loc(0, 2.07)
    P[0] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX, holding="lupa", acts=[A("take", tq - 0.1, 0.8), A("look_around", tq + 0.8, D[0] - tq - 0.85)])},
                props={**bandeja(d=D[0]), **baloes(D[0])}, sing=LA,
                calls=call(loc(0, 0.05), "BRIGADEIRO!", "laranja") + call(tq, "QUEM COMEU?", "vermelho"))
    # 2 "Brigadeiro! / Foi você? Fala primeiro!" — close: a detetive pergunta pra criança
    tf = loc(1, 5.59)
    P[1] = dict(bg=SALA, cam=cam((0, CX, 2.2, 600), (D[1], CX, 2.35, 600)),
                chars={LA: per(CX, holding="lupa", acts=[A("look_around", 0.1, tf - 0.2), A("apontar_camera", tf, D[1] - tf - 0.05)])},
                props={}, sing=LA, calls=call(tf, "FOI VOCÊ?", "roxo"))
    # 3 "Brigadeiro! / Quem comeu o brigadeiro?" — o suspeito: o vovô Ciço (bravo!) e a lupa da Laurinha
    tq = loc(2, 9.17)
    P[2] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={LA: per(CX - 130, 0.3, holding="lupa", acts=[A("sneak", 0.1, 1.0, to_x=CX - 110), A("point", tq, D[2] - tq - 0.05)]),
                       VC: per(CX + 140, -0.3, acts=[A("shake_fist", tq + 0.2, D[2] - tq - 0.25)])},
                props=baloes(D[2], 1), sing=LA, calls=call(tq, "QUEM COMEU?", "vermelho"))
    # 4 "Brigadeiro, brigadeiro!" — a lupa acha as PEGADAS DE CHOCOLATE no chão (brilham)
    P[3] = dict(bg=SALA, cam=cam((0, CX, 2.0, 580), (D[3], CX, 2.1, 580)), chars={},
                props={"peg": {"start": {"x": CX - 250, "y": 1010, "z": 2, "depth": 0.55}, "exposure": 1,
                               "keys": [k(0, "step", n=7.0, lado=1.0, brilho=0.0), k(0.6, "out", brilho=1.0)]}},
                sing=None, calls=call(0.5, "PEGADAS!", "laranja"))
    # 5 "Foi você? Fala primeiro!" — o Luisinho, de BOCA SUJA de chocolate, confessa… e mostra o último brigadeiro
    tp = loc(4, 14.57)
    P[4] = dict(bg=SALA, cam=cam((0, CX, 1.95, 580), (D[4], CX, 2.05, 580)),
                chars={LU: per(CX, chocolate=1.0, holding="brigadeiro", acts=[A("take", 0.1, 0.8), A("entregar", tp - 0.2, D[4] - tp + 0.15)])},
                props={}, sing=LU, calls=call(loc(4, 12.69), "FOI VOCÊ?", "roxo") + call(tp, "GUARDEI PRA VOCÊ!", "rosa"))
    # 6 "E você? Divide o seu?" — a Laurinha come o brigadeiro e pergunta pra criança
    td = loc(5, 17.21)
    P[5] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[5], CX, 1.95)),
                chars={LA: per(CX, holding="brigadeiro_mordido", acts=[A("eat", 0.1, td - 0.2), A("apontar_camera", td, D[5] - td - 0.05)])},
                props=baloes(D[5], 2), sing=LA, calls=call(td, "DIVIDE O SEU?", "rosa"))
    # 7 "Dá um joinha!" — o vovô Ciço com o JOINHA acima da cabeça
    P[6] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)), chars={VC: per(CX, expr="joy", acts=[A("bacana", 0.1, D[6] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=None, fx=["estrelas"], calls=[])
    # 8 "Chama o papai e a mamãe" — a mamãe chega com uma BANDEJA CHEIA acima da cabeça; o Luisinho aponta
    P[7] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)),
                chars={LU: per(CX - 120, 0.3, y=930, chocolate=1.0, acts=[A("point", 0.3, D[7] - 0.35)]),
                       MA: per(CX + 150, -0.3, y=930, expr="joy", acts=[A("wave", 0.3, D[7] - 0.35)])},
                props=bandeja(x=CX + 150, y=410, depth=0.36, quantos=12.0, d=D[7]), sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 9 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e a Laurinha faz o ZUM
    tc, z1, z2 = loc(8, 23.93), loc(8, 24.71), loc(8, 25.57)
    P[8] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[8] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0),
                                          k(z2, "out", aperta=1.0), k(z2 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 10 "Brigadeiro! Tchau!" — a VOVÓ aniversariante com a bandeja CHEIA acima da cabeça dá tchau
    tt = loc(9, 27.15)
    P[9] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={VO: per(CX, expr="joy", acts=[A("dance", 0.0, tt - 0.05, style="balanco"), A("wave", tt, D[9] - tt - 0.05)])},
                props={**bandeja(quantos=12.0, brilho=1.0, d=D[9]), **baloes(D[9], 3)}, sing=None, fx=["coracoes"], calls=call(tt, "TCHAU!", "amarelo"))
    # 11 "Nhac!" — o Luisinho come mais um: NHAC!
    P[10] = dict(bg=SALA, cam=cam((0, CX, 2.0, 580), (D[10], CX, 2.15, 580)),
                 chars={LU: per(CX, chocolate=1.0, holding="brigadeiro", acts=[A("eat", 0.05, 1.0), A("laugh", 1.1, D[10] - 1.15)])},
                 props=baloes(D[10], 4), sing=None, calls=call(0.1, "NHAC!", "laranja"))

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

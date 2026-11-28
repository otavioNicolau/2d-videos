"""Roteiro PRÓPRIO do Short 25 "Polvo de Oito Braços" (27/11, mesmo jeito dos Shorts 17–20).

O FUNDO DO MAR com o POLVO de oito braços: ele acena com todos os braços, faz CONFUSÃO (toca tambor, come pão, penteia o
topete ao mesmo tempo), conta os braços de 1 a 8 e dá o ABRAÇO DE POLVO — "aperta!" (abraço = os dois da dupla podem
aparecer juntos). Peixinhos e bolhas no mar, o siri na praia. Uma da dupla por plano (fora o abraço); pés no chão; sem
texto por cima do joinha/botão.

Base: `toonstudio short laurinha/ep25-polvo-oito-bracos --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh25_polvo_oito_bracos.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep25-polvo-oito-bracos-short" / "episode.json"
MAR, PRAIA = "plano_fundo_mar", "plano_praia"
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


def polvo(x=CX, y=600, depth=0.5, d=3.5, z=2, key="p", **pts):
    """o polvo: `pts` = canal → [(t, valor)…] (tchau, abraco, agita, conta, tambor, pao, pente, cor, boca)."""
    ks = [k(0, "step", onda=0.0, agita=0.0, conta=0.0, abraco=0.0, tambor=0.0, pao=0.0, pente=0.0, tchau=0.0, cor=0.0, boca=0.0),
          k(d, "linear", onda=round(d * 1.2, 2))]
    for c, vs in pts.items():
        ks += [k(t, "out", **{c: float(v)}) for t, v in vs]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def bolhas(d, n=3, j=0):
    return {f"b{i}": {"start": {"x": CX - 220 + 210 * ((i + j) % 3), "y": 1000, "z": 0, "depth": 0.3}, "exposure": 1,
                      "keys": [k(0, "step", y=1000, balanco=0.0), k(d, "linear", y=200, balanco=round(d, 1))]} for i in range(n)}


def peixe(x0, x1, y, d, lado=1.0, key="f", depth=0.4):
    return {key: {"start": {"x": x0, "y": y, "z": 1, "depth": depth, "lado": lado}, "exposure": 1,
                  "keys": [k(0, "step", x=x0, nada=0.0, boca=0.0), k(d, "linear", x=x1, nada=round(d * 4, 1))]}}


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 13, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)
    D = [s["duration"] for s in sc]
    P = {}

    # 1 "Oito braços, oito braços! / Abraço de polvo, aperta!" — o polvo acena… e no "aperta!" abraça a Laurinha
    ta = loc(0, 3.38)
    P[0] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX, 0.15, acts=[A("wave", 0.2, ta - 0.3), A("abraco", ta, D[0] - ta - 0.05)])},
                props={**polvo(d=D[0], tchau=[(0.0, 1.0), (ta - 0.3, 0.0)], abraco=[(ta, 1.0)]), **bolhas(D[0])},
                sing=LA, calls=call(loc(0, 0.0), "OITO BRAÇOS!", "rosa") + call(ta, "APERTA!", "vermelho"))
    # 2 "Oito braços! / Ninguém escapa, que festa!" — CONFUSÃO: o polvo toca tambor, come pão e penteia o topete ao mesmo tempo
    tf = loc(1, 6.84)
    P[1] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[1], CX, 1.95)), chars={},
                props={**polvo(x=CX, y=1000, depth=0.56, d=D[1], tambor=[(0.2, 1.0)], pao=[(0.6, 1.0)], pente=[(1.0, 1.0)], agita=[(tf - 0.4, 1.0)],
                               boca=[(tf, 1.0), (tf + 0.4, 0.0)]),
                       **peixe(CX - 300, CX + 300, 420, D[1], key="f")},
                sing=None, calls=call(tf, "QUE FESTA!", "laranja"))
    # 3 "Oito braços! / Abraço de polvo, aperta!" — agora o Luisinho ganha o abraço de polvo
    ta = loc(2, 10.33)
    P[2] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={LU: per(CX, 0.15, acts=[A("dance", 0.0, ta - 0.1, style="festa"), A("abraco", ta, D[2] - ta - 0.05)])},
                props={**polvo(d=D[2], tchau=[(0.0, 1.0), (ta - 0.3, 0.0)], abraco=[(ta, 1.0)]), **bolhas(D[2], j=1)},
                sing=LU, calls=call(ta, "APERTA!", "vermelho"))
    # 4 "Oito braços! / Ninguém escapa, que festa!" — o polvo dança com os braços ondulando e os peixinhos passam
    tf = loc(3, 13.95)
    P[3] = dict(bg=MAR, cam=cam((0, CX, 1.95, 580), (D[3], CX, 2.05, 580)), chars={},
                props={**polvo(x=CX, y=1000, depth=0.54, d=D[3], tchau=[(0.3, 1.0)], agita=[(tf - 0.3, 1.0)], cor=[(tf, 1.0)]),
                       **peixe(CX + 300, CX - 300, 380, D[3], lado=-1.0, key="f"), **peixe(CX - 320, CX + 260, 520, D[3], key="f2", depth=0.32)},
                sing=None, calls=call(tf, "QUE FESTA!", "laranja"))
    # 5 (intervalo) — o polvo CONTA os braços de 1 a 8 e a Laurinha conta junto apontando
    P[4] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[4], CX, 1.808)),
                chars={LA: per(CX, 0.15, acts=[A("point", 0.1, D[4] - 0.15)])},
                props={**polvo(d=D[4], conta=[(0.2 + 0.4 * i, i + 1) for i in range(8)]), **bolhas(D[4], j=2)},
                sing=None, calls=call(0.2, "1, 2, 3… 8!", "azul"))
    # 6 (intervalo) — o Luisinho dança com o polvo (braços em onda) e fecha com o ZUM
    P[5] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[5], CX, 1.9)),
                chars={LU: per(CX, 0.15, acts=[A("dance", 0.0, 2.3, style="cabeca"), A("zum", 2.4, D[5] - 2.45)])},
                props={**polvo(d=D[5], agita=[(0.5, 0.6)]), **bolhas(D[5])}, sing=None, fx=["estrelas"], calls=[])
    # 7 "Gostou do polvo?" — close no polvo, que pisca, abre a boca e acena
    P[6] = dict(bg=MAR, cam=cam((0, CX, 2.0, 560), (D[6], CX, 2.15, 560)), chars={},
                props={**polvo(x=CX, y=1000, depth=0.58, d=D[6], tchau=[(0.4, 1.0)], boca=[(0.3, 1.0), (0.8, 0.0), (1.2, 1.0), (1.6, 0.0)])},
                sing=None, calls=call(0.2, "GOSTOU?", "rosa"))
    # 8 "Dá um joinha!" — o Luisinho no fundo do mar com o JOINHA acima da cabeça
    P[7] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)), chars={LU: per(CX, acts=[A("bacana", 0.1, D[7] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LU, fx=["estrelas"], calls=[])
    # 9 "Chama o papai e a mamãe" — na praia a mamãe chega acenando; a Laurinha aponta; o siri anda de ladinho
    P[8] = dict(bg=PRAIA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)),
                chars={LA: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[8] - 0.35)]),
                       "mamae": per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[8] - 0.9)])},
                props={"s": {"start": {"x": CX - 20, "y": 1010, "z": 4, "depth": 0.3}, "exposure": 1,
                             "keys": [k(0, "step", anda=0.0, aceno=0.0, x=CX - 60), k(D[8], "linear", anda=6.0, x=CX + 60), k(0.8, "out", aceno=1.0)]}},
                sing=LA, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 10 "Pra se inscrever no canal! Zum," — o botão é clicado e o Luisinho faz o ZUM
    tc, z1 = loc(9, 28.79), loc(9, 29.71)
    P[9] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LU: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[9] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0)]}},
                sing=LU, fx=["coracoes"], calls=[])
    # 11 "…zum!" — a Laurinha faz o ZUM e o polvo muda de cor de alegria
    P[10] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)),
                 chars={LA: per(CX, 0.15, acts=[A("zum", 0.05, 1.5), A("dance", 1.7, D[10] - 1.75, style="festa")])},
                 props={**polvo(d=D[10], cor=[(0.3, 1.0), (1.3, 0.0), (2.2, 1.0)], tchau=[(0.2, 1.0)]), **bolhas(D[10], j=1)},
                 sing=LA, calls=[])
    # 12 "Oito braços! Tchau!" — o polvo dá TCHAU com os oito braços e o Luisinho acena
    tt = loc(11, 35.03)
    P[11] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[11], CX, 1.808)),
                 chars={LU: per(CX, 0.15, acts=[A("dance", 0.0, tt - 0.05, style="cabeca"), A("wave", tt, D[11] - tt - 0.05)])},
                 props={**polvo(d=D[11], tchau=[(tt, 1.0)]), **bolhas(D[11], j=2)}, sing=LU, calls=call(tt, "TCHAU!", "amarelo"))
    # 13 "Abraço!" — o ABRAÇO DE POLVO final na Laurinha e no Luisinho (abraço: os dois juntos)
    ta = max(0.05, loc(12, 36.73))
    P[12] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[12], CX, 1.95)),
                 chars={LA: per(CX - 120, 0.3, depth=0.9, acts=[A("abraco", ta, D[12] - ta - 0.05)]),
                        LU: per(CX + 120, -0.3, depth=0.9, acts=[A("abraco", ta + 0.05, D[12] - ta - 0.1)])},
                 props={**polvo(x=CX, y=760, depth=0.55, d=D[12], abraco=[(ta, 1.0)]), **bolhas(D[12])},
                 sing=None, fx=["coracoes"], calls=call(ta, "ABRAÇO!", "rosa"))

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
    ELENCO = {"b0": "bolha", "b1": "bolha", "b2": "bolha", "f": "peixinho", "f2": "peixinho", "s": "siri", "p": "polvo"}
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

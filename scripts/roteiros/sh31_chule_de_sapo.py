"""Roteiro PRÓPRIO do Short 31 "Chulé de Sapo!" (27/11, mesmo jeito dos Shorts 17–20).

O CHULÉ DO SAPO: no baile ele tira a BOTA e sai a NUVEM DE CHULÉ (carinha de "eca") acima da cabeça; a turma tampa o
nariz, até o GAMBÁ tampa! "Vai lavar o pé!" — banho com sabonete e bolhas; a MEIA SUJA aparece; no fim o sapo pula na
lagoa: PLOFT! Salão, lagoa, banheiro, casa; uma da dupla por plano; pés no chão; sem texto por cima do joinha/botão.

Base: `toonstudio short laurinha/ep31-chule-de-sapo --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh31_chule_de_sapo.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep31-chule-de-sapo-short" / "episode.json"
SALAO, LAG, BAN, CASA = "plano_salao", "plano_lagoa", "plano_banheiro", "plano_casa_frente"
MA = "mamae"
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


def sapo(x=CX + 150, y=1000, depth=0.6, d=3.0, pulos=(), croac=(), key="sapo", z=3, xs=None):
    ks = [k(0, "step", croac=0.0, pulo=0.0, microfone=0.0, lid=0.0, coroa=0.0)]
    for t in pulos:
        ks += [k(t, pulo=0.0), k(t + 0.22, "out", pulo=1.0), k(t + 0.45, "in", pulo=0.0)]
    for t in croac:
        ks += [k(t, croac=0.0), k(t + 0.2, "out", croac=1.0), k(t + 0.5, "in", croac=0.0)]
    if xs:
        ks += [k(t, "inout", x=xx) for t, xx in xs]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth, "lado": -1.0}, "exposure": 1, "keys": ks}}


def nuvem(x, y, d, depth=0.45, key="nv"):
    return {key: {"start": {"x": x, "y": y, "z": 5, "depth": depth}, "exposure": 1,
                  "keys": [k(0, "step", tam=0.4, onda=0.0, cara=1.0), k(0.6, "back", tam=1.0), k(d, "linear", onda=round(d * 2, 2))]}}


def bota(x, d, gira=0.0, key="bota", depth=0.5):
    return {key: {"start": {"x": x, "y": 1010, "z": 4, "depth": depth}, "exposure": 1,
                  "keys": [k(0, "step", gira=0.0, cheiro=1.0, onda=0.0), k(d, "linear", onda=round(d * 2, 2), gira=gira)]}}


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

    # 1 "Que chulé! / Chulé de sapo, ê!" — no baile o SAPO tira a bota: a NUVEM DE CHULÉ sobe e o Luisinho tampa o nariz
    P[0] = dict(bg=SALAO, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LU: per(CX - 115, 0.3, acts=[A("dance", 0.0, 0.8, style="festa"), A("tampar_nariz", 0.9, D[0] - 0.95)])},
                props={**sapo(d=D[0], croac=(loc(0, 3.46),)), **bota(CX + 60, D[0]), **nuvem(CX + 120, 560, D[0])},
                sing=LU, calls=call(loc(0, 0.14), "QUE CHULÉ!", "verde") + call(loc(0, 3.46), "Ê!", "amarelo"))
    # 2 "Que chulé! / Vai lavar o pé!" — na lagoa a Laurinha manda o sapo lavar o pé; a nuvem acima da cabeça dele
    tv = loc(1, 5.46)
    P[1] = dict(bg=LAG, cam=cam((0, CX, 1.808), (D[1], CX, 1.808)),
                chars={LA: per(CX - 115, 0.3, acts=[A("tampar_nariz", 0.1, tv - 0.2), A("point", tv, D[1] - tv - 0.05)])},
                props={**sapo(d=D[1], pulos=(tv + 0.4,)), **nuvem(CX + 150, 560, D[1])}, sing=LA, calls=call(tv, "VAI LAVAR O PÉ!", "azul"))
    # 3 "Que chulé! / Chulé de sapo, ê!" — até o GAMBÁ tampa o nariz!
    P[2] = dict(bg=SALAO, cam=cam((0, CX, 1.95, 580), (D[2], CX, 2.05, 580)), chars={},
                props={"gamba": {"start": {"x": CX, "y": 1010, "z": 3, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, "step", tapa=0.0, rabo=0.0), k(0.6, "out", tapa=1.0), k(D[2], "linear", rabo=3.0)]},
                       **nuvem(CX - 150, 600, D[2], depth=0.35)},
                sing=None, calls=call(0.6, "ATÉ O GAMBÁ!", "roxo"))
    # 4 "Que chulé! / Vai lavar o pé!" — no banheiro o sapo lava o pé com SABONETE e bolhas; o Luisinho aprova
    tp = loc(3, 13.04)
    P[3] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={LU: per(CX - 115, 0.3, acts=[A("tampar_nariz", 0.1, tp - 0.3), A("bacana", tp, D[3] - tp - 0.05)])},
                props={**sapo(d=D[3], pulos=(1.0, 2.2)),
                       "sab": {"start": {"x": CX + 40, "y": 1010, "z": 4, "depth": 0.4}, "exposure": 1,
                               "keys": [k(0, "step", bolhas=1.0, pulo=0.0), k(1.4, pulo=0.0), k(1.6, "out", pulo=1.0), k(1.8, "in", pulo=0.0)]},
                       "bolha": {"start": {"x": CX + 150, "y": 700, "z": 5, "depth": 0.3}, "exposure": 1,
                                 "keys": [k(0, "step", y=800, tam=1.0, balanco=0.0), k(D[3], "linear", y=250, balanco=3.0)]}},
                sing=LU, calls=call(tp, "CHEIROSO!", "verde"))
    # 5 "E o seu pé? Tá cheiroso?" — close na Laurinha brincando com a criança (tampa o nariz e ri)
    tc = loc(4, 16.94)
    P[4] = dict(bg=CASA, cam=cam((0, CX, 2.2, 600), (D[4], CX, 2.35, 600)),
                chars={LA: per(CX, acts=[A("apontar_camera", 0.1, tc - 0.2), A("tampar_nariz", tc, 0.8), A("laugh", tc + 0.9, D[4] - tc - 0.95)])},
                props={}, sing=LA, calls=call(loc(4, 15.62), "E O SEU PÉ?", "rosa"))
    # 6 "Dá um joinha!" — o Luisinho com o JOINHA acima da cabeça
    P[5] = dict(bg=SALAO, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={LU: per(CX, acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LU, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — a mamãe chega… e tampa o nariz!
    P[6] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={LA: per(CX - 120, 0.3, y=930, acts=[A("point", 0.2, D[6] - 0.25)]),
                       MA: per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.7, to_x=CX + 150), A("tampar_nariz", 0.75, D[6] - 0.8)])},
                props={}, sing=LA, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal!" — o botão é clicado; a Laurinha aponta
    tc = loc(7, 23.48)
    P[7] = dict(bg=SALAO, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)), chars={LA: per(CX, acts=[A("point", 0.2, D[7] - 0.25)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0), k(tc + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 "Zum, zum!" — o Luisinho faz o ZUM embaixo do botão
    z1, z2 = loc(8, 24.66), loc(8, 25.52)
    P[8] = dict(bg=SALAO, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={LU: per(CX, acts=[A("zum", max(0.05, z1 - 0.1), 1.5), A("dance", 1.8, D[8] - 1.85, style="festa")])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.25, "in", aperta=0.0),
                                          k(z2, "out", aperta=1.0), k(z2 + 0.3, "in", aperta=0.0)]}},
                sing=LU, fx=["coracoes"], calls=[])
    # 10 "Que chulé!" — a virada: o sapo calçou a MEIA SUJA… e o chulé voltou! o Luisinho tampa o nariz
    P[9] = dict(bg=SALAO, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LU: per(CX - 115, 0.3, acts=[A("take", 0.5, 0.8), A("tampar_nariz", 1.4, D[9] - 1.45)])},
                props={**sapo(d=D[9], croac=(1.2,)),
                       "meia": {"start": {"x": CX + 30, "y": 1010, "z": 4, "depth": 0.4}, "exposure": 1,
                                "keys": [k(0, "step", suja=1.0, onda=0.0, cor=2.0), k(D[9], "linear", onda=round(D[9] * 2, 2))]},
                       **nuvem(CX + 140, 560, D[9])},
                sing=LU, calls=call(loc(9, 28.14), "QUE CHULÉ!", "verde"))
    # 11 "Tchau! Ploft!" — a Laurinha dá tchau e o sapo pula na lagoa: PLOFT! (e lava o pé de vez)
    tf = max(0.3, loc(10, 31.6))
    P[10] = dict(bg=LAG, cam=cam((0, CX, 1.808), (D[10], CX, 1.95)),
                 chars={LA: per(CX - 115, 0.3, acts=[A("wave", 0.05, tf + 0.6), A("laugh", tf + 0.8, 1.6), A("zum", tf + 2.6, D[10] - tf - 2.65)])},
                 props={**sapo(d=D[10], pulos=(tf - 0.3,), croac=(tf + 1.5, tf + 3.0), xs=[(tf - 0.3, CX + 150), (tf, CX + 160)]),
                        "poca": {"start": {"x": CX + 160, "y": 1030, "z": 2, "depth": 0.45}, "exposure": 1,
                                 "keys": [k(0, "step", splash=0.0), k(tf, splash=0.0), k(tf + 0.6, "out", splash=1.0)]}},
                 sing=LA, fx=["estrelas"], calls=call(0.1, "TCHAU!", "amarelo") + call(tf, "PLOFT!", "azul"))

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
    ELENCO = {"poca": "poca"}
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

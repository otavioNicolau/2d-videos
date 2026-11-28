"""Roteiro PRÓPRIO do Short 22 "Roda, Rodinha!" (27/11, mesmo jeito dos Shorts 17–20).

A RODA que gira e quem fica tonto CAI: a Laurinha e o Luisinho giram (dança "roda") com os bichinhos da roda — os
GRILOS no jardim, o SAPO na lagoa, o PATO, o TATU-BOLA no campo — e no "cai!" todo mundo cai sentadinho. No intervalo
chega o ELEFANTE: a tela treme e cai todo mundo. Lugares de verdade; uma da dupla por plano; pés no chão; sem texto por
cima do joinha/botão.

Base: `toonstudio short laurinha/ep22-roda-rodinha --partes "refrao#4" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh22_roda_rodinha.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep22-roda-rodinha-short" / "episode.json"
JA, LAG, CAMPO, CASA = "plano_jardim", "plano_lagoa", "plano_campo", "plano_casa_frente"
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


def bicho(id_, x, y=990, depth=0.45, lado=1.0, pulos=(), cai=None, extra=None, key=None, z=3):
    ks = [k(0, "step", pulo=0.0, **({"cai": 0.0} if cai is not None else {}), **(extra or {}))]
    for t in pulos:
        ks += [k(t, pulo=0.0), k(t + 0.22, "out", pulo=1.0), k(t + 0.45, "in", pulo=0.0)]
    if cai is not None:
        ks += [k(cai - 0.05, cai=0.0), k(cai + 0.25, "out", cai=1.0)]
    return {key or id_: {"start": {"x": x, "y": y, "z": z, "depth": depth, "lado": lado}, "exposure": 1, "keys": ks}}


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

    # 1 "Roda, rodinha! / Gira, gira, vai!" — no jardim a Laurinha gira na roda com os dois GRILOS pulando
    tv = loc(0, 3.01)
    P[0] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX, acts=[A("dance", 0.0, D[0], style="roda")])},
                props={**bicho("grilo", CX - 190, depth=0.4, pulos=(0.4, 1.4, 2.4), key="g1"), **bicho("grilo", CX + 190, depth=0.4, lado=-1.0, pulos=(0.9, 1.9), key="g2")},
                sing=LA, calls=call(loc(0, 2.09), "GIRA, GIRA, VAI!", "verde"))
    # 2 "Roda, rodinha! / Quem tá tonto cai!" — na lagoa o Luisinho e o SAPO giram… e no "cai!" caem sentadinhos
    tc = loc(1, 5.69)
    P[1] = dict(bg=LAG, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={LU: per(CX - 100, 0.3, acts=[A("dance", 0.0, tc - 0.05, style="roda"), A("sit", tc, D[1] - tc - 0.05)])},
                props=bicho("sapo", CX + 160, lado=-1.0, depth=0.55, pulos=(0.5, 1.5), extra={"croac": 0.0, "lid": 0.0}),
                sing=LU, calls=call(tc, "CAI!", "vermelho"))
    # 3 "Roda, rodinha! / Gira, gira, vai!" — close na Laurinha girando e rindo
    P[2] = dict(bg=JA, cam=cam((0, CX, 2.2, 600), (D[2], CX, 2.35, 600)),
                chars={LA: per(CX, acts=[A("dance", 0.0, D[2] - 0.9, style="roda"), A("laugh", D[2] - 0.85, 0.8)])},
                props={}, sing=LA, calls=call(loc(2, 7.99), "GIRA, GIRA!", "verde"))
    # 4 "Roda, rodinha! / Quem tá tonto cai!" — no campo o Luisinho e o PATO; o TATU-BOLA tonto cai
    tc = loc(3, 11.53)
    P[3] = dict(bg=CAMPO, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={LU: per(CX - 140, 0.3, acts=[A("dance", 0.0, tc - 0.05, style="roda"), A("sit", tc, D[3] - tc - 0.05)])},
                props={**bicho("pato", CX + 140, lado=-1.0, depth=0.5, pulos=(0.4, 1.3), extra={"quem": 0.0, "asas": 1.0}),
                       **bicho("tatu", CX + 60, y=1000, depth=0.32, cai=tc, z=4)},
                sing=LU, calls=call(tc, "QUEM TÁ TONTO CAI!", "vermelho"))
    # 5 (intervalo) — chega o ELEFANTE: a tela treme… e a Laurinha cai sentada rindo
    tb = 1.4
    P[4] = dict(bg=CAMPO, cam=cam((0, CX, 1.808), (D[4], CX, 1.808)), shake=[{"t": tb, "dur": 0.4, "amp": 22.0}],
                chars={LA: per(CX - 160, 0.3, acts=[A("dance", 0.0, tb, style="festa"), A("sit", tb + 0.05, 1.0), A("laugh", tb + 1.1, D[4] - tb - 1.15)])},
                props=bicho("elefante", CX + 130, y=960, depth=0.45, lado=-1.0, pulos=(tb - 0.3,), extra={"tromba": 1.0}),
                sing=None, calls=call(tb, "BUUUM!", "laranja"))
    # 6 "Gostou da roda?" — close na Laurinha falando com a criança
    P[5] = dict(bg=JA, cam=cam((0, CX, 2.2, 600), (D[5], CX, 2.35, 600)),
                chars={LA: per(CX, acts=[A("apontar_camera", 0.1, D[5] - 0.15)])}, props={}, sing=LA, calls=call(0.1, "GOSTOU?", "rosa"))
    # 7 "Dá um joinha!" — o Luisinho com o JOINHA acima da cabeça
    P[6] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)), chars={LU: per(CX, acts=[A("bacana", 0.1, D[6] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LU, fx=["estrelas"], calls=[])
    # 8 "Chama o papai e a mamãe" — a mamãe chega acenando; a Laurinha aponta
    P[7] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)),
                chars={LA: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[7] - 0.35)]),
                       "mamae": per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[7] - 0.9)])},
                props={}, sing=LA, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 9 "Pra se inscrever no canal! Zum," — o botão é clicado e o Luisinho faz o ZUM
    tc, z1 = loc(8, 23.11), loc(8, 23.98)
    P[8] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={LU: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[8] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0)]}},
                sing=LU, fx=["coracoes"], calls=[])
    # 10 "…zum! Roda, rodinha! Tchau!" — a Laurinha gira com os grilos e dá TCHAU
    tt = loc(9, 26.97)
    P[9] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[9], CX, 1.808)),
                chars={LA: per(CX, acts=[A("dance", 0.0, tt - 0.05, style="roda"), A("wave", tt, D[9] - tt - 0.05)])},
                props={**bicho("grilo", CX - 190, depth=0.4, pulos=(0.5, 1.5), key="g1"), **bicho("grilo", CX + 190, depth=0.4, lado=-1.0, pulos=(1.0, 2.0), key="g2")},
                sing=LA, calls=call(tt, "TCHAU!", "amarelo"))
    # 11 "Ê!" — o Luisinho levanta a mão no "Ê!" e o PATO bate as asas
    P[10] = dict(bg=LAG, cam=cam((0, CX, 1.808), (D[10], CX, 1.95)),
                 chars={LU: per(CX - 120, 0.3, acts=[A("cheguei", 0.05, 1.0), A("zum", 1.1, D[10] - 1.15)])},
                 props=bicho("pato", CX + 160, lado=-1.0, depth=0.5, pulos=(0.1, 1.0), extra={"quem": 1.0, "asas": 1.0}),
                 sing=LU, calls=call(0.05, "Ê!", "amarelo"))
    # 12 (fim) — o ELEFANTE dança com a tromba pra cima e o Luisinho dança junto
    P[11] = dict(bg=CAMPO, cam=cam((0, CX, 1.808), (D[11], CX, 1.808)),
                 chars={LU: per(CX - 160, 0.3, acts=[A("dance", 0.0, D[11], style="cabeca")])},
                 props=bicho("elefante", CX + 130, y=960, depth=0.45, lado=-1.0, pulos=(0.3, 1.3, 2.3), extra={"tromba": 1.0}),
                 sing=None, fx=["estrelas"], calls=[])
    # 13 (fim) — todo mundo tontinho: a Laurinha gira e cai sentada, os grilos caem
    P[12] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[12], CX, 1.95)),
                 chars={LA: per(CX, acts=[A("dance", 0.0, 1.2, style="roda"), A("sit", 1.25, D[12] - 1.3)])},
                 props={**bicho("grilo", CX - 190, depth=0.4, cai=1.2, key="g1"), **bicho("grilo", CX + 190, depth=0.4, lado=-1.0, cai=1.35, key="g2")},
                 sing=None, fx=["estrelas"], calls=call(1.3, "TONTINHA!", "roxo"))

    for i, s in enumerate(sc):
        p = P[i]
        s["background"] = p["bg"]
        s.pop("panels", None)
        s.pop("layout", None)
        s["camera"] = {"keys": p["cam"], "beat": s.get("camera", {}).get("beat", {"pulse": 0.0, "bar_zoom": 0.04, "sway": 6, "bounce": 0})}
        if p.get("shake"):
            s["camera"]["shake"] = p["shake"]
        s["characters"] = p["chars"]
        s["props"] = p["props"]
        s["fx"] = p.get("fx", [])
        s["callouts"] = p["calls"]
        quem = p["sing"]
        s["sing"] = [{**x, "who": quem} for x in s.get("sing", [])] if quem else []
    ELENCO = {"g1": "grilo", "g2": "grilo", "sapo": "sapo", "pato": "pato", "tatu": "tatu", "elefante": "elefante"}
    for s in sc:                                           # bichos da roda que o clipe não tinha com esse nome
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

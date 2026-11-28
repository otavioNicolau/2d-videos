"""Roteiro PRÓPRIO do Short 23 "Pula, Coelhinho!" (27/11, mesmo jeito dos Shorts 17–20).

A CAÇA AOS OVINHOS com o COELHINHO da Páscoa: ele pula pelo jardim e pelo campo deixando ovinhos; "Cadê o ovinho?" — o
ovinho está EM CIMA DA CABEÇA do Luisinho (objeto acima da cabeça), atrás do sofá, no chapéu do vovô; quem acha, o ovinho
BRILHA e vai para a CESTA. No fim o coelhinho dá "Hop!" e a cesta está cheia. Lugares de verdade; uma da dupla por
plano; pés no chão; sem texto por cima do joinha/botão.

Base: `toonstudio short laurinha/ep23-pula-coelhinho --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh23_pula_coelhinho.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep23-pula-coelhinho-short" / "episode.json"
JA, CAMPO, SALA, COZ, CASA = "plano_jardim", "plano_campo", "plano_sala", "plano_cozinha", "plano_casa_frente"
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


def coelho(x, y=990, depth=0.55, lado=1.0, pulos=(), xs=None, ovo=0.0, key="c", z=3):
    ks = [k(0, "step", pulo=0.0, ovo=ovo, nariz=0.0, orelha=0.0)]
    for t in pulos:
        ks += [k(t, pulo=0.0), k(t + 0.18, "out", pulo=1.0), k(t + 0.36, "in", pulo=0.0)]
    ks += [k(0.0, "step", orelha=0.0), k(4.0, "linear", orelha=6.0)]
    for t in (0.5, 1.5, 2.5, 3.5):
        ks += [k(t, nariz=1.0), k(t + 0.15, nariz=0.0)]
    if xs:
        ks += [k(t, "linear", x=xx) for t, xx in xs]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth, "lado": lado}, "exposure": 1, "keys": ks}}


def ovinho(x, y, cor=0.0, depth=0.35, pulos=(), achou=None, key="o1", z=4):
    ks = [k(0, "step", cor=cor, pulo=0.0, achou=0.0)]
    for t in pulos:
        ks += [k(t, pulo=0.0), k(t + 0.2, "out", pulo=1.0), k(t + 0.4, "in", pulo=0.0)]
    if achou is not None:
        ks += [k(achou - 0.05, achou=0.0), k(achou + 0.25, "back", achou=1.0)]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": round(depth * 2.6, 3)}, "exposure": 1, "keys": ks}}   # ovinho visível


def cesta(x, y=1000, depth=0.42, cheia=(1.0, 1.0), d=4.0, key="cesta", z=4):
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": round(depth * 1.6, 3)}, "exposure": 1,
                  "keys": [k(0, "step", cheia=cheia[0]), k(d, "inout", cheia=cheia[1])]}}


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

    # 1 "Pula, coelhinho! / Pula, pula, vai!" — no jardim o COELHINHO pula e a Laurinha pula junto no "vai!"
    tv = loc(0, 2.72)
    P[0] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX - 150, 0.3, acts=[A("dance", 0.0, tv - 0.1, style="festa"), A("jump", tv, 0.8)])},
                props=coelho(CX + 150, lado=-1.0, pulos=[loc(0, w) for w in (0.06, 1.6, 2.34, 2.72)]),
                sing=LA, calls=call(loc(0, 0.06), "PULA, COELHINHO!", "rosa"))
    # 2 "Pula, coelhinho! / Cadê o ovinho? Ai, ai!" — o Luisinho procura… e o OVINHO está em cima da cabeça dele!
    tcd, tai = loc(1, 4.76), loc(1, 5.96)
    P[1] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={LU: per(CX, acts=[A("look_around", tcd, tai - tcd), A("take", tai, D[1] - tai - 0.05)])},
                props=ovinho(CX, 470, cor=1.0, depth=0.42, pulos=(tai,), achou=tai + 0.3),
                sing=LU, calls=call(tcd, "CADÊ O OVINHO?", "roxo") + call(tai, "AI, AI!", "vermelho"))
    # 3 "Pula, coelhinho! / Pula, pula, vai!" — no campo o coelhinho atravessa pulando e deixa ovinhos; a Laurinha corre atrás
    P[2] = dict(bg=CAMPO, cam=cam((0, CX - 60, 1.808), (D[2], CX + 60, 1.808)),
                chars={LA: per(CX - 200, 0.4, acts=[A("run", 0.2, D[2] - 0.3, to_x=CX - 120)])},
                props={**coelho(CX + 20, pulos=(0.2, 0.9, 1.6, 2.3, 3.0), xs=[(0.2, CX + 20), (D[2] - 0.2, CX + 200)]),
                       **ovinho(CX - 20, 1010, cor=2.0, pulos=(1.2,), key="o1"), **ovinho(CX + 110, 1010, cor=3.0, pulos=(2.4,), key="o2")},
                sing=LA, calls=call(loc(2, 8.96), "PULA, PULA, VAI!", "verde"))
    # 4 "Pula, coelhinho! / Cadê o ovinho? Ai, ai!" — na sala o ovinho pula de trás do sofá e brilha: achou!
    tcd, tai = loc(3, 11.84), loc(3, 12.96)
    P[3] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={LU: per(CX - 120, 0.3, acts=[A("look_around", 0.1, tai - 0.2), A("cheguei", tai, D[3] - tai - 0.05)])},
                props=ovinho(CX + 150, 1000, cor=4.0, depth=0.4, pulos=(tai - 0.2,), achou=tai),
                sing=LU, calls=call(tcd, "CADÊ O OVINHO?", "roxo") + call(tai, "ACHOU!", "amarelo"))
    # 5 (intervalo) — na cozinha a Laurinha guarda os ovinhos na CESTA, que vai enchendo
    P[4] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={LA: per(CX - 130, 0.3, acts=[A("take", 0.3, 1.0), A("dance", 1.4, D[4] - 1.45, style="cabeca")])},
                props={**cesta(CX + 150, cheia=(0.2, 0.8), d=D[4]), **ovinho(CX + 40, 560, cor=0.0, depth=0.3, pulos=(0.5, 1.5), key="o3")},
                sing=None, fx=["estrelas"], calls=[])
    # 6 (intervalo) — o vovô com um OVINHO no chapéu (acima da cabeça) ri e dança
    P[5] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[5], CX, 1.95)),
                chars={"vovozinho": per(CX, expr="joy", acts=[A("dance", 0.0, D[5], style="balanco")])},
                props=ovinho(CX, 440, cor=2.0, depth=0.4, pulos=(1.0, 2.5), achou=3.0, key="o4"),
                sing=None, calls=call(0.5, "NO CHAPÉU DO VOVÔ!", "laranja"))
    # 7 "Gostou do coelhinho?" — close no coelhinho mexendo o narizinho
    P[6] = dict(bg=JA, cam=cam((0, CX, 2.1, 600), (D[6], CX, 2.2, 600)), chars={},
                props=coelho(CX, y=1010, depth=0.6, ovo=1.0), sing=None, calls=call(0.1, "GOSTOU?", "rosa"))
    # 8 "Dá um joinha!" — o Luisinho com o JOINHA acima da cabeça
    P[7] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)), chars={LU: per(CX, acts=[A("bacana", 0.1, D[7] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LU, fx=["estrelas"], calls=[])
    # 9 "Chama o papai e a mamãe" — a mamãe chega acenando; o Luisinho aponta
    P[8] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)),
                chars={LU: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[8] - 0.35)]),
                       "mamae": per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[8] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 10 "Pra se inscrever no canal! Zum," — o botão é clicado e a Laurinha faz o ZUM
    tc, z1 = loc(9, 29.64), loc(9, 30.9)
    P[9] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[9] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 11 "…zum!" — o Luisinho faz o ZUM e o coelhinho pula ao lado
    z2 = loc(10, 31.46)
    P[10] = dict(bg=CAMPO, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)),
                 chars={LU: per(CX - 140, 0.3, acts=[A("zum", max(0.05, z2 - 0.1), 1.5), A("dance", 1.7, D[10] - 1.75, style="festa")])},
                 props=coelho(CX + 150, lado=-1.0, pulos=(z2, z2 + 1.0)), sing=LU, calls=call(z2, "ZUM!", "amarelo"))
    # 12 "Pula, coelhinho! Tchau! Hop!" — a Laurinha dá tchau com a CESTA cheia; o coelhinho dá o último "Hop!"
    tt, th = loc(11, 36.34), loc(11, 36.86)
    P[11] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[11], CX, 1.808)),
                 chars={LA: per(CX - 150, 0.3, acts=[A("dance", 0.0, tt - 0.05, style="festa"), A("wave", tt, D[11] - tt - 0.05)])},
                 props={**coelho(CX + 150, lado=-1.0, pulos=(0.4, 1.4, th)), **cesta(CX, y=1040, depth=0.38, z=5)},
                 sing=LA, calls=call(tt, "TCHAU!", "amarelo") + call(th, "HOP!", "rosa"))
    # 13 (fim) — o coelhinho e a cesta cheia: os ovinhos pulam e brilham
    P[12] = dict(bg=JA, cam=cam((0, CX, 1.95, 580), (D[12], CX, 2.05, 580)), chars={},
                 props={**coelho(CX - 120, depth=0.55, ovo=1.0, pulos=(0.6, 1.8)), **cesta(CX + 140, y=1020, depth=0.45, z=4),
                        **ovinho(CX + 100, 830, cor=1.0, depth=0.3, pulos=(0.3, 1.3), achou=0.4, key="o5"),
                        **ovinho(CX + 190, 840, cor=3.0, depth=0.3, pulos=(0.8, 1.9), achou=0.9, key="o6")},
                 sing=None, fx=["estrelas"], calls=[])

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
    ELENCO = {"o3": "ovinho", "o4": "ovinho", "o5": "ovinho", "o6": "ovinho", "c": "coelhinho", "cesta": "cesta", "o1": "ovinho", "o2": "ovinho"}
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

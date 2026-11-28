"""Roteiro PRÓPRIO do Short 26 "Gelatina!" (27/11, mesmo jeito dos Shorts 17–20).

A GELATINA da vovó (vermelhinha, com carinha) TREME — e quem olha treme junto (dança "treme"): "ninguém fica firme!".
Ela cria perninhas e sai andando pela cozinha, fica MOLINHA, CONGELA (azul) e no fim dá tchau tremendo; o gato não
resiste. Gelatina acima da cabeça / ao lado; lugares de verdade (cozinha, sala, jardim); uma da dupla por plano; pés
no chão; sem texto por cima do joinha/botão.

Base: `toonstudio short laurinha/ep26-gelatina --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh26_gelatina.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep26-gelatina-short" / "episode.json"
COZ, SALA, JA, CASA = "plano_cozinha", "plano_sala", "plano_jardim", "plano_casa_frente"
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


def gel(x=CX + 150, y=1000, depth=0.5, d=3.2, treme=1.0, z=4, key="g", anda=None, **pts):
    """a gelatina: `pts` = canal → [(t, v)…] (mole, congela, pernas, boca, lid, olha); `anda` = [(t, x)…]."""
    ks = [k(0, "step", fase=0.0, treme=treme, mole=0.0, congela=0.0, pernas=0.0, anda=0.0, prato=1.0, boca=0.0, lid=0.0, olha=0.0),
          k(d, "linear", fase=round(d * 2.6, 2))]
    for c, vs in pts.items():
        ks += [k(t, "out", **{c: float(v)}) for t, v in vs]
    if anda:
        ks += [k(anda[0][0], "step", pernas=1.0)] + [k(t, "linear", x=xx, anda=round(t * 3, 2)) for t, xx in anda]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def gato(x, y=1000, depth=0.5, lado=-1.0, assusta=(), miau=(), key="c", z=3):
    ks = [k(0, "step", lado=lado, rabo=0.0, miau=0.0, assusta=0.0), k(3.0, "linear", rabo=4.0)]
    for t in assusta:
        ks += [k(t, "back", assusta=1.0, y=y - 120), k(t + 0.4, "in", assusta=0.0, y=y)]
    for t in miau:
        ks += [k(t, miau=1.0), k(t + 0.4, miau=0.0)]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth, "lado": lado}, "exposure": 1, "keys": ks}}


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 12, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)
    D = [s["duration"] for s in sc]
    P = {}

    # 1 "Gelatina, gelatina! / Treme, treme, treme!" — a gelatina ACIMA DA CABEÇA da Laurinha (no pratinho) treme… e ela treme junto
    tt = loc(0, 1.84)
    P[0] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX, acts=[A("dance", 0.0, tt - 0.05, style="festa"), A("dance", tt, D[0] - tt, style="treme")])},
                props=gel(x=CX, y=470, depth=0.42, d=D[0], boca=[(0.6, 0.8), (1.2, 0.0)]), sing=LA,
                calls=call(loc(0, 0.56), "GELATINA!", "vermelho") + call(tt, "TREME, TREME!", "rosa"))
    # 2 "Gelatina, gelatina! / Ninguém fica firme!" — na cozinha o Luisinho olha pra ela… e treme também
    tf = loc(1, 5.11)
    P[1] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={LU: per(CX - 140, 0.3, acts=[A("look_around", 0.1, tf - 0.2), A("dance", tf, D[1] - tf, style="treme")])},
                props=gel(d=D[1], olha=[(0.2, -1.0)], boca=[(tf, 0.8)]), sing=LU, calls=call(tf, "NINGUÉM FICA FIRME!", "laranja"))
    # 3 "Gelatina, gelatina! / Treme, treme, treme!" — a gelatina cria PERNINHAS e sai andando pela cozinha
    P[2] = dict(bg=COZ, cam=cam((0, CX - 40, 1.808), (D[2], CX + 40, 1.808)), chars={},
                props=gel(x=CX - 150, depth=0.55, d=D[2], anda=[(0.4, CX - 150), (D[2] - 0.1, CX + 150)], boca=[(0.5, 1.0)]),
                sing=None, calls=call(loc(2, 8.29), "TREME, TREME, TREME!", "rosa"))
    # 4 "Gelatina, gelatina! / Ninguém fica firme!" — a VOVÓ treme de rir e o gato treme junto
    tf = loc(3, 11.54)
    P[3] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[3], CX, 1.808)),
                chars={VO: per(CX - 140, 0.3, expr="joy", acts=[A("laugh", 0.1, tf - 0.15), A("dance", tf, D[3] - tf, style="treme")])},
                props={**gel(x=CX + 60, y=1010, depth=0.38, d=D[3], z=5), **gato(CX + 190, assusta=(tf,))},
                sing=None, calls=call(tf, "NINGUÉM FICA FIRME!", "laranja"))
    # 5 (intervalo) — a gelatina fica MOLINHA (esparrama) e a Laurinha agacha molinha também
    P[4] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={LA: per(CX - 140, 0.3, acts=[A("sit", 0.6, 1.5), A("dance", 2.2, D[4] - 2.25, style="treme")])},
                props=gel(d=D[4], mole=[(0.5, 1.0), (2.0, 0.0)]), sing=None, calls=call(0.5, "MOLINHA!", "rosa"))
    # 6 (intervalo) — no jardim a gelatina CONGELA (azul) e o Luisinho vira estátua; depois descongela e o ZUM
    P[5] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[5], CX, 1.9)),
                chars={LU: per(CX - 140, 0.3, acts=[A("estatua", 0.6, 1.4), A("zum", 2.2, D[5] - 2.25)])},
                props=gel(d=D[5], treme=0.0, congela=[(0.5, 1.0), (2.0, 0.0)], lid=[(0.5, 1.0), (2.0, 0.0)]), sing=None,
                calls=call(0.5, "CONGELOU!", "azul"))
    # 7 "Gostou da gelatina?" — close na gelatina, que olha pra criança e abre a boca
    P[6] = dict(bg=COZ, cam=cam((0, CX, 2.0, 560), (D[6], CX, 2.15, 560)), chars={},
                props=gel(x=CX, y=1000, depth=0.62, d=D[6], boca=[(0.3, 1.0), (0.8, 0.0), (1.2, 1.0)]), sing=None,
                calls=call(0.2, "GOSTOU?", "rosa"))
    # 8 "Dá um joinha!" — a Laurinha com o JOINHA acima da cabeça
    P[7] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)), chars={LA: per(CX, acts=[A("bacana", 0.1, D[7] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LA, fx=["estrelas"], calls=[])
    # 9 "Chama o papai e a mamãe" — a mamãe chega acenando; o Luisinho aponta
    P[8] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)),
                chars={LU: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[8] - 0.35)]),
                       "mamae": per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[8] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 10 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e a Laurinha faz o ZUM
    tc, z1, z2 = loc(9, 27.7), loc(9, 28.27), loc(9, 28.7)
    P[9] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[9] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.25, "in", aperta=0.0), k(z2, "out", aperta=1.0), k(z2 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 11 "Gelatina! Tchau! Tremeu!" — a gelatina dá tchau e o Luisinho treme no "tremeu!"
    tt, tr = loc(10, 31.23), loc(10, 31.77)
    P[10] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)),
                 chars={LU: per(CX - 140, 0.3, acts=[A("wave", tt - 0.1, tr - tt), A("dance", tr, D[10] - tr, style="treme")])},
                 props=gel(d=D[10], boca=[(tt, 1.0), (tt + 0.4, 0.0)]), sing=LU, calls=call(tt, "TCHAU!", "amarelo") + call(tr, "TREMEU!", "rosa"))
    # 12 (fim) — o GATO cheira a gelatina… ela treme e ele leva um susto: miau!
    P[11] = dict(bg=COZ, cam=cam((0, CX, 1.95, 580), (D[11], CX, 2.05, 580)), chars={},
                 props={**gel(x=CX - 110, depth=0.55, d=D[11], boca=[(1.0, 1.0)]), **gato(CX + 140, depth=0.55, assusta=(1.0,), miau=(1.6,))},
                 sing=None, calls=call(1.0, "MIAU!", "laranja"))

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

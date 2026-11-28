"""Roteiro PRÓPRIO do Short 29 "Mamãe Querida" (27/11, mesmo jeito dos Shorts 17–20).

DIA DAS MÃES: a MAMÃE é a estrela. A Laurinha corre até ela na porta e manda um beijo ("te amo, mamãe!"), o ABRAÇO no
"vem cá, um abraço, vem!" (abraço = interação), o Luisinho também dá beijo e abraço; corações por todo lado. No fim a
mamãe e a Laurinha dão tchau juntas e o último "te amo!" é um abraço. Lugares de verdade; pés no chão; sem texto por
cima do joinha/botão.

Base: `toonstudio short laurinha/ep29-mamae-querida --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh29_mamae_querida.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep29-mamae-querida-short" / "episode.json"
JA, SALA, CASA = "plano_jardim", "plano_sala", "plano_casa_frente"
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
    MAE = lambda x, turn, acts, **kw: per(x, turn, expr="joy", acts=acts, **kw)

    # 1 "Mamãe querida! / Te amo, mamãe!" — na porta de casa a Laurinha chega correndo e manda um BEIJO para a mamãe
    tb = loc(0, 2.3)
    P[0] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX - 330, 0.4, y=930, acts=[A("run", 0.1, 1.2, to_x=CX - 140), A("beijo", tb, D[0] - tb - 0.05)]),
                       MA: MAE(CX + 150, -0.3, [A("wave", 0.3, tb - 0.4), A("laugh", tb + 0.4, D[0] - tb - 0.45)], y=930)},
                props={}, sing=LA, fx=["coracoes"], calls=call(loc(0, 0.74), "MAMÃE QUERIDA!", "rosa") + call(tb, "TE AMO, MAMÃE!", "vermelho"))
    # 2 "Mamãe querida! / Vem cá, um abraço, vem!" — no jardim: o ABRAÇO
    ta = loc(1, 6.38)
    P[1] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[1], CX, 1.95)),
                chars={LA: per(CX - 120, 0.3, acts=[A("dance", 0.0, ta - 0.4, style="festa"), A("abraco", ta - 0.3, D[1] - ta + 0.25)]),
                       MA: MAE(CX + 120, -0.3, [A("abraco", ta - 0.25, D[1] - ta + 0.2)])},
                props={}, sing=LA, fx=["coracoes"], calls=call(ta, "UM ABRAÇO!", "rosa"))
    # 3 "Mamãe querida! / Te amo, mamãe!" — na sala o Luisinho manda um BEIJO para a mamãe
    tb = loc(2, 9.38)
    P[2] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={LU: per(CX - 140, 0.3, acts=[A("dance", 0.0, tb - 0.05, style="cabeca"), A("beijo", tb, D[2] - tb - 0.05)]),
                       MA: MAE(CX + 150, -0.3, [A("sorriso", 0.2, D[2] - 0.25)])},
                props={}, sing=LU, fx=["coracoes"], calls=call(tb, "TE AMO, MAMÃE!", "vermelho"))
    # 4 "Mamãe querida! / Vem cá, um abraço, vem!" — e o ABRAÇO do Luisinho
    ta = loc(3, 13.46)
    P[3] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[3], CX, 1.95)),
                chars={LU: per(CX - 120, 0.3, acts=[A("abraco", max(0.1, ta - 0.4), D[3] - max(0.1, ta - 0.4) - 0.05)]),
                       MA: MAE(CX + 120, -0.3, [A("abraco", max(0.15, ta - 0.35), D[3] - max(0.15, ta - 0.35) - 0.05)])},
                props={}, sing=LU, fx=["coracoes"], calls=call(ta, "VEM CÁ!", "rosa"))
    # 5 "Gostou da mamãe?" — close na mamãe sorrindo para a criança
    P[4] = dict(bg=CASA, cam=cam((0, CX, 2.2, 600), (D[4], CX, 2.35, 600)),
                chars={MA: MAE(CX, 0.15, [A("apontar_camera", 0.1, D[4] - 0.15)])}, props={}, sing=None, fx=["coracoes"],
                calls=call(0.2, "GOSTOU?", "rosa"))
    # 6 "Dá um joinha!" — o Luisinho com o JOINHA acima da cabeça
    P[5] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={LU: per(CX, acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LU, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — a Laurinha chama e a mamãe aparece acenando
    P[6] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={LA: per(CX - 120, 0.3, y=930, acts=[A("point", 0.2, D[6] - 0.25)]),
                       MA: MAE(CX + 380, -0.3, [A("walk", 0.0, 0.7, to_x=CX + 150), A("wave", 0.75, D[6] - 0.8)], y=930)},
                props={}, sing=LA, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal!" — o botão é clicado; a Laurinha aponta
    tc = loc(7, 22.36)
    P[7] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)),
                chars={LA: per(CX, acts=[A("point", 0.2, D[7] - 0.25)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0), k(tc + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 "Zum, zum!" — o Luisinho faz o ZUM embaixo do botão
    z1, z2 = loc(8, 23.9), loc(8, 24.46)
    P[8] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={LU: per(CX, acts=[A("zum", max(0.05, z1 - 0.1), 1.6), A("dance", 1.9, D[8] - 1.95, style="festa")])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.25, "in", aperta=0.0),
                                          k(z2, "out", aperta=1.0), k(z2 + 0.3, "in", aperta=0.0)]}},
                sing=LU, fx=["coracoes"], calls=[])
    # 10 "Mamãe querida! Tchau!" — a mamãe e a Laurinha dão TCHAU juntinhas
    tt = loc(9, 29.36)
    P[9] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LA: per(CX - 120, 0.3, y=930, acts=[A("dance", 0.0, tt - 0.05, style="festa"), A("wave", tt, D[9] - tt - 0.05)]),
                       MA: MAE(CX + 130, -0.3, [A("dance", 0.1, tt - 0.15, style="balanco"), A("wave", tt + 0.05, D[9] - tt - 0.1)], y=930)},
                props={}, sing=LA, calls=call(tt, "TCHAU!", "amarelo"))
    # 11 "Te amo!" — o último ABRAÇO, cheio de corações
    ta = loc(10, 31.22)
    P[10] = dict(bg=JA, cam=cam((0, CX, 1.808), (D[10], CX, 2.0)),
                 chars={LA: per(CX - 110, 0.3, acts=[A("abraco", max(0.05, ta - 0.6), D[10] - max(0.05, ta - 0.6) - 0.05)]),
                        MA: MAE(CX + 110, -0.3, [A("abraco", max(0.1, ta - 0.55), D[10] - max(0.1, ta - 0.55) - 0.05)])},
                 props={}, sing=LA, fx=["coracoes"], calls=call(ta, "TE AMO!", "vermelho"))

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

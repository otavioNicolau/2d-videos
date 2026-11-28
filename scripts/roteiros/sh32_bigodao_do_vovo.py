"""Roteiro PRÓPRIO do Short 32 "O Bigodão do Vovô Ciço!" (27/11, mesmo jeito dos Shorts 17–20).

O VOVÔ CIÇO e o BIGODÃO que ninguém pode tocar: a Laurinha chega de mansinho, ele faz cara de bravo… "que nada!" e vem o
ABRAÇO (interação); o Luisinho imita com um BIGODINHO de mentira (canal `bigode`); "nem pensar!" — e no fim, só hoje,
ele deixa a Laurinha puxar o bigode e ri. Sala e frente de casa; pés no chão; sem texto por cima do joinha/botão.

Base: `toonstudio short laurinha/ep32-bigodao-do-vovo --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh32_bigodao_do_vovo.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep32-bigodao-do-vovo-short" / "episode.json"
SALA, CASA = "plano_sala", "plano_casa_frente"
VC, MA = "vovo_cico", "mamae"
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

    # 1 "Bigodão do vovô! / Ninguém pode tocar!" — o vovô Ciço, orgulhoso do bigodão… e bravo no "tocar!"
    tt = loc(0, 2.83)
    P[0] = dict(bg=SALA, cam=cam((0, CX, 2.0, 580), (D[0], CX, 2.15, 580)),
                chars={VC: per(CX, expr="joy", acts=[A("dance", 0.0, tt - 0.1, style="balanco"), A("shake_fist", tt, D[0] - tt - 0.05)])},
                props={}, sing=None, calls=call(loc(0, 0.35), "BIGODÃO DO VOVÔ!", "laranja") + call(tt, "NINGUÉM PODE TOCAR!", "vermelho"))
    # 2 "Bigodão do vovô! / Bravo? Que nada! Vem abraçar!" — a Laurinha chega de mansinho… o vovô finge bravo… e ABRAÇA
    tb, ta = loc(1, 5.31), loc(1, 6.47)
    P[1] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[1], CX, 1.95)),
                chars={LA: per(CX - 300, 0.4, acts=[A("sneak", 0.1, tb - 0.2, to_x=CX - 120), A("abraco", ta - 0.2, D[1] - ta + 0.15)]),
                       VC: per(CX + 130, -0.3, acts=[A("shake_fist", tb, ta - tb - 0.25), A("abraco", ta - 0.15, D[1] - ta + 0.1)])},
                props={}, sing=LA, fx=["coracoes"], calls=call(tb, "BRAVO? QUE NADA!", "laranja") + call(ta, "VEM ABRAÇAR!", "rosa"))
    # 3 "Bigodão do vovô! / Ninguém pode tocar!" — o Luisinho com um BIGODINHO de mentira imita o vovô
    tt = loc(2, 9.71)
    P[2] = dict(bg=SALA, cam=cam((0, CX, 2.0, 580), (D[2], CX, 2.15, 580)),
                chars={LU: per(CX, bigode=1.0, acts=[A("dance", 0.0, tt - 0.1, style="balanco"), A("shake_fist", tt, D[2] - tt - 0.05)])},
                props={}, sing=LU, calls=call(loc(2, 7.05), "BIGODÃO!", "laranja") + call(tt, "NINGUÉM PODE TOCAR!", "vermelho"))
    # 4 "Bigodão do vovô! / Bravo? Que nada! Vem abraçar!" — o ABRAÇO do vovô no Luisinho
    tb, ta = loc(3, 12.15), loc(3, 13.37)
    P[3] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[3], CX, 1.95)),
                chars={LU: per(CX - 120, 0.3, bigode=1.0, acts=[A("pensar", 0.1, tb), A("abraco", ta - 0.2, D[3] - ta + 0.15)]),
                       VC: per(CX + 130, -0.3, acts=[A("take", tb, 0.6), A("abraco", ta - 0.15, D[3] - ta + 0.1)])},
                props={}, sing=LU, fx=["coracoes"], calls=call(ta, "VEM ABRAÇAR!", "rosa"))
    # 5 "E o seu vovô? Tem bigode?" — close na Laurinha de bigodinho, falando com a criança
    P[4] = dict(bg=SALA, cam=cam((0, CX, 2.2, 600), (D[4], CX, 2.35, 600)),
                chars={LA: per(CX, bigode=1.0, acts=[A("apontar_camera", 0.1, 2.2), A("laugh", 2.4, D[4] - 2.45)])},
                props={}, sing=LA, calls=call(loc(4, 15.13), "E O SEU VOVÔ?", "rosa"))
    # 6 "Dá um joinha!" — o vovô Ciço faz o joinha (com o JOINHA acima da cabeça)
    P[5] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={VC: per(CX, expr="joy", acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=None, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — a mamãe chega acenando; o Luisinho aponta
    P[6] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={LU: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[6] - 0.35)]),
                       MA: per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[6] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e a Laurinha faz o ZUM
    tc, z1, z2 = loc(7, 22.99), loc(7, 24.03), loc(7, 24.73)
    P[7] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[7] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0),
                                          k(z2, "out", aperta=1.0), k(z2 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 "Bigodão do vovô! Tchau!" — o vovô dança e dá TCHAU
    tt = loc(8, 28.29)
    P[8] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[8], CX, 1.95)),
                chars={VC: per(CX, expr="joy", acts=[A("dance", 0.0, tt - 0.05, style="festa"), A("wave", tt, D[8] - tt - 0.05)])},
                props={}, sing=None, calls=call(tt, "TCHAU!", "amarelo"))
    # 10 "Nem pensar!" — o Luisinho vai de mansinho pegar o bigode… o vovô vira: NEM PENSAR! e os dois riem
    tn = loc(9, 30.35)
    P[9] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[9], CX, 1.808)),
                chars={LU: per(CX - 320, 0.4, acts=[A("sneak", 0.1, tn - 0.3, to_x=CX - 130), A("take", tn, 0.6), A("laugh", tn + 0.7, D[9] - tn - 0.75)]),
                       VC: per(CX + 130, -0.3, acts=[A("shake_fist", tn - 0.1, 0.9), A("laugh", tn + 0.9, D[9] - tn - 0.95)])},
                props={}, sing=LU, calls=call(tn, "NEM PENSAR!", "vermelho"))
    # 11 (fim) — só hoje: a Laurinha PUXA o bigodão de leve e o vovô ri
    P[10] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[10], CX, 1.95)),
                 chars={LA: per(CX - 120, 0.3, acts=[A("puxar", 0.4, 1.6), A("zum", 2.1, D[10] - 2.15)]),
                        VC: per(CX + 130, -0.3, acts=[A("take", 0.5, 0.6), A("laugh", 1.2, D[10] - 1.25)])},
                 props={}, sing=None, fx=["coracoes"], calls=call(0.5, "SÓ HOJE!", "rosa"))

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

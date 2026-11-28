"""Roteiro PRÓPRIO do Short 34 "Pula Pipoca!" (27/11, mesmo jeito dos Shorts 17–20).

O ARRAIAL de São João: o PANELÃO do vovô Ciço faz ploc, ploc; a PIPOCA com carinha pula ACIMA DA CABEÇA de quem pula
igual pipoca; "Zum, zum! Pula do chão!"; no fim a última pipoca cai no BIGODÃO do vovô. A fogueira fica longe dos pés
(ao fundo). Arraial, cozinha, casa; uma da dupla por plano; pés no chão (só os pulos da música); sem texto por cima do
joinha/botão.

Base: `toonstudio short laurinha/ep34-pula-pipoca --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh34_pula_pipoca.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep34-pula-pipoca-short" / "episode.json"
ARR, COZ, CASA = "plano_arraial", "plano_cozinha", "plano_casa_frente"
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


def panelao(x, d, y=1010, depth=0.52, ploc=True, key="pan", z=4):
    lin = [k(0, "step", tampa=0.0, cheio=0.0, fogo=1.0, ploc=0.0, treme=0.0, chama=0.0),
           k(d, "linear", chama=round(d * 1.5, 2), **({"ploc": round(d * 0.9, 2), "treme": round(d * 1.2, 2)} if ploc else {}))]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": lin}}


def pipoca(x, y, d, depth=0.42, pulos=(), key="pip", z=5, gira=1.0):
    ks = [k(0, "step", cara=1.0, pulo=0.0, gira=0.0), k(d, "linear", gira=gira)]
    for t in pulos:
        ks += [k(t, pulo=0.0), k(t + 0.25, "out", pulo=0.5), k(t + 0.5, "in", pulo=1.0)]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": round(depth * 2.4, 3)}, "exposure": 1, "keys": ks}}   # pipoca visível


def fogueira(x, d, key="fog"):
    return {key: {"start": {"x": x, "y": 930, "z": 0, "depth": 0.3}, "exposure": 1,
                  "keys": [k(0, "step", chama=0.0), k(d, "linear", chama=round(d * 1.4, 2))]}}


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
    J = lambda t: A("jump", t, 0.8)

    # 1 "Pula, pula, pipoca! / Ploc, ploc, no panelão!" — a Laurinha pula ao lado do PANELÃO que faz ploc
    tp = loc(0, 1.29)
    P[0] = dict(bg=ARR, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX - 125, 0.3, acts=[J(tp)])},
                props={**panelao(CX + 150, D[0]), **pipoca(CX + 150, 640, D[0], depth=0.3, pulos=(loc(0, 1.97), loc(0, 2.34)), key="pv"),
                       **fogueira(CX + 420, D[0])},
                sing=LA, calls=call(loc(0, 0.17), "PULA, PULA, PIPOCA!", "laranja") + call(loc(0, 1.97), "PLOC, PLOC!", "vermelho"))
    # 2 "Pula, pula, pipoca! / Zum, zum! Pula do chão!" — o Luisinho e a PIPOCA acima da cabeça pulam juntos
    tz, tc = loc(1, 5.17), loc(1, 6.12)
    P[1] = dict(bg=ARR, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={LU: per(CX, acts=[A("dance", 0.0, tz - 0.05, style="festa"), A("zum", tz, tc - tz - 0.05), J(tc)])},
                props={**pipoca(CX, 470, D[1], pulos=(loc(1, 4.55), tc)), **fogueira(CX - 420, D[1])},
                sing=LU, calls=call(tz, "ZUM, ZUM!", "amarelo") + call(tc, "PULA DO CHÃO!", "laranja"))
    # 3 "Pula, pula, pipoca! / Ploc, ploc, no panelão!" — o vovô Ciço no panelão: as pipocas saltam no "ploc"
    tp = loc(2, 8.47)
    P[2] = dict(bg=ARR, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={VC: per(CX - 130, 0.3, expr="joy", acts=[A("point", 0.2, tp - 0.3), A("laugh", tp, D[2] - tp - 0.05)])},
                props={**panelao(CX + 150, D[2], depth=0.55), **pipoca(CX + 110, 620, D[2], depth=0.3, pulos=(tp,), key="pv"),
                       **pipoca(CX + 200, 600, D[2], depth=0.26, pulos=(tp + 0.37,), key="pv2")},
                sing=None, calls=call(tp, "PLOC, PLOC!", "vermelho"))
    # 4 "Pula, pula, pipoca! / Zum, zum! Pula do chão!" — na cozinha a Laurinha pula com a pipoca acima da cabeça
    tz, tc = loc(3, 11.67), loc(3, 12.48)
    P[3] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={LA: per(CX, acts=[A("dance", 0.0, tz - 0.05, style="cabeca"), A("zum", tz, tc - tz - 0.05), J(tc)])},
                props=pipoca(CX, 470, D[3], pulos=(loc(3, 11.05), tc)), sing=LA, calls=call(tz, "ZUM, ZUM!", "amarelo"))
    # 5 "E você? Pula igual pipoca?" — close no Luisinho falando com a criança… e pula
    tp = loc(4, 14.83)
    P[4] = dict(bg=ARR, cam=cam((0, CX, 1.95, 580), (D[4], CX, 2.05, 580)),
                chars={LU: per(CX, acts=[A("apontar_camera", 0.05, tp - 0.1), J(tp)])}, props={}, sing=LU,
                calls=call(0.1, "E VOCÊ?", "rosa"))
    # 6 "Dá um joinha!" — a Laurinha com o JOINHA acima da cabeça
    P[5] = dict(bg=ARR, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={LA: per(CX, acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LA, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — a mamãe chega acenando; o Luisinho aponta
    P[6] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={LU: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[6] - 0.35)]),
                       MA: per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[6] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal! Zum," — o botão é clicado e a Laurinha faz o ZUM
    tc, z1 = loc(7, 21.29), loc(7, 22.23)
    P[7] = dict(bg=ARR, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[7] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 "…zum!" — o Luisinho faz o ZUM e a pipoca acima da cabeça pula
    P[8] = dict(bg=ARR, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={LU: per(CX, acts=[A("zum", 0.05, 1.5), A("dance", 1.6, D[8] - 1.65, style="festa")])},
                props={**pipoca(CX, 470, D[8], pulos=(0.1, 1.2)), **fogueira(CX + 420, D[8])}, sing=LU, calls=[])
    # 10 "Pula pipoca! Tchau!" — a Laurinha e o vovô Ciço dão TCHAU no arraial
    tt = loc(9, 27.07)
    P[9] = dict(bg=ARR, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LA: per(CX - 130, 0.3, acts=[J(0.3), A("wave", tt, D[9] - tt - 0.05)]),
                       VC: per(CX + 140, -0.3, expr="joy", acts=[A("wave", tt + 0.05, D[9] - tt - 0.1)])},
                props=fogueira(CX + 420, D[9]), sing=LA, calls=call(tt, "TCHAU!", "amarelo"))
    # 11 "Ploc!" — a última pipoca cai no BIGODÃO do vovô Ciço, e ele ri
    P[10] = dict(bg=ARR, cam=cam((0, CX, 2.2, 600), (D[10], CX, 2.35, 600)),
                 chars={VC: per(CX, expr="joy", acts=[A("take", 0.05, 0.8), A("laugh", 0.9, D[10] - 0.95)])},
                 props=pipoca(CX, 700, D[10], depth=0.2, pulos=(0.0,), gira=0.0, z=6), sing=None, fx=["estrelas"],
                 calls=call(0.05, "PLOC!", "vermelho") + call(1.2, "NO BIGODÃO!", "laranja"))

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
    ELENCO = {"pan": "panelao", "pv": "pipoca", "pv2": "pipoca", "pip": "pipoca", "fog": "fogueira"}
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

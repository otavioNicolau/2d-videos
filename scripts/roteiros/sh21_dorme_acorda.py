"""Roteiro PRÓPRIO do Short 21 "Dorme, Acorda!" (27/11, mesmo jeito dos Shorts 17–20).

A brincadeira de DORMIR e ACORDAR no quarto: na cama (lençol na frente), olhinho fecha no "dorme" e abre no "acorda", e a
LUA acima da cabeça (usuário: objeto acima da cabeça) dorme e acorda junto. "Pula da cama, de pé!" = pula da cama com o
"zum!". Quem dorme em pé ganha COSQUINHA. No intervalo a rotina da manhã: a Laurinha pula na cama, o Luisinho escova os
dentes no banheiro. No fim todo mundo volta a dormir… "Zzz!", e a lua fecha o olhinho. Lugares de verdade; uma da dupla
por plano; pés no chão; sem texto por cima do joinha/botão.

Base: `toonstudio short laurinha/ep21-dorme-acorda --partes "refrao#4" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh21_dorme_acorda.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep21-dorme-acorda-short" / "episode.json"
QR, QA, BAN, CASA = "plano_quarto_rosa", "plano_quarto_azul", "plano_banheiro", "plano_casa_frente"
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
    assert len(sc) == 14, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)
    D = [s["duration"] for s in sc]
    P = {}

    # 1 "Dorme, acorda! / Dorme, acorda, ê!" — a Laurinha na cama e a LUA acima da cabeça: fecham e abrem o olho juntas
    tr = [(loc(0, 0.56), 1), (loc(0, 1.36), 0), (loc(0, 2.24), 1), (loc(0, 2.98), 0)]
    P[0] = dict(bg=QR, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX, y=930, keys=olhos(*tr), acts=[A("dance", 0.0, loc(0, 3.4), style="pendulo"),
                                                                 A("zum", loc(0, 3.4), D[0] - loc(0, 3.4) - 0.05)])},
                props={**cama(), **lua(tr)}, sing=LA, calls=call(loc(0, 0.6), "ZZZ…", "roxo") + call(loc(0, 1.36), "ACORDA!", "amarelo"))
    # 2 "Dorme, acorda! / Pula da cama, de pé!" — o Luisinho acorda e PULA DA CAMA; "de pé!" com o ZUM
    tp, tpe = loc(1, 5.54), loc(1, 7.0)
    P[1] = dict(bg=QA, cam=cam((0, CX, 1.808), (D[1], CX, 1.808)),
                chars={LU: per(CX - 60, y=930, keys=olhos((0.0, 1), (loc(1, 4.88), 0)),
                               acts=[A("jump", tp, 0.8), A("zum", max(tp + 0.9, tpe - 0.2), D[1] - max(tp + 0.9, tpe - 0.2) - 0.05)])},
                props={**cama(CX - 60, t_bagunca=tp), **lua([(0.0, 1), (loc(1, 4.88), 0)], x=CX - 60)},
                sing=LU, calls=call(tp, "PULA DA CAMA!", "laranja"))
    # 3 "Dorme, acorda! / Dorme, acorda, ê!" — close na Laurinha: dorme, acorda… e no "ê!" levanta a mão
    tr = [(loc(2, 7.36), 1), (loc(2, 8.44), 0), (loc(2, 9.34), 1), (loc(2, 10.06), 0)]
    te = loc(2, 10.62)
    P[2] = dict(bg=QR, cam=cam((0, CX, 2.2, 600), (D[2], CX, 2.35, 600)),
                chars={LA: per(CX, keys=olhos(*tr), acts=[A("dance", 0.0, te - 0.1, style="pendulo"), A("cheguei", te, D[2] - te - 0.05)])},
                props={}, sing=LA, calls=call(te, "Ê!", "amarelo"))
    # 4 "Dorme, acorda! / Pula da cama, de pé!" — o Luisinho dorme EM PÉ… COSQUINHA! e pula de pé
    tc, tpe = loc(3, 13.0), loc(3, 14.1)
    P[3] = dict(bg=QA, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={LU: per(CX - 130, 0.3, keys=olhos((0.0, 1), (tc, 0)),
                               acts=[A("dance", 0.0, tc - 0.05, style="pendulo"), A("cosquinha", tc, tpe - tc), A("zum", tpe, D[3] - tpe - 0.05)]),
                       "vovo": per(CX + 160, -0.3, depth=0.85, expr="joy", acts=[A("sneak", 0.0, tc - 0.3, to_x=CX + 110), A("laugh", tc, D[3] - tc - 0.05)])},
                props={}, sing=LU, calls=call(tc, "COSQUINHA!", "rosa"))
    # 5 (intervalo) — a Laurinha acordou animada: dança em cima da cama (pulinhos) e fecha com o ZUM
    P[4] = dict(bg=QR, cam=cam((0, CX, 1.808), (D[4], CX, 1.808)),
                chars={LA: per(CX, y=930, acts=[A("dance", 0.0, 2.6, style="festa"), A("zum", 2.7, D[4] - 2.75)])},
                props={**cama(t_bagunca=0.3), **lua([], x=CX + 170, y=300, depth=0.32)}, sing=None, fx=["estrelas"], calls=[])
    # 6 (intervalo) — a rotina da manhã: o Luisinho escova os dentes no banheiro
    P[5] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[5], CX, 1.95)),
                chars={LU: per(CX, acts=[A("escovar_dentes", 0.2, D[5] - 0.25)], holding="escova_pasta")},
                props={}, sing=None, calls=call(0.3, "BOM DIA!", "amarelo"))
    # 7 "Gostou da brincadeira?" — close no Luisinho falando com a criança
    P[6] = dict(bg=QA, cam=cam((0, CX, 2.2, 600), (D[6], CX, 2.35, 600)),
                chars={LU: per(CX, acts=[A("apontar_camera", 0.1, D[6] - 0.15)])}, props={}, sing=LU,
                calls=call(0.2, "GOSTOU?", "rosa"))
    # 8 "Dá um joinha!" — a Laurinha no quarto com o JOINHA acima da cabeça
    P[7] = dict(bg=QR, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)), chars={LA: per(CX, acts=[A("bacana", 0.1, D[7] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LA, fx=["estrelas"], calls=[])
    # 9 "Chama o papai e a mamãe" — a mamãe entra no quarto acenando; o Luisinho aponta
    P[8] = dict(bg=QA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)),
                chars={LU: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[8] - 0.35)]),
                       "mamae": per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[8] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 10 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e a Laurinha faz o ZUM (o botão afunda nos "zum")
    tc, z1, z2 = loc(9, 31.44), loc(9, 32.16), loc(9, 33.12)
    P[9] = dict(bg=QR, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[9] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0),
                                          k(z2, "out", aperta=1.0), k(z2 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 11 "Dorme, acorda! Tchau!" — o Luisinho na cama: dorme, acorda e dá TCHAU
    tr = [(loc(10, 34.08), 1), (loc(10, 34.98), 0)]
    tt = loc(10, 35.84)
    P[10] = dict(bg=QA, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)),
                 chars={LU: per(CX, y=930, keys=olhos(*tr), acts=[A("wave", tt, D[10] - tt - 0.05)])},
                 props={**cama(), **lua(tr)}, sing=LU, calls=call(tt, "TCHAU!", "amarelo"))
    # 12 "Zzz!" — ele deita de novo: olho fechado, e a LUA também dorme
    tz = loc(11, 36.82)
    P[11] = dict(bg=QA, cam=cam((0, CX, 1.9), (D[11], CX, 2.05)),
                 chars={LU: per(CX, y=930, expr="sleepy", keys=olhos((tz, 1)), acts=[A("dance", tz, D[11] - tz - 0.05, style="pendulo")])},
                 props={**cama(), **lua([(tz + 0.3, 1)])}, sing=LU, calls=call(tz, "ZZZ!", "roxo"))
    # 13 (fim) — a Laurinha boceja, espreguiça e dorme na cama dela
    P[12] = dict(bg=QR, cam=cam((0, CX, 1.808), (D[12], CX, 1.95)),
                 chars={LA: per(CX, y=930, keys=olhos((2.2, 1)), acts=[A("espreguicar", 0.2, 1.9), A("dance", 2.2, D[12] - 2.25, style="pendulo")])},
                 props={**cama(), **lua([(2.5, 1)])}, sing=None, calls=call(2.3, "ZZZ…", "roxo"))
    # 14 (fim) — boa noite: a LUA dorme sorrindo no céu da janela
    P[13] = dict(bg=QA, cam=cam((0, CX, 2.0, 520), (D[13], CX, 2.15, 520)), chars={},
                 props=lua([(0.6, 1)], y=900, depth=0.7), sing=None, calls=call(0.8, "BOA NOITE!", "roxo"))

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

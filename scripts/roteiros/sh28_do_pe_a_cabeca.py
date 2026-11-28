"""Roteiro PRÓPRIO do Short 28 "Do Pé à Cabeça!" (27/11, mesmo jeito dos Shorts 17–20).

AULA DE DANÇA que SOBE PELO CORPO: as mãos vão do pé ao joelho, à barriga, ao ombro e à cabeça (ação `tocar` com
`partes`), e a CÂMERA SOBE junto (do pé até a cabeça, close). "Mexe tudo, ê!" = dança larga; "Mais rápido, ê-ê!" = gira
e ZUM. A formiguinha, a vovó e o vovô fazem igual; no fim um BEIJO. Escola, parque e sala; uma da dupla por plano; pés no
chão; sem texto por cima do joinha/botão.

Base: `toonstudio short laurinha/ep28-do-pe-a-cabeca --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh28_do_pe_a_cabeca.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep28-do-pe-a-cabeca-short" / "episode.json"
ESC, PARQUE, SALA, CASA = "plano_escola", "plano_parque", "plano_sala", "plano_casa_frente"
VO, VZ, FO, JO, MA = "vovo", "vovozinho", "formiguinha", "joaninha", "mamae"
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


SOBE = "pe,joelho,barriga,ombro,cabeca"


def sobe_cam(t1, d, x=CX):
    """a câmera sobe do pé até a cabeça (close) até t1 e abre no fim."""
    return cam((0, x, 2.4, 650), (t1, x, 2.4, 470), (d, x, 1.9))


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

    # 1 "Do pé à cabeça! / Mexe tudo, ê!" — na escola a Laurinha põe a mão do pé à cabeça (a câmera sobe junto) e mexe tudo
    tc, tm = loc(0, 1.37), loc(0, 1.75)
    P[0] = dict(bg=ESC, cam=sobe_cam(tm, D[0]),
                chars={LA: per(CX, acts=[A("tocar", 0.1, tm - 0.1, partes=SOBE), A("dance", tm, D[0] - tm, style="festa")])},
                props={}, sing=LA, calls=call(loc(0, 0.15), "DO PÉ À CABEÇA!", "verde") + call(loc(0, 3.33), "Ê!", "amarelo"))
    # 2 "Do pé à cabeça! / Mais rápido, ê-ê!" — no parque o Luisinho sobe as mãos… mais rápido: gira e ZUM
    tr, te = loc(1, 5.11), loc(1, 5.79)
    P[1] = dict(bg=SALA, cam=sobe_cam(tr - 0.1, D[1]),
                chars={LU: per(CX, acts=[A("tocar", 0.0, tr - 0.1, partes=SOBE), A("dance", tr, te - tr, style="roda"), A("zum", te, D[1] - te - 0.05)])},
                props={}, sing=LU, calls=call(tr, "MAIS RÁPIDO!", "laranja"))
    # 3 "Do pé à cabeça! / Mexe tudo, ê!" — na sala a FORMIGUINHA faz igual
    tm = loc(2, 7.91)
    P[2] = dict(bg=SALA, cam=sobe_cam(tm, D[2]),
                chars={FO: per(CX, expr="joy", acts=[A("tocar", 0.0, max(0.5, tm - 0.05), partes=SOBE), A("dance", tm, D[2] - tm, style="cabeca")])},
                props={}, sing=None, calls=call(tm, "MEXE TUDO!", "verde"))
    # 4 "Do pé à cabeça! / Mais rápido, ê-ê!" — a Laurinha mais rápido: gira e ZUM
    tr, te = loc(3, 11.07), loc(3, 11.89)
    P[3] = dict(bg=ESC, cam=sobe_cam(tr - 0.1, D[3]),
                chars={LA: per(CX, acts=[A("tocar", 0.0, tr - 0.1, partes=SOBE), A("dance", tr, te - tr, style="roda"), A("zum", te, D[3] - te - 0.05)])},
                props={}, sing=LA, calls=call(tr, "MAIS RÁPIDO!", "laranja"))
    # 5 (intervalo) — a VOVÓ e o VOVÔ fazem a dança do pé à cabeça na sala
    P[4] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={VO: per(CX - 150, 0.3, expr="joy", acts=[A("tocar", 0.1, D[4] - 0.15, partes=SOBE)]),
                       VZ: per(CX + 150, -0.3, expr="joy", acts=[A("tocar", 0.3, D[4] - 0.35, partes=SOBE)])},
                props={}, sing=None, fx=["estrelas"], calls=call(0.3, "VOVÓ E VOVÔ!", "rosa"))
    # 6 (intervalo) — o Luisinho termina a dança na cabeça… e manda um BEIJO
    P[5] = dict(bg=PARQUE, cam=cam((0, CX, 1.808), (D[5], CX, 2.0)),
                chars={LU: per(CX, acts=[A("tocar", 0.0, 1.8, partes=SOBE), A("beijo", 1.9, D[5] - 1.95)])},
                props={}, sing=None, fx=["coracoes"], calls=call(1.9, "UM BEIJO!", "rosa"))
    # 7 "Gostou da dança?" — close na Laurinha falando com a criança
    P[6] = dict(bg=ESC, cam=cam((0, CX, 2.2, 600), (D[6], CX, 2.35, 600)),
                chars={LA: per(CX, acts=[A("apontar_camera", 0.1, D[6] - 0.15)])}, props={}, sing=LA, calls=call(0.1, "GOSTOU?", "rosa"))
    # 8 "Dá um joinha!" — o Luisinho com o JOINHA acima da cabeça
    P[7] = dict(bg=ESC, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)), chars={LU: per(CX, acts=[A("bacana", 0.1, D[7] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LU, fx=["estrelas"], calls=[])
    # 9 "Chama o papai e a mamãe" — a mamãe chega e põe a mão na cabeça (faz a dança também)
    P[8] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)),
                chars={LA: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[8] - 0.35)]),
                       MA: per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("tocar", 0.9, D[8] - 0.95, parte="cabeca")])},
                props={}, sing=LA, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 10 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e o Luisinho faz o ZUM
    tc, z1, z2 = loc(9, 25.07), loc(9, 25.69), loc(9, 26.31)
    P[9] = dict(bg=ESC, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LU: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[9] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.25, "in", aperta=0.0), k(z2, "out", aperta=1.0), k(z2 + 0.3, "in", aperta=0.0)]}},
                sing=LU, fx=["coracoes"], calls=[])
    # 11 "Do pé à cabeça! Tchau! Ê!" — a Laurinha sobe as mãos uma última vez e dá TCHAU
    tc, tt = loc(10, 28.25), loc(10, 29.09)
    P[10] = dict(bg=ESC, cam=sobe_cam(tc, D[10]),
                 chars={LA: per(CX, acts=[A("tocar", 0.0, tc, partes=SOBE), A("wave", tt - 0.2, D[10] - tt + 0.15)])},
                 props={}, sing=LA, calls=call(tt, "TCHAU!", "amarelo"))
    # 12 (fim) — a joaninha e a formiguinha mexem tudo
    P[11] = dict(bg=PARQUE, cam=cam((0, CX, 1.808), (D[11], CX, 1.808)),
                 chars={JO: per(CX - 150, 0.3, depth=0.9, expr="joy", acts=[A("dance", 0.0, D[11], style="festa")]),
                        FO: per(CX + 150, -0.3, depth=0.9, expr="joy", acts=[A("dance", 0.1, D[11] - 0.1, style="cabeca")])},
                 props={}, sing=None, fx=["estrelas"], calls=[])
    # 13 (fim) — o Luisinho faz a dança inteira bem rapidinho e fecha com o ZUM
    P[12] = dict(bg=ESC, cam=sobe_cam(1.4, D[12]),
                 chars={LU: per(CX, acts=[A("tocar", 0.0, 1.4, partes=SOBE), A("dance", 1.45, 0.8, style="roda"), A("zum", 2.3, D[12] - 2.35)])},
                 props={}, sing=None, fx=["estrelas"], calls=call(2.3, "ZUM!", "amarelo"))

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

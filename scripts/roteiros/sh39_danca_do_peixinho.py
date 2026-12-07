"""Roteiro PRÓPRIO do Short 39 "Dança do Peixinho!" (02/12, mesmo jeito dos Shorts 17–38).

O PEIXINHO DOURADO da vovó na BOLHA GIGANTE (`bolha` com o peixe dentro) e a DANÇA DO PEIXINHO (estilo `peixinho`:
mãozinhas juntas nadando) pela casa, a lagoa e o fundo do mar; "zum, zum! bochecha estufando!" de pertinho (canal
`bochecha`); no intervalo o gato sentadinho ao lado do AQUÁRIO (`aquario`) e o peixe rindo. Uma da dupla por plano; pés no
chão; joinha e botão ACIMA da cabeça, sem texto por cima.

Base: `toonstudio short laurinha/ep39-danca-do-peixinho --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh39_danca_do_peixinho.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep39-danca-do-peixinho-short" / "episode.json"
SALA, LAGOA, MAR, CASA, JARDIM = "plano_sala", "plano_lagoa", "plano_fundo_mar", "plano_casa_frente", "plano_jardim"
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


def per(x, turn=0.15, y=990, depth=1.0, acts=(), keys=(), expr="happy", z=3, segura=None, segura_f=None, **st):
    if segura:
        st.update({"holding": segura, **MAO})
    if segura_f:
        st["holding_f"] = segura_f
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


def call(t, text, color):
    return [{"t": round(t, 2), "text": text, "dur": 1.3, "color": color, "y": 170}]


def bolha_peixe(d, x=CX, y=330, depth=0.3, key="pb", z=5):
    """a BOLHA GIGANTE com o peixinho dentro, acima da cabeça."""
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1,
                  "keys": [k(0, "step", tam=1.0, estoura=0.0, peixe=1.0, lado=1.0, boca=0.0, lid=0.0, balanco=0.0, nada=0.0),
                           k(d - 0.04, "linear", balanco=round(d * 0.8, 2), nada=round(d * 3, 1), y=y - 30)]}}


def peixe(d, x, y, x1, depth=0.45, key="px", lado=1.0):
    return {key: {"start": {"x": x, "y": y, "z": 4, "depth": depth}, "exposure": 1,
                  "keys": [k(0, "step", lado=lado, boca=0.0, lid=0.0, nada=0.0, x=x), k(d - 0.04, "linear", x=x1, nada=round(d * 3, 1))]}}


def boch(t):
    return [k(0, "step", bochecha=0.0), k(t, "out", bochecha=1.0)]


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
    PX = lambda t, d: A("dance", t, d, style="peixinho")                         # noqa: E731

    # 1 "Dança do peixinho!" — a Laurinha dança e a bolha com o peixinho flutua acima
    P[0] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)), chars={LA: per(CX, acts=[PX(0.0, D[0] - 0.05)])},
                props=bolha_peixe(D[0]), sing=LA, calls=call(loc(0, 0.415), "DANÇA DO PEIXINHO!", "laranja"))
    # 2 "Mãozinha nadando, nadando!" — na lagoa, o Luisinho nada com as mãozinhas
    P[1] = dict(bg=LAGOA, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)), chars={LU: per(CX, acts=[PX(0.0, D[1] - 0.05)])},
                props={}, sing=LU, calls=call(0.05, "MÃOZINHA NADANDO!", "azul"))
    # 3 "Dança do peixinho! / Zum, zum! Bochecha estufando!" — close: o ZUM e a bochecha cheia
    tz = loc(2, 5.615)
    P[2] = dict(bg=SALA, cam=cam((0, CX, 1.95, 580), (D[2], CX, 2.05, 580)),
                chars={LA: per(CX, acts=[PX(0.0, tz - 0.15), A("zum", tz - 0.1, D[2] - tz + 0.05)], keys=boch(tz + 0.6))},
                props={}, sing=LA, calls=call(tz, "ZUM, ZUM! BOCHECHA ESTUFANDO!", "rosa"))
    # 4 "Dança do peixinho!" — no fundo do mar, o peixinho nadando
    P[3] = dict(bg=MAR, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)), chars={},
                props=peixe(D[3], CX - 200, 560, CX + 150, depth=0.6), sing=None, fx=["estrelas"], calls=call(0.05, "DANÇA DO PEIXINHO!", "laranja"))
    # 5 "Mãozinha nadando, nadando!" — na beira da lagoa, a Laurinha
    P[4] = dict(bg=LAGOA, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)), chars={LA: per(CX, acts=[PX(0.0, D[4] - 0.05)])},
                props=bolha_peixe(D[4], x=CX + 60, key="pb2"), sing=LA, calls=call(0.05, "MÃOZINHA NADANDO!", "azul"))
    # 6 "Dança do peixinho! / Zum, zum! Bochecha estufando!" — o Luisinho: ZUM e bochecha cheia
    tz = loc(5, 12.475)
    P[5] = dict(bg=SALA, cam=cam((0, CX, 1.95, 580), (D[5], CX, 2.05, 580)),
                chars={LU: per(CX, acts=[PX(0.0, tz - 0.15), A("zum", tz - 0.1, D[5] - tz + 0.05)], keys=boch(tz + 0.6))},
                props={}, sing=LU, calls=call(tz, "ZUM, ZUM! BOCHECHA ESTUFANDO!", "rosa"))
    # 7 "E você? Dança de peixinho?" — close na Laurinha falando com a criança… e dança
    td = loc(6, 16.195)
    P[6] = dict(bg=SALA, cam=cam((0, CX, 1.95, 580), (D[6], CX, 2.05, 580)),
                chars={LA: per(CX, acts=[A("apontar_camera", 0.05, td - 0.1), PX(td, D[6] - td - 0.05)])}, props={}, sing=LA,
                calls=call(0.1, "E VOCÊ?", "rosa"))
    # 8 "Dá um joinha!" — o Luisinho com o JOINHA acima da cabeça
    P[7] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)), chars={LU: per(CX, acts=[A("bacana", 0.1, D[7] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LU, fx=["estrelas"], calls=[])
    # 9 "Chama o papai e a mamãe" — a mamãe chega acenando; a Laurinha aponta
    P[8] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)),
                chars={LA: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[8] - 0.35)]),
                       MA: per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[8] - 0.9)])},
                props={}, sing=LA, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 10 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e o Luisinho faz o ZUM
    tc, z1 = loc(9, 23.235), loc(9, 24.355)
    P[9] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LU: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[9] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0)]}},
                sing=LU, fx=["coracoes"], calls=[])
    # 11 (instrumental) — o gato sentadinho ao lado do AQUÁRIO… e o peixe ri
    P[10] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)), chars={},
                 props={"aq": {"start": {"x": CX + 30, "y": 1000, "z": 2, "depth": 0.9}, "exposure": 1,
                               "keys": [k(0, "step", agua=1.0, peixe=1.0, px=-0.6, boca=0.0, nada=0.0, bolhas=0.0),
                                        k(0.8, "out", boca=1.0), k(1.1, "out", boca=0.0), k(1.6, "out", boca=1.0), k(1.9, "out", boca=0.0),
                                        k(D[10] - 0.04, "linear", px=0.6, nada=round(D[10] * 3, 1), bolhas=2.0)]},
                        "gt": {"start": {"x": CX - 190, "y": 1000, "z": 3, "depth": 0.6}, "exposure": 1,
                               "keys": [k(0, "step", lado=1.0, miau=0.0, rabo=0.0), k(1.0, "out", miau=1.0), k(1.4, "out", miau=0.0),
                                        k(D[10] - 0.04, "linear", rabo=3.0)]}},
                 sing=None, fx=["estrelas"], calls=call(0.3, "GATO NÃO SABE NADAR!", "rosa"))
    # 12 "Dança do peixinho! Tchau!" — a Laurinha dá TCHAU com a bolha do peixinho acima
    tt = loc(11, 29.755)
    P[11] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[11], CX, 1.9)),
                 chars={LA: per(CX, acts=[PX(0.0, tt - 0.05), A("wave", tt, D[11] - tt - 0.05)])},
                 props=bolha_peixe(D[11], key="pb3"), sing=LA, calls=call(tt, "TCHAU!", "amarelo"))
    # 13 "Zum, zum!" — o Luisinho fecha com o ZUM e a bochecha cheia
    tz = max(0.05, loc(12, 31.095))
    P[12] = dict(bg=SALA, cam=cam((0, CX, 1.95, 580), (D[12], CX, 2.05, 580)),
                 chars={LU: per(CX, acts=[A("zum", tz, D[12] - tz - 0.05)], keys=boch(tz + 0.6))}, props={}, sing=None,
                 fx=["estrelas"], calls=call(tz, "ZUM, ZUM!", "amarelo"))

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
    ELENCO = {"aq": "aquario", "pb": "bolha", "pb2": "bolha", "pb3": "bolha", "px": "peixinho", "gt": "gato"}
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
        for nome in (s.get("characters") or {}):
            if nome not in e["cast"]:
                e["cast"][nome] = {"character": nome}
    for nome in [n for n, c in e["cast"].items() if c.get("character") in ("bia", "davi", "nina", "mateo")]:
        del e["cast"][nome]                              # a turma chibi não é do canal
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

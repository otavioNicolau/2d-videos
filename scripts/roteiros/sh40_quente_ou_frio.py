"""Roteiro PRÓPRIO do Short 40 "Quente ou Frio?" (12/12, mesmo jeito dos Shorts 17–39).

A brincadeira no JARDIM DA VOVÓ, como no 3º refrão do clipe: QUENTE é perto do PRESENTE, no sol (abana, suando); FRIO é o
canto longe, com neve (treme, "zum, zum!" e congela em estátua) — e o PICOLÉ de morango gelado na mão. O convite com a
mamãe na frente da casa; o fim é a piada do clipe: o sol pisca e o picolé do presente DERRETE. Uma da dupla por plano;
pés no chão; joinha e botão ACIMA da cabeça, sem texto por cima.

Base: `toonstudio short laurinha/ep40-quente-ou-frio --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh40_quente_ou_frio.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep40-quente-ou-frio-short" / "episode.json"
JARDIM, CASA = "plano_jardim", "plano_casa_frente"
MA = "mamae"
CX = 1300.0
LA, LU = "laurinha", "luisinho"
MAO = {"hand_n_x": -110, "hand_n_y": 20, "hand_n_bend": 0.5, "paw_n": 1}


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


def call(t, text, color, dur=1.3):
    return [{"t": round(t, 2), "text": text, "dur": dur, "color": color, "y": 170}]


def sol(d, x=CX + 170, y=250, depth=0.3, boca=(), pisca=None, key="sol"):
    ks = [k(0, "step", giro=0.0, boca=0.0, lid=0.0), k(d - 0.04, "linear", giro=round(d * 0.4, 2))]
    for t in boca:
        ks += [k(t, "out", boca=1.0), k(t + 0.4, "out", boca=0.0)]
    if pisca is not None:
        ks += [k(pisca, "out", lid=1.0), k(pisca + 0.3, "out", lid=0.0)]
    return {key: {"start": {"x": x, "y": y, "z": 0, "depth": depth}, "exposure": 1, "keys": sorted(ks, key=lambda q: q["t"])}}


def presente(d, x=CX + 175, depth=0.45, brilho=1.0, aberto=0.0, com_picole=0.0, derrete=None, key="pr"):
    """o PRESENTE da vovó no chão, ao lado do personagem; `derrete` = (t0, t1) o picolé derretendo."""
    ks = [k(0, "step", abre=aberto, picole=com_picole, derrete=0.0, espirra=0.0, brilho=brilho, fase=0.0),
          k(d - 0.04, "linear", fase=round(d * 1.2, 2))]
    if derrete:
        ks += [k(derrete[0], "linear", derrete=0.0), k(derrete[1], "linear", derrete=1.0)]
    return {key: {"start": {"x": x, "y": 1000, "z": 2, "depth": depth}, "exposure": 1, "keys": sorted(ks, key=lambda q: q["t"])}}


def calor(t_suor=0.0):
    return [k(0, "step", suor=1.0)] if not t_suor else [k(0, "step", suor=0.0), k(t_suor, "out", suor=1.0)]


def frio(t_treme, t_tremeu):
    return [k(0, "step", frio=0.0), k(t_treme, "out", frio=0.4), k(t_tremeu, "out", frio=1.0)]


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 10, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)                                   # noqa: E731
    D = [s["duration"] for s in sc]
    P = {}
    AB = lambda t, d: A("dance", t, d, style="abana")                            # noqa: E731
    TR = lambda t, d: A("dance", t, d, style="treme")                            # noqa: E731

    # 1 "Quente ou frio? / Abana, abana, abanou!" — QUENTE: a Laurinha pertinho do presente, no sol, abanando
    ta = loc(0, 1.50)
    P[0] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX - 60, acts=[AB(0.0, D[0] - 0.05)], keys=calor())},
                props={**sol(D[0], boca=(0.5,)), **presente(D[0])}, sing=LA, fx=["calor"],
                calls=call(0.1, "QUENTE OU FRIO?", "laranja") + call(ta, "ABANA, ABANA, ABANOU!", "vermelho"))
    # 2 "Quente ou frio? / Zum, zum! Tremeu, congelou!" — FRIO: o Luisinho no canto longe, com o picolé, treme e congela
    tz, tt, tc = loc(1, 5.00), loc(1, 5.95), loc(1, 6.42)
    P[1] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={LU: per(CX, segura="picole", acts=[TR(0.0, tz - 0.05),
                                                           A("zum", tz, tc - tz - 0.05), A("estatua", tc, D[1] - tc - 0.05)],
                               keys=frio(0.05, tt))},
                props={}, sing=LU, fx=["neve"], calls=call(tz, "ZUM, ZUM! TREMEU, CONGELOU!", "azul"))
    # 3 "Quente ou frio? / Abana, abana, abanou!" — QUENTE de novo: o Luisinho chegou pertinho do presente
    ta = loc(2, 8.46)
    P[2] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={LU: per(CX + 40, turn=-0.15, acts=[AB(0.0, D[2] - 0.05)], keys=calor(0.4))},
                props={**sol(D[2], x=CX - 170, boca=(ta,), key="sol2"), **presente(D[2], x=CX - 175, key="pr2")}, sing=LU,
                fx=["calor"], calls=call(0.1, "QUENTE OU FRIO?", "laranja", dur=round(ta - 0.15, 2)) + call(ta, "ABANA, ABANA, ABANOU!", "vermelho"))
    # 4 "Quente ou frio? / Zum, zum! Tremeu, congelou!" — FRIO: a Laurinha com o picolé gelado, treme e vira estátua
    tz, tt, tc = loc(3, 12.05), loc(3, 12.81), loc(3, 13.20)
    P[3] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={LA: per(CX, segura="picole", acts=[TR(0.0, tz - 0.05), A("zum", tz, tc - tz - 0.05),
                                                           A("estatua", tc, D[3] - tc - 0.05)], keys=frio(0.05, tt))},
                props={}, sing=LA, fx=["neve"], calls=call(tz, "ZUM, ZUM! TREMEU, CONGELOU!", "azul"))
    # 5 "Você prefere quente ou frio?" — close: o Luisinho, de picolé na mão, pergunta pra criança
    P[4] = dict(bg=JARDIM, cam=cam((0, CX, 1.95, 580), (D[4], CX, 2.05, 580)),
                chars={LU: per(CX, segura="picole", acts=[A("apontar_camera", 0.1, D[4] - 0.15)])},
                props={}, sing=LU, calls=call(0.1, "E VOCÊ? QUENTE OU FRIO?", "laranja"))
    # 6 "Dá um joinha!" — a Laurinha com o JOINHA acima da cabeça
    P[5] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={LA: per(CX, acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LA, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — a mamãe chega acenando; o Luisinho aponta
    P[6] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={LU: per(CX - 140, 0.3, y=930, acts=[A("point", 0.3, D[6] - 0.35)]),
                       MA: per(CX + 380, -0.3, y=930, depth=1.3, acts=[A("walk", 0.0, 0.8, to_x=CX + 110), A("wave", 0.85, D[6] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e a Laurinha faz o ZUM
    tc, z1 = loc(7, 20.78), loc(7, 22.24)
    P[7] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[7] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 "Quente ou frio? Tchau! Zum, zum!" — o Luisinho abana, dá TCHAU e o último ZUM
    tt, tz = loc(8, 26.08), loc(8, 26.44)
    P[8] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={LU: per(CX, acts=[AB(0.0, tt - 0.05), A("wave", tt, tz - tt - 0.02), A("zum", tz, D[8] - tz - 0.05)],
                               keys=calor())},
                props=sol(D[8], boca=(0.3,), key="sol3"), sing=LU, fx=["calor"], calls=call(tt, "TCHAU!", "amarelo"))
    # 10 (fim instrumental) — a piada do clipe: o sol pisca… e o picolé do presente DERRETE
    P[9] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)), chars={},
                props={**sol(D[9], x=CX - 120, y=300, depth=0.4, pisca=0.6, boca=(2.2,), key="sol4"),
                       **presente(D[9], x=CX + 40, depth=0.55, aberto=1.0, com_picole=1.0, derrete=(0.9, 2.6), key="pr3")},
                sing=None, fx=["calor"], calls=call(1.2, "O PICOLÉ DERRETEU!", "rosa"))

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
    ELENCO = {"sol": "sol", "sol2": "sol", "sol3": "sol", "sol4": "sol", "pr": "presente", "pr2": "presente", "pr3": "presente"}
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

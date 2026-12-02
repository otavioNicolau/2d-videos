"""Roteiro PRÓPRIO do Short 13 "Dança da Gosma!" (02/12, mesmo jeito dos Shorts da Fofolucos 09–12).

A GOSMA molenga do Teco (prop `gosma`: derrete, estica, pula, sorri) ensina a DANÇA DA GOSMA na festa: cada monstrinho
DERRETE (`derreter` bracinho/cabeça/tudo) e LEVANTA NUM PULÃO; a gosma derrete e pula junto; no fim ela sorri e — PLOFT! —
vira uma poça e levanta de novo. Festa, Vila e escola; monstrinhos inteiros no quadro; sem texto por cima do joinha/botão;
nunca "monstro".

Base: `toonstudio short fofolucos/ep13-danca-da-gosma --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/shfo13_danca_da_gosma.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "fofolucos" / "ep13-danca-da-gosma-short" / "episode.json"
FESTA, VILA, ESCOLA = "mon_festa", "mon_vila", "mon_escola"
CX = 1300.0
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
GD = 0.7                            # a gosma = 0,7 × o tamanho do monstrinho (igual ao vídeo longo)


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


def call(t, text, color):
    return [{"t": round(t, 2), "text": text, "dur": 1.3, "color": color, "y": 170}]




def botao(d, aperta=(), z=4):
    ks = [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0)]
    for t in aperta:
        ks += [k(t, "out", aperta=1.0), k(t + 0.3, "in", aperta=0.0)]
    return {"botao": {"start": {"x": CX, "y": 300, "z": z, "depth": 0.55}, "exposure": 1, "keys": ks}}


def joinha():
    return {"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                       "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}


def fecha(e, sc, P, ELENCO):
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
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


def preparo(n_planos):
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == n_planos, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    return e, sc, (lambda i, tg: round(tg - ini[i], 3)), [s["duration"] for s in sc]

def gosma(x, d, depth=GD, y=1000, danca=True, pulos=(), derrete=None, lado=1.0, key="gm", z=3, sorri=1.0):
    """a GOSMA: `danca` = derrete e levanta no ritmo (4 batidas: derrete… PULÃO); `pulos` = pulões; `derrete` = (t, v)."""
    ks = [k(0, "step", sorri=sorri, lado=lado, derrete=0.0, pulo=0.0, estica=0.0, y=y)]
    if danca:
        cada = 1.76
        for i in range(int((d - 0.2) / cada) + 1):
            t = 0.1 + cada * i
            ks += [k(t + cada * 0.6, "out", derrete=0.7), k(t + cada * 0.78, "out", derrete=0.0),
                   k(t + cada * 0.8, "out", pulo=1.0), k(t + cada * 0.95, "in", pulo=0.0)]
    for t in pulos:
        ks += [k(t, "out", y=y - 150, pulo=1.0), k(t + 0.35, "in", y=y, pulo=0.0)]
    for t, v in (derrete or ()):
        ks.append(k(t, "out", derrete=v))
    ks = [q for q in ks if q["t"] < d - 0.04]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": sorted(ks, key=lambda q: q["t"])}}


def baloes(d, j=0):
    return {f"bal{i}": {"start": {"x": (CX - 230, CX + 230)[(i + j) % 2], "y": 380 + 60 * i, "z": 0, "sem_contorno": 1.0, "depth": 0.4}, "exposure": 1,
                        "keys": [k(0, "step", cor=float((i + j) % 4), enche=1.0, balanco=0.0), k(d - 0.03, "linear", balanco=round(d, 1))]}
            for i in range(2)}


def main() -> None:
    e, sc, loc, D = preparo(11)
    P = {}
    DR = lambda t, d, parte="tudo": A("derreter", t, d, parte=parte)
    # 1 "Dança da gosma!" — close na GOSMA que derrete e pula no ritmo
    P[0] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={}, props={**gosma(CX, D[0], depth=0.85), **baloes(D[0])}, sing=None, fx=["estrelas"],
                calls=call(loc(0, 0.273), "DANÇA DA GOSMA!", "verde"))
    # 2 "Derrete, derrete no chão!" — o TECO derrete todinho igual a gosma
    td = loc(1, 2.542)
    P[1] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={TE: per(CX - 110, 0.3, acts=[A("dance", 0.0, max(0.3, td - 0.05), style="gosma"), DR(td, D[1] - td - 0.05)])},
                props={**gosma(CX + 170, D[1], depth=0.55, derrete=((td, 0.9),), danca=False, lado=-1.0), **baloes(D[1], 1)},
                sing=TE, calls=call(td, "DERRETE, DERRETE!", "roxo"))
    # 3 "Dança da gosma! / Rawr! Levanta num pulão!" — o GOGO dá o RAWR e a gosma pula com ele no PULÃO
    tr, tp = loc(2, 5.893), loc(2, 7.413)
    P[2] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={GO: per(CX - 95, 0.3, acts=[A("dance", 0.0, tr - 0.05, style="gosma"), A("rawr", tr, tp - tr - 0.05),
                                                    A("jump", tp, 0.8)])},
                props=gosma(CX + 170, D[2], depth=0.55, danca=False, pulos=(tp,), lado=-1.0), sing=GO,
                calls=call(tr, "RAWR!", "vermelho") + call(tp, "PULÃO!", "laranja"))
    # 4 "Dança da gosma! / Derrete, derrete no chão!" — a MIMI derrete o bracinho… e a gosma derrete no chão
    td = loc(3, 9.439)
    P[3] = dict(bg=VILA, cam=cam((0, CX, 1.808), (D[3], CX, 1.808)),
                chars={MI: per(CX + 125, -0.3, acts=[A("dance", 0.0, td - 0.05, style="gosma"), DR(td, D[3] - td - 0.05, "bracinho")])},
                props=gosma(CX - 140, D[3], depth=0.55, danca=False, derrete=((td, 0.6), (td + 0.9, 1.0))), sing=MI,
                calls=call(loc(3, 8.113), "DANÇA DA GOSMA!", "verde") + call(td, "DERRETE!", "roxo"))
    # 5 "Dança da gosma! / Rawr! Levanta num pulão!" — o ZUZU faz a dança da gosma… RAWR! e PULÃO
    tr, tp = loc(4, 12.793), loc(4, 14.813)
    P[4] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={ZU: per(CX, acts=[A("dance", 0.0, tr - 0.05, style="gosma"), A("rawr", tr, tp - tr - 0.05), A("jump", tp, 0.8)])},
                props=baloes(D[4]), sing=ZU, calls=call(tr, "RAWR!", "vermelho") + call(tp, "LEVANTA NUM PULÃO!", "laranja"))
    # 6 "E você? Derrete no chão?" — close no BILU falando com a criança… e a cabeça derrete
    td = loc(5, 18.307)
    P[5] = dict(bg=ESCOLA, cam=cam((0, CX, 1.95, 580), (D[5], CX, 2.05, 580)),
                chars={BI: per(CX, acts=[A("apontar_camera", 0.1, td - 0.15), DR(td, D[5] - td - 0.05, "cabeca")])}, props={}, sing=BI,
                calls=call(0.1, "E VOCÊ?", "rosa") + call(td, "DERRETE NO CHÃO?", "verde"))
    # 7 "Dá um joinha!" — o Nhoque com o JOINHA acima da cabeça
    P[6] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)), chars={NH: per(CX, acts=[A("bacana", 0.1, D[6] - 0.15)])},
                props=joinha(), sing=NH, fx=["estrelas"], calls=[])
    # 8 "Chama o papai e a mamãe" — na Vila o Teco aponta e a Mimi acena
    P[7] = dict(bg=VILA, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)),
                chars={TE: per(CX - 130, 0.3, acts=[A("point", 0.2, D[7] - 0.25)]), MI: per(CX + 140, -0.3, acts=[A("wave", 0.3, D[7] - 0.35)])},
                props={}, sing=TE, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 9 "Pra se inscrever no canal! Rawr!" — o botão é clicado e o Gogo faz o RAWR
    tc, tr = loc(8, 25.393), loc(8, 25.993)
    P[8] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={GO: per(CX, acts=[A("point", 0.2, tr - 0.3), A("rawr", tr, D[8] - tr - 0.05)])},
                props=botao(D[8], aperta=(tc,)), sing=GO, fx=["coracoes"], calls=[])
    # 10 "Fofolucos! Tchau! Ploft!" — o Nhoque dá TCHAU e a gosma faz PLOFT
    tt, tp = loc(9, 29.493), loc(9, 30.073)
    P[9] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={NH: per(CX - 110, 0.3, acts=[A("dance", 0.0, tt - 0.05, style="gosma"), A("wave", tt, D[9] - tt - 0.05)])},
                props={**gosma(CX + 170, D[9], depth=0.55, danca=False, derrete=((tp, 1.0),), lado=-1.0), **baloes(D[9], 1)},
                sing=NH, calls=call(loc(9, 28.573), "FOFOLUCOS!", "roxo") + call(tt, "TCHAU!", "amarelo"))
    # 11 (fim) — PLOFT! a gosma vira poça… e levanta num pulão, sorrindo
    P[10] = dict(bg=ESCOLA, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)),
                 chars={}, props=gosma(CX, D[10], depth=0.85, danca=False, derrete=((0.05, 1.0), (0.8, 0.0)), pulos=(0.85,), key="gm2"),
                 sing=None, fx=["estrelas"], calls=call(0.05, "PLOFT!", "verde"))
    fecha(e, sc, P, {"gm": "gosma", "gm2": "gosma", "bal0": "balao", "bal1": "balao"})


if __name__ == "__main__":
    main()

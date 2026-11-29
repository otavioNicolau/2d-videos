"""Roteiro PRÓPRIO do Short 09 "Dente Mole de Monstrinho!" (28/11, mesmo jeito dos Shorts da Laurinha 17–34).

O NHOQUE e o DENTE MOLE: o dentão (prop `dente`) balança ACIMA DA CABEÇA dele; a turma balança junto; no "será que vai
cair já?" ele morde a MAÇÃ — NHAC! — e o dentinho fica grudado nela (brilha). Sala de jantar, parque e vila; monstrinhos
inteiros no quadro (chifres/antenas), nunca na frente da própria cor; sem texto por cima do joinha/botão.

Base: `toonstudio short fofolucos/ep09-dente-mole --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/shfo09_dente_mole.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "fofolucos" / "ep09-dente-mole-short" / "episode.json"
JAN, PAR, VILA = "mon_jantar", "mon_parque", "mon_vila"
CX = 1300.0
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"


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




def bolhas(d, n=3, j=0, y0=1000):
    return {f"bo{i}": {"start": {"x": (CX - 220, CX + 200, CX - 40, CX + 240)[(i + j) % 4], "y": y0, "z": 1, "depth": 0.3}, "exposure": 1,
                       "keys": [k(0, "step", y=y0, tam=1.0, balanco=0.0), k(d, "linear", y=200, balanco=round(d, 1))]} for i in range(n)}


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


def dente(x=CX, y=440, depth=0.45, d=3.0, ritmo=1.1, cai=None, sorri=1.0, brilho=0.0, key="dt", z=5):
    ks = [k(0, "step", balanca=0.0, forca=1.0, sorri=sorri, cai=0.0, brilho=brilho), k(d, "linear", balanca=round(d * ritmo, 2))]
    if cai is not None:
        ks += [k(cai, "out", cai=1.0)]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def maca(x, y, depth=0.5, d=3.0, mordida=None, dente_=None, brilho=0.0, key="mc", z=5):
    ks = [k(0, "step", mordida=0.0 if mordida is not None else 1.0, dente=0.0 if dente_ is not None else 1.0, brilho=brilho, rola=0.0),
          k(d, "linear", rola=round(d * 0.4, 2))]
    if mordida is not None:
        ks += [k(mordida, "out", mordida=1.0)]
    if dente_ is not None:
        ks += [k(dente_, "out", dente=1.0, brilho=1.0)]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def mesa(x=CX + 380):
    return {"mesa": {"start": {"x": x, "y": 935, "z": 1, "depth": 0.6}, "exposure": 1, "keys": [k(0, "step", tom=1.0)]}}


def main() -> None:
    e, sc, loc, D = preparo(12)
    P = {}
    # 1 "Dente mole de monstrinho! / Balança pra lá e pra cá!" — o NHOQUE dança e o DENTÃO acima da cabeça balança
    P[0] = dict(bg=JAN, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={NH: per(CX, acts=[A("dance", 0.0, D[0], style="cabeca")])},
                props=dente(d=D[0]), sing=NH,
                calls=call(loc(0, 0.05), "DENTE MOLE DE MONSTRINHO!", "vermelho") + call(loc(0, 1.95), "PRA LÁ E PRA CÁ!", "azul"))
    # 2 "Dente mole! / Rawr! Será que vai cair já?" — close no Nhoque: RAWR… e o dente balança mais rápido
    tr = loc(1, 5.37)
    P[1] = dict(bg=JAN, cam=cam((0, CX, 2.0, 560), (D[1], CX, 2.15, 560)),
                chars={NH: per(CX, acts=[A("dance", 0.0, tr - 0.05, style="cabeca"), A("rawr", tr, 1.4), A("pensar", tr + 1.5, D[1] - tr - 1.55)])},
                props=dente(y=470, depth=0.38, d=D[1], ritmo=2.0), sing=NH, calls=call(loc(1, 5.93), "SERÁ QUE VAI CAIR JÁ?", "roxo"))
    # 3 "Dente mole! / Balança pra lá e pra cá!" — a MIMI e o BILU balançam juntinhos (o dente no meio, lá em cima)
    P[2] = dict(bg=JAN, cam=cam((0, CX, 1.808), (D[2], CX, 1.808)),
                chars={MI: per(CX - 140, 0.3, acts=[A("dance", 0.0, D[2], style="cabeca")]),
                       BI: per(CX + 150, -0.3, acts=[A("dance", 0.1, D[2] - 0.1, style="cabeca")])},
                props=dente(y=420, depth=0.36, d=D[2]), sing=MI, calls=call(loc(2, 8.91), "BALANÇA!", "azul"))
    # 4 "Dente mole! / Rawr! Será que vai cair já?" — o Nhoque morde a MAÇÃ: NHAC! e o dente fica grudado nela
    tc = loc(3, 13.61)
    P[3] = dict(bg=PAR, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={NH: per(CX - 130, 0.3, acts=[A("eat", tc - 0.6, 0.8), A("take", tc + 0.3, D[3] - tc - 0.35)])},
                props=maca(CX + 140, 1000, d=D[3], mordida=tc, dente_=tc + 0.1), sing=NH,
                calls=call(loc(3, 12.37), "RAWR!", "vermelho") + call(tc, "NHAC!", "laranja"))
    # 5 "E você? Tem dente mole?" — close no Nhoque sorrindo com a janelinha, falando com a criança
    P[4] = dict(bg=JAN, cam=cam((0, CX, 2.2, 600), (D[4], CX, 2.35, 600)),
                chars={NH: per(CX, acts=[A("apontar_camera", 0.1, 1.6), A("sorriso", 1.8, D[4] - 1.85)])}, props={}, sing=NH,
                calls=call(0.2, "E VOCÊ?", "rosa"))
    # 6 "Dá um joinha!" — o Teco com o JOINHA acima da cabeça
    P[5] = dict(bg=JAN, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={TE: per(CX, acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props=joinha(), sing=TE, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — na vila o Bilu aponta e a Mimi acena
    P[6] = dict(bg=VILA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={BI: per(CX - 130, 0.3, acts=[A("point", 0.2, D[6] - 0.25)]), MI: per(CX + 140, -0.3, acts=[A("wave", 0.3, D[6] - 0.35)])},
                props={}, sing=BI, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal! Rawr!" — o botão é clicado e o Gogo faz o RAWR
    tc, tr = loc(7, 21.91), loc(7, 22.57)
    P[7] = dict(bg=JAN, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={GO: per(CX, acts=[A("point", 0.2, tr - 0.3), A("rawr", tr, D[7] - tr - 0.05)])},
                props=botao(D[7], aperta=(tc,)), sing=GO, fx=["coracoes"], calls=[])
    # 9 (respiro) — o Nhoque faz RAWR de pertinho
    P[8] = dict(bg=JAN, cam=cam((0, CX, 2.2, 600), (D[8], CX, 2.3, 600)), chars={NH: per(CX, acts=[A("rawr", 0.0, D[8] - 0.05)])},
                props={}, sing=None, calls=[])
    # 10 "Fofolucos! Tchau!" — o Teco, o Nhoque e a Mimi dão TCHAU na vila
    tt = loc(9, 27.01)
    P[9] = dict(bg=VILA, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={TE: per(CX - 150, 0.3, y=960, depth=0.78, z=2, acts=[A("wave", tt - 0.3, D[9] - tt + 0.25)]),
                       NH: per(CX, 0.15, acts=[A("dance", 0.0, tt - 0.05, style="festa"), A("wave", tt, D[9] - tt - 0.05)]),
                       MI: per(CX + 150, -0.3, y=960, depth=0.78, z=2, acts=[A("wave", tt - 0.2, D[9] - tt + 0.15)])},
                props={}, sing=NH, calls=call(loc(9, 25.45), "FOFOLUCOS!", "roxo") + call(tt, "TCHAU!", "amarelo"))
    # 11 (fim) — a MAÇÃ com o dentinho grudado brilha… e o Nhoque ri
    P[10] = dict(bg=PAR, cam=cam((0, CX, 1.808), (D[10], CX, 1.95)),
                 chars={NH: per(CX - 130, 0.3, acts=[A("laugh", 0.3, D[10] - 0.35)])},
                 props=maca(CX + 140, 1000, d=D[10], brilho=1.0), sing=None, fx=["estrelas"], calls=call(0.4, "ACHOU O DENTE!", "amarelo"))
    # 12 (fim) — o RAWR banguela do Nhoque
    P[11] = dict(bg=JAN, cam=cam((0, CX, 2.0, 560), (D[11], CX, 2.2, 560)),
                 chars={NH: per(CX, acts=[A("rawr", 0.3, 1.4), A("sorriso", 1.9, D[11] - 1.95)])}, props={}, sing=None, fx=["estrelas"],
                 calls=call(0.3, "RAWR!", "vermelho"))
    fecha(e, sc, P, {"dt": "dente", "mc": "maca", "mesa": "mesa"})


if __name__ == "__main__":
    main()

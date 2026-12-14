"""Roteiro PRÓPRIO do Short 16 "Dança do Fantasminha!" (12/12, mesmo jeito dos Shorts da Fofolucos 09–15).

O QUINTAL da Vila Monstrinha no 3º refrão do clipe: TODO MUNDO FANTASMINHA (canal `lencol`, `lencol_cor` branco/azul/rosa)
e o VARAL vazio atrás. Cada frase um monstrinho: "flutua, flutua, levinho!" (passo `flutua`), "rawr! some e aparece
rapidinho!" de pertinho (`rawr` + `some_aparece`); o Bilu fantasminha de chifrinho e um olhão só. Convite no quintal (sem
fundo gráfico); no fim a piada do clipe: o VENTO leva os lençóis de volta pro varal (`lencol` 1 → 0, o varal enche) e a
turma ri. Monstrinhos inteiros no quadro; fantasminha branco nunca na frente de lençol branco (o varal fica vazio até o
fim e, no fim, quem estava de branco já está descoberto); sem texto por cima do joinha/botão; nunca "monstro".

Base: `toonstudio short fofolucos/ep16-danca-do-fantasminha --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/shfo16_danca_do_fantasminha.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "fofolucos" / "ep16-danca-do-fantasminha-short" / "episode.json"
QUI = "mon_quintal"                     # só o quintal da história (convites também, sem fundo gráfico)
CX = 1300.0
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
BRANCO, AZUL, ROSA = 0, 1, 2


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


def fant(cor=BRANCO):
    """de FANTASMINHA: o lençol vestido."""
    return [k(0, "step", lencol=1.0, lencol_cor=float(cor))]


def voa_lencol(cor, t0, t1, vento=1.0):
    """o vento leva o lençol: 1 → 0 entre t0 e t1 (no meio ele está NO AR)."""
    return [k(0, "step", lencol=1.0, lencol_cor=float(cor), lencol_vento=float(vento)), k(t0, "linear", lencol=0.97),
            k(t1, "linear", lencol=0.0)]


def varal(d, x=CX, depth=0.5, vazio=1.0, rajada=None, enche=None, key="vr"):
    """o VARAL no fundo, atrás da linha dos pés: os lençóis balançam; `enche` = t em que voltam todos."""
    ks = [k(0, "step", falta=0.0, vazio=float(vazio), forte=0.0, vento=0.0), k(d - 0.04, "linear", vento=round(d * 0.9, 2))]
    if rajada:
        ks += [k(rajada[0], "out", forte=1.0), k(rajada[1], "out", forte=0.0)]
    if enche is not None:
        ks.append(k(enche, "step", vazio=0.0))
    return {key: {"start": {"x": x, "y": 950, "z": 0, "sem_contorno": 1.0, "depth": depth}, "exposure": 1,
                  "keys": sorted(ks, key=lambda q: q["t"])}}


def botao(d, aperta=(), y=300):
    ks = [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0)]
    for t in aperta:
        ks += [k(t, "out", aperta=1.0), k(t + 0.3, "in", aperta=0.0)]
    return {"botao": {"start": {"x": CX, "y": y, "z": 4, "depth": 0.55}, "exposure": 1, "keys": ks}}


def joinha():
    return {"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                       "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 15, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)                                   # noqa: E731
    D = [s["duration"] for s in sc]
    P = {}
    FL = lambda t, d: A("dance", t, d, style="flutua")                           # noqa: E731
    SA = lambda t, d: A("dance", t, d, style="some_aparece")                     # noqa: E731
    DANCA = lambda t=0.1: call(t, "DANÇA DO FANTASMINHA!", "roxo")               # noqa: E731
    FLUTUA = lambda t: call(t, "FLUTUA, FLUTUA, LEVINHO!", "azul")               # noqa: E731
    SOME = lambda t: call(t, "RAWR! SOME E APARECE!", "vermelho")                # noqa: E731

    # 1 "Dança do fantasminha!" — a MIMI de fantasminha rosa no quintal, o varal vazio atrás
    P[0] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={MI: per(CX, acts=[FL(0.0, D[0] - 0.05)], keys=fant(ROSA))}, props=varal(D[0]), sing=MI, calls=DANCA())
    # 2 "Flutua, flutua, levinho!" — o TECO, o primeiro fantasminha (branco), boiando
    P[1] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={TE: per(CX, acts=[FL(0.0, D[1] - 0.05)], keys=fant(BRANCO))}, props={}, sing=TE, fx=["estrelas"],
                calls=FLUTUA(loc(1, 2.42)))
    # 3 "Dança do fantasminha!" — o BILU fantasminha: chifrinho e um olhão de fora
    P[2] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={BI: per(CX, acts=[FL(0.0, D[2] - 0.05)], keys=fant(BRANCO))}, props=varal(D[2], key="vr2"), sing=BI,
                calls=DANCA(loc(2, 4.12)))
    # 4 "Rawr! Some e aparece rapidinho!" — de pertinho: o ZUZU (azul) faz RAWR, some… e aparece
    tr = max(0.05, loc(3, 5.92))
    P[3] = dict(bg=QUI, cam=cam((0, CX, 1.95, 580), (D[3], CX, 2.05, 580)),
                chars={ZU: per(CX, acts=[A("rawr", tr, 0.6), SA(tr + 0.65, D[3] - tr - 0.7)], keys=fant(AZUL))}, props={}, sing=ZU,
                calls=SOME(tr))
    # 5 "Dança do fantasminha!" — o GOGO de fantasminha rosa (os olhinhos das antenas de fora)
    P[4] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={GO: per(CX, acts=[FL(0.0, D[4] - 0.05)], keys=fant(ROSA))}, props=varal(D[4], key="vr4"), sing=GO,
                calls=DANCA(loc(4, 7.68)))
    # 6 "Flutua, flutua, levinho!" — o NHOQUE de fantasminha azul
    P[5] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[5], CX, 1.9)),
                chars={NH: per(CX, acts=[FL(0.0, D[5] - 0.05)], keys=fant(AZUL))}, props={}, sing=NH, fx=["estrelas"],
                calls=FLUTUA(loc(5, 9.38)))
    # 7 "Dança do fantasminha!" — o Teco e o Bilu, dois fantasminhas, juntinhos
    P[6] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[6], CX, 1.9)),
                chars={TE: per(CX - 125, 0.3, depth=0.85, acts=[FL(0.0, D[6] - 0.05)], keys=fant(BRANCO)),
                       BI: per(CX + 125, -0.3, depth=0.85, acts=[FL(0.1, D[6] - 0.15)], keys=fant(BRANCO))},
                props=varal(D[6], key="vr6"), sing=TE, calls=DANCA(loc(6, 11.08)))
    # 8 "Rawr! Some e aparece rapidinho!" — de pertinho: o BILU, RAWR, some e aparece
    tr = max(0.05, loc(7, 12.86))
    P[7] = dict(bg=QUI, cam=cam((0, CX, 1.95, 580), (D[7], CX, 2.05, 580)),
                chars={BI: per(CX, acts=[A("rawr", tr, 0.6), SA(tr + 0.65, D[7] - tr - 0.7)], keys=fant(BRANCO))}, props={},
                sing=BI, calls=SOME(tr))
    # 9 "E você? Flutua levinho?" — o Teco fala com a criança… e flutua
    tf = loc(8, 16.82)
    P[8] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={TE: per(CX, acts=[A("apontar_camera", 0.1, tf - 0.15), FL(tf, D[8] - tf - 0.05)], keys=fant(BRANCO))},
                props={}, sing=TE, calls=call(0.1, "E VOCÊ? FLUTUA LEVINHO?", "rosa"))
    # 10 "Dá um joinha!" — a Mimi fantasminha com o JOINHA acima da cabeça
    P[9] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[9], CX, 1.808)),
                chars={MI: per(CX, acts=[A("bacana", 0.1, D[9] - 0.15)], keys=fant(ROSA))}, props=joinha(), sing=MI,
                fx=["estrelas"], calls=[])
    # 11 "Chama o papai e a mamãe" — o Bilu aponta e o Gogo acena
    P[10] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[10], CX, 1.808)),
                 chars={BI: per(CX - 125, 0.3, depth=0.85, acts=[A("point", 0.2, D[10] - 0.25)], keys=fant(BRANCO)),
                        GO: per(CX + 125, -0.3, depth=0.85, acts=[A("wave", 0.3, D[10] - 0.35)], keys=fant(ROSA))},
                 props={}, sing=BI, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 12 "Pra se inscrever no canal! Rawr!" — o botão é clicado e o Zuzu faz o RAWR
    tc, tr = loc(11, 23.62), loc(11, 25.00)
    P[11] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[11], CX, 1.808)),
                 chars={ZU: per(CX, acts=[A("point", 0.2, tr - 0.3), A("rawr", tr, D[11] - tr - 0.05)], keys=fant(AZUL))},
                 props=botao(D[11], aperta=(max(0.6, tc), tr)), sing=ZU, fx=["coracoes"], calls=[])
    # 13 "Fofolucos! Tchau! Rawr!" — a Mimi, o Teco e o Nhoque fantasminhas dão TCHAU; o Teco fecha com o RAWR
    tt, tr = loc(12, 29.82), loc(12, 30.14)
    P[12] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[12], CX, 1.9)),
                 chars={MI: per(CX - 185, 0.3, y=960, depth=0.72, z=2, acts=[A("wave", 0.1, D[12] - 0.15)], keys=fant(ROSA)),
                        TE: per(CX, depth=0.88, acts=[A("wave", tt, tr - tt - 0.02), A("rawr", tr, D[12] - tr - 0.05)],
                                keys=fant(BRANCO)),
                        NH: per(CX + 185, -0.3, y=960, depth=0.72, z=2, acts=[A("wave", 0.2, D[12] - 0.25)], keys=fant(AZUL))},
                 props={}, sing=TE, calls=call(0.05, "FOFOLUCOS! TCHAU!", "roxo"))
    # 14 (instrumental) — a PIADA: o VENTO leva os lençóis de volta pro varal
    d13 = D[13]
    P[13] = dict(bg=QUI, cam=cam((0, CX, 1.808), (d13, CX, 1.9)),
                 chars={TE: per(CX - 125, 0.3, depth=0.85, acts=[A("shock_reaction", 0.2, 0.9), A("laugh", 1.15, d13 - 1.2)],
                                keys=voa_lencol(BRANCO, 0.3, 1.0, vento=1.0)),
                        BI: per(CX + 125, -0.3, depth=0.85, acts=[A("shock_reaction", 0.3, 0.9), A("laugh", 1.25, d13 - 1.3)],
                                keys=voa_lencol(BRANCO, 0.4, 1.1, vento=-1.0))},
                 props=varal(d13, depth=0.8, rajada=(0.15, d13 - 0.2), enche=1.2, key="vf"), sing=None,
                 calls=call(0.3, "O VENTO LEVOU!", "azul"))
    # 15 (instrumental) — os lençóis de volta no varal: o Teco e o Bilu se abraçam rindo
    P[14] = dict(bg=QUI, cam=cam((0, CX, 1.808), (D[14], CX, 1.85)),
                 chars={TE: per(CX - 165, 0.3, y=1000, depth=0.7, z=4, acts=[A("laugh", 0.1, 1.0), A("abraco", 1.15, D[14] - 1.2)]),
                        BI: per(CX + 165, -0.3, y=1000, depth=0.7, z=4, acts=[A("laugh", 0.2, 0.9), A("wave", 1.15, D[14] - 1.2)])},
                 props=varal(D[14], vazio=0.0, depth=0.8, key="vf2"), sing=None, fx=["estrelas"], calls=[])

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
    ELENCO = {"joinha": "joinha", "botao": "botao_inscrever"}
    usados = {n for s in sc for n in list(s["characters"]) + list(s.get("props") or {})}
    e["cast"] = {n: c for n, c in e["cast"].items() if n in usados}           # a base trazia gente de fora (dupla da Laurinha)
    for n in usados:
        if n not in e["cast"]:
            e["cast"][n] = {"character": ELENCO.get(n, "varal" if n.startswith("v") else n)}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short) · elenco: {sorted(e['cast'])}")


if __name__ == "__main__":
    main()

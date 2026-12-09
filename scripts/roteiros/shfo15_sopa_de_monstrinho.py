"""Roteiro PRÓPRIO do Short 15 "Sopa de Monstrinho!" (07/12, mesmo jeito dos Shorts da Fofolucos 09–14).

A COZINHA DA SOPA: cada frase um monstrinho mexe o CALDEIRÃO (estilo `mexe_caldeirao`, colher de pau) — o Nhoque de
cozinheiro (chapéu e avental), a minhoca de gelatina e o olho de bala boiando de pertinho, o "RAWR! uma colher na mão!" com
a colher pra cima; no fim a piada do clipe: o Zuzu LAMBEU o caldeirão até o fundo e o Nhoque leva um susto. Monstrinhos
inteiros no quadro; o caldeirão ~0,6 do tamanho do monstrinho, na FRENTE (quem mexe fica atrás); sem texto por cima do
joinha/botão; nunca "monstro".

Base: `toonstudio short fofolucos/ep15-sopa-de-monstrinho --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/shfo15_sopa_de_monstrinho.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "fofolucos" / "ep15-sopa-de-monstrinho-short" / "episode.json"
COZ, JAN = "mon_cozinha", "mon_jantar"            # 07/12: só os lugares da sopa (sem festa/parque/vila)
CX = 1300.0
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
MON = {BI, TE, GO, MI, ZU, NH}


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


def chef(x, colher=True, **kw):
    """o NHOQUE cozinheiro (chapéu e avental); com a colher de pau na mão só no RAWR (mexendo o caldeirão, a colher na
    mão ficava na frente da carinha — o caldeirão já tem a colher dele rodando)."""
    return per(x, cozinheiro=1.0, **({"holding": "colher"} if colher else {}), **kw)


def A(do, t, dur, **kw):
    return {"do": do, "t": round(t, 3), "dur": round(max(0.3, dur), 3), **kw}


def k(t, ease=None, **pose):
    d = {"t": round(max(0.0, t), 3), "pose": pose}
    if ease:
        d["ease"] = ease
    return d


def call(t, text, color):
    return [{"t": round(t, 2), "text": text, "dur": 1.3, "color": color, "y": 170}]


def MEXE(t, d):
    return A("dance", t, d, style="mexe_caldeirao")


def caldeirao(d, x=CX, y=1020, depth=0.36, cheio=1.0, minhoca=1.0, olho=1.0, mexe=True, lambe=None, respinga=None, z=4, key="cd"):
    """o CALDEIRÃO (chapado sem contorno) na frente: borbulha, fumacinha, colher rodando; `lambe` = t em que a sopa some."""
    d = max(0.6, d)
    ks = [k(0, "step", cheio=cheio, minhoca=minhoca, olho=olho, respinga=0.0, mexe=0.05 if mexe else 0.0, borbulha=0.0, fumaca=0.0),
          {**k(d - 0.06, "linear", borbulha=round(d * 1.5, 2)), "in": round(d - 0.09, 3)},
          {**k(d - 0.06, "linear", fumaca=round(d * 0.8, 2)), "in": round(d - 0.09, 3)}]
    if mexe:
        ks.append({**k(d - 0.06, "linear", mexe=round(d * 1.1, 2)), "in": round(d - 0.09, 3)})
    if lambe is not None:
        ks.append(k(lambe, "out", cheio=0.0))
    if respinga is not None:
        ks += [k(respinga, "out", respinga=1.0), k(respinga + 0.6, "in", respinga=0.0)]
    return {key: {"start": {"x": x, "y": y, "z": z, "sem_contorno": 1.0, "depth": depth}, "exposure": 1,
                  "keys": sorted(ks, key=lambda q: q["t"])}}


def botao(d, aperta=(), z=4, y=300):
    ks = [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0)]
    for t in aperta:
        ks += [k(t, "out", aperta=1.0), k(t + 0.3, "in", aperta=0.0)]
    return {"botao": {"start": {"x": CX, "y": y, "z": z, "depth": 0.55}, "exposure": 1, "keys": ks}}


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
    usados = {n for s in sc for n in list(s["characters"]) + list(s.get("props") or {})}
    e["cast"] = {n: c for n, c in e["cast"].items() if n in usados}           # a base trazia gente de fora (dupla da Laurinha)
    for n in usados:
        if n not in e["cast"]:
            e["cast"][n] = {"character": ELENCO.get(n, n)}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short) · elenco: {sorted(e['cast'])}")


def preparo(n_planos):
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == n_planos, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    return e, sc, (lambda i, tg: round(tg - ini[i], 3)), [s["duration"] for s in sc]


def main() -> None:
    e, sc, loc, D = preparo(18)
    P = {}
    # 1 "Sopa de monstrinho!" — o NHOQUE cozinheiro atrás do caldeirão, mexendo
    P[0] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={NH: chef(CX, colher=False, y=930, z=2, acts=[MEXE(0.0, D[0] - 0.05)])},
                props=caldeirao(D[0]), sing=NH, fx=["estrelas"], calls=call(0.1, "SOPA DE MONSTRINHO!", "laranja"))
    # 2 "Mexe, mexe o caldeirão!" — a MIMI na sala de jantar mexe com a colher
    P[1] = dict(bg=JAN, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={MI: per(CX, y=930, z=2, acts=[MEXE(0.0, D[1] - 0.05)])},
                props=caldeirao(D[1], key="cd1"), sing=MI, calls=call(loc(1, 2.0), "MEXE, MEXE O CALDEIRÃO!", "verde"))
    # 3 "Sopa de monstrinho!" — de pertinho: a minhoca de gelatina e o olho de bala boiando (de mentirinha!)
    P[2] = dict(bg=COZ, cam=cam((0, CX, 1.95, 580), (D[2], CX, 2.05, 580)), chars={},
                props=caldeirao(D[2], y=1000, depth=0.6, key="cd2", respinga=0.5), sing=None, fx=["estrelas"],
                calls=call(loc(2, 3.9), "MINHOCA DE GELATINA!", "verde"))
    # 4 "Rawr! Uma colher na mão!" — o GOGO na mesa do jantar: RAWR com a colher pra cima (07/12: sem festa — não é desta história)
    tr = max(0.05, loc(3, 5.5))
    P[3] = dict(bg=JAN, cam=cam((0, CX, 1.95, 580), (D[3], CX, 2.05, 580)),
                chars={GO: per(CX, holding="colher", acts=[A("rawr", tr, D[3] - tr - 0.05)])},
                props={}, sing=GO, calls=call(tr, "RAWR! UMA COLHER NA MÃO!", "vermelho"))
    # 5 "Sopa de monstrinho!" — o TECO mexe o caldeirão na sala de jantar (07/12: sem parque)
    P[4] = dict(bg=JAN, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={TE: per(CX, y=930, z=2, acts=[MEXE(0.0, D[4] - 0.05)])},
                props=caldeirao(D[4], key="cd4"), sing=TE, calls=call(0.1, "SOPA DE MONSTRINHO!", "laranja"))
    # 6 "Mexe, mexe o caldeirão!" — close no BILU fazendo o passo (as mãos rodando)
    P[5] = dict(bg=JAN, cam=cam((0, CX, 1.95, 580), (D[5], CX, 2.05, 580)),
                chars={BI: per(CX, acts=[MEXE(0.0, D[5] - 0.05)])}, props={}, sing=BI,
                calls=call(0.05, "MEXE, MEXE!", "verde"))
    # 7 "Sopa de monstrinho!" — o ZUZU espia o caldeirão e passa a língua: hmmm!
    P[6] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[6], CX, 1.9)),
                chars={ZU: per(CX, y=930, z=2, acts=[A("look_around", 0.0, 0.9), A("lingua", 1.0, D[6] - 1.05)])},
                props=caldeirao(D[6], mexe=False, key="cd6"), sing=ZU, calls=call(loc(6, 10.9), "SOPA DE MONSTRINHO!", "laranja"))
    # 8 "Rawr! Uma colher na mão!" — o NHOQUE cozinheiro: RAWR com a colher
    tr = max(0.05, loc(7, 12.8))
    P[7] = dict(bg=COZ, cam=cam((0, CX, 1.95, 580), (D[7], CX, 2.05, 580)),
                chars={NH: chef(CX, acts=[A("rawr", tr, D[7] - tr - 0.05)])}, props={}, sing=NH, fx=["estrelas"],
                calls=call(tr, "RAWR! UMA COLHER NA MÃO!", "vermelho"))
    # 9 "E você? Mexe o caldeirão?" — o Nhoque fala com a criança… e mexe
    tm = loc(8, 15.9)
    P[8] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={NH: chef(CX, colher=False, y=930, z=2, acts=[A("apontar_camera", 0.1, tm - 0.15), MEXE(tm, D[8] - tm - 0.05)])},
                props=caldeirao(D[8], key="cd8"), sing=NH, calls=call(0.1, "E VOCÊ? MEXE O CALDEIRÃO?", "rosa"))
    # 10 "Dá um joinha!" — a Mimi com o JOINHA acima da cabeça
    P[9] = dict(bg=JAN, cam=cam((0, CX, 1.808), (D[9], CX, 1.808)), chars={MI: per(CX, acts=[A("bacana", 0.1, D[9] - 0.15)])},
                props=joinha(), sing=MI, fx=["estrelas"], calls=[])
    # 11 "Chama o papai e a mamãe" — pra mesa do jantar: o Teco aponta e o Bilu acena
    P[10] = dict(bg=JAN, cam=cam((0, CX, 1.808), (D[10], CX, 1.808)),
                 chars={TE: per(CX - 130, 0.3, acts=[A("point", 0.2, D[10] - 0.25)]), BI: per(CX + 140, -0.3, acts=[A("wave", 0.3, D[10] - 0.35)])},
                 props={}, sing=TE, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 12 "Pra se inscrever no canal!" — o botão é clicado, o Gogo aponta
    tc = loc(10, 25.0) - D[10]
    tc = loc(11, 25.3)
    P[11] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[11], CX, 1.808)),
                 chars={GO: per(CX, acts=[A("point", 0.2, D[11] - 0.25)])},
                 props=botao(D[11], aperta=(max(0.6, tc),), y=420), sing=GO, fx=["coracoes"], calls=[])   # botão abaixo do relógio
    # 13 "… Rawr!" — o ZUZU de pertinho: RAWR!
    tr = max(0.05, loc(12, 27.56))
    P[12] = dict(bg=COZ, cam=cam((0, CX, 1.95, 580), (D[12], CX, 2.05, 580)),
                 chars={ZU: per(CX, acts=[A("rawr", tr, D[12] - tr - 0.05)])}, props={}, sing=ZU,
                 calls=call(tr, "RAWR!", "vermelho"))
    # 14 "Fofolucos! Tchau! Rawr!" — o Bilu, o Nhoque e a Mimi dão TCHAU na cozinha
    tt = loc(13, 30.87)
    P[13] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[13], CX, 1.9)),
                 chars={BI: per(CX - 185, 0.3, y=960, depth=0.72, z=2, acts=[A("wave", 0.1, D[13] - 0.15)]),
                        NH: chef(CX, depth=0.88, acts=[A("wave", max(0.05, tt), D[13] - tt - 0.05)]),
                        MI: per(CX + 185, -0.3, y=960, depth=0.72, z=2, acts=[A("wave", 0.2, D[13] - 0.25)])},
                 props={}, sing=NH, calls=call(0.05, "FOFOLUCOS! TCHAU!", "roxo"))
    # 15 (instrumental) — a PIADA: o Zuzu lambeu o caldeirão até o fundo!
    P[14] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[14], CX, 1.95, 580)),
                 chars={ZU: per(CX, y=930, z=2, acts=[A("lingua", 0.1, D[14] - 0.15)])},
                 props=caldeirao(D[14], mexe=False, minhoca=0.0, olho=0.0, cheio=0.6, lambe=round(D[14] * 0.7, 2), key="cd14"),
                 sing=None, calls=call(0.2, "LAMBEU ATÉ O FUNDO!", "laranja"))
    # 16 (instrumental) — o Nhoque olha o caldeirão vazio… e ri
    P[15] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[15], CX, 1.9)),
                 chars={NH: chef(CX, colher=False, y=930, z=2, expr="surprised", acts=[A("shock_reaction", 0.1, 1.0), A("laugh", 1.15, D[15] - 1.2)])},
                 props=caldeirao(D[15], mexe=False, cheio=0.0, minhoca=0.0, olho=0.0, key="cd15"), sing=None,
                 calls=call(0.2, "ACABOU A SOPA!", "verde"))
    # 17 "Fofolucos! Tchau!" — o Teco, o Gogo e o Zuzu de tchau na mesa do jantar
    tt = loc(16, 39.27)
    P[16] = dict(bg=JAN, cam=cam((0, CX, 1.808), (D[16], CX, 1.9)),
                 chars={TE: per(CX - 185, 0.3, y=960, depth=0.72, z=2, acts=[A("wave", 0.1, D[16] - 0.15)]),
                        GO: per(CX, depth=0.88, acts=[A("wave", max(0.05, tt), D[16] - tt - 0.05)]),
                        ZU: per(CX + 185, -0.3, y=960, depth=0.72, z=2, acts=[A("wave", 0.2, D[16] - 0.25)])},
                 props={}, sing=GO, calls=call(0.05, "FOFOLUCOS! TCHAU!", "roxo"))
    # 18 "Rawr!" — o NHOQUE cozinheiro fecha com o RAWR
    tr = max(0.1, loc(17, 40.33))
    P[17] = dict(bg=COZ, cam=cam((0, CX, 1.95, 580), (D[17], CX, 2.05, 580)),
                 chars={NH: chef(CX, acts=[A("rawr", tr, D[17] - tr - 0.05)])}, props={}, sing=NH, fx=["estrelas"],
                 calls=call(tr, "RAWR!", "vermelho"))
    fecha(e, sc, P, {"cd": "caldeirao", "cd1": "caldeirao", "cd2": "caldeirao", "cd4": "caldeirao", "cd6": "caldeirao",
                     "cd8": "caldeirao", "cd14": "caldeirao", "cd15": "caldeirao", "joinha": "joinha", "botao": "botao_inscrever"})


if __name__ == "__main__":
    main()

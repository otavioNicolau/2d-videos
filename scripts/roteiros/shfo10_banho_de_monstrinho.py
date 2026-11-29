"""Roteiro PRÓPRIO do Short 10 "Banho de Monstrinho!" (28/11, mesmo jeito dos Shorts da Laurinha 17–34).

O BANHO DA MIMI: na BANHEIRA de espuma ela esfrega a cabeça e a orelha, RAWR e a espuma voa; o Teco esfrega o chifrinho,
o Zuzu escorrega no SABONETE; ela SACODE pra secar e o pelo ESTUFA (canal `estufa`) — vira uma nuvem rosa que quica. Banheiro
e cozinha; monstrinhos inteiros no quadro; sem texto por cima do joinha/botão.

Base: `toonstudio short fofolucos/ep10-banho-de-monstrinho --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/shfo10_banho_de_monstrinho.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "fofolucos" / "ep10-banho-de-monstrinho-short" / "episode.json"
BAN, COZ = "mon_banheiro", "mon_cozinha"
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

NA_BANHEIRA = 990 - 255


def banheira(d, x=CX, espuma=0.75, respingo=None, depth=0.62, key="bh", z=4):
    ks = [k(0, "step", espuma=espuma, patinho=1.0, respingo=0.0, bolhas=0.0), k(d, "linear", bolhas=round(d * 1.2, 2))]
    if respingo is not None:
        ks += [k(respingo, "out", respingo=1.0)]
    return {key: {"start": {"x": x, "y": 935, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def sabonete(x, y, d, depth=0.4, pulos=(), key="sb", z=5):
    ks = [k(0, "step", bolhas=1.0, pulo=0.0)] + [kk for t in pulos for kk in (k(t, pulo=0.0), k(t + 0.2, "out", pulo=1.0), k(t + 0.4, "in", pulo=0.0))]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def main() -> None:
    e, sc, loc, D = preparo(12)
    P = {}
    E_ = lambda onde, t, d: A("esfregar", t, d, onde=onde)
    # 1 "Banho de monstrinho! / Esfrega, esfrega, esfregão!" — a MIMI na banheira de espuma esfrega a cabeça
    P[0] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={MI: per(CX, y=NA_BANHEIRA, z=2, acts=[E_("cabeca", 0.1, D[0] - 0.15)])},
                props={**banheira(D[0]), **bolhas(D[0])}, sing=MI,
                calls=call(loc(0, 0.17), "BANHO DE MONSTRINHO!", "azul") + call(loc(0, 1.97), "ESFREGA, ESFREGÃO!", "verde"))
    # 2 "Banho! / Rawr! Espuma pelo chão!" — close: a Mimi esfrega a orelha… RAWR! e a espuma voa
    tr = loc(1, 5.53)
    P[1] = dict(bg=BAN, cam=cam((0, CX, 2.0, 560), (D[1], CX, 2.15, 560)),
                chars={MI: per(CX, y=NA_BANHEIRA, z=2, acts=[E_("orelha", 0.1, tr - 0.15), A("rawr", tr, D[1] - tr - 0.05)])},
                props={**banheira(D[1], respingo=tr), **bolhas(D[1], j=1)}, sing=MI, calls=call(loc(1, 6.53), "ESPUMA PELO CHÃO!", "roxo"))
    # 3 "Banho! / Esfrega, esfrega, esfregão!" — o TECO esfrega atrás do chifrinho, e o sabonete pula
    P[2] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={TE: per(CX - 120, 0.3, acts=[E_("chifre", 0.1, D[2] - 0.15)])},
                props={**sabonete(CX + 160, 1010, D[2], pulos=(0.6, 1.6)), **bolhas(D[2], j=2)}, sing=TE,
                calls=call(loc(2, 8.95), "ESFREGA!", "verde"))
    # 4 "Banho! / Rawr! Espuma pelo chão!" — o ZUZU escorrega no SABONETE… e levanta no RAWR
    tr = loc(3, 12.51)
    P[3] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[3], CX, 1.808)),
                chars={ZU: per(CX - 60, 0.3, acts=[A("slip", 0.3, 1.6), A("rawr", max(2.0, tr), D[3] - max(2.0, tr) - 0.05)])},
                props={**sabonete(CX + 120, 1010, D[3], key="sbz"), **bolhas(D[3])}, sing=ZU,
                calls=call(0.4, "OPA!", "laranja") + call(max(2.0, tr), "RAWR!", "vermelho"))
    # 5 "E você? Gosta de banho?" — close na Mimi limpinha falando com a criança
    P[4] = dict(bg=BAN, cam=cam((0, CX, 2.2, 600), (D[4], CX, 2.35, 600)),
                chars={MI: per(CX, acts=[A("apontar_camera", 0.1, 2.3), A("fofinho", 2.5, D[4] - 2.55)])}, props=bolhas(D[4], 2), sing=MI,
                calls=call(0.2, "E VOCÊ?", "rosa"))
    # 6 "Dá um joinha!" — o Nhoque com o JOINHA acima da cabeça
    P[5] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={NH: per(CX, acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props=joinha(), sing=NH, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — na cozinha o Bilu aponta e a Mimi acena
    P[6] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={BI: per(CX - 130, 0.3, acts=[A("point", 0.2, D[6] - 0.25)]), MI: per(CX + 140, -0.3, acts=[A("wave", 0.3, D[6] - 0.35)])},
                props={}, sing=BI, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal! Rawr!" — o botão é clicado e o Gogo faz o RAWR
    tc, tr = loc(7, 23.97), loc(7, 24.73)
    P[7] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={GO: per(CX, acts=[A("point", 0.2, tr - 0.3), A("rawr", tr, D[7] - tr - 0.05)])},
                props=botao(D[7], aperta=(tc,)), sing=GO, fx=["coracoes"], calls=[])
    # 9 (intervalo) — a Mimi SACODE pra secar… e o pelo começa a ESTUFAR
    P[8] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={MI: per(CX, acts=[A("sacudir", 0.2, 1.4), A("take", 1.8, D[8] - 1.85)],
                               keys=[k(0, "step", estufa=0.0), k(1.6, estufa=0.0), k(D[8], "out", estufa=0.8)])},
                props={}, sing=None, calls=call(0.3, "SACODE!", "laranja"))
    # 10 (intervalo) — virou uma NUVEM ROSA que quica; o Gogo ri
    P[9] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[9], CX, 1.808)),
                chars={MI: per(CX - 40, 0.3, estufa=1.0, acts=[A("bounce", 0.2, D[9] - 0.25)]),
                       GO: per(CX + 200, -0.3, depth=0.8, acts=[A("laugh", 0.4, D[9] - 0.45)])},
                props={}, sing=None, fx=["estrelas"], calls=call(0.3, "FOFA, FOFA!", "rosa"))
    # 11 "Fofolucos! Tchau!" — o Teco, o Nhoque e a Mimi fofinha dão TCHAU
    tt = loc(10, 32.25)
    P[10] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)),
                 chars={TE: per(CX - 150, 0.3, y=960, depth=0.78, z=2, acts=[A("wave", tt - 0.3, D[10] - tt + 0.25)]),
                        MI: per(CX, 0.15, estufa=0.3, acts=[A("dance", 0.0, tt - 0.05, style="festa"), A("wave", tt, D[10] - tt - 0.05)]),
                        NH: per(CX + 150, -0.3, y=960, depth=0.78, z=2, acts=[A("wave", tt - 0.2, D[10] - tt + 0.15)])},
                 props={}, sing=MI, calls=call(loc(10, 30.66), "FOFOLUCOS!", "roxo") + call(tt, "TCHAU!", "amarelo"))
    # 12 (fim) — de volta à banheira: o RAWR cheiroso da Mimi e a espuma voando
    P[11] = dict(bg=BAN, cam=cam((0, CX, 1.808), (D[11], CX, 2.0)),
                 chars={MI: per(CX, y=NA_BANHEIRA, z=2, acts=[A("rawr", 0.5, 1.4), E_("cabeca", 2.0, D[11] - 2.05)])},
                 props={**banheira(D[11], respingo=0.5), **bolhas(D[11], 4)}, sing=None, fx=["estrelas"], calls=call(0.5, "RAWR!", "vermelho"))
    fecha(e, sc, P, {"bh": "banheira", "sb": "sabonete", "sbz": "sabonete", "bo0": "bolha", "bo1": "bolha", "bo2": "bolha", "bo3": "bolha"})


if __name__ == "__main__":
    main()

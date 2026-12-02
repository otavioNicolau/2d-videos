"""Roteiro PRÓPRIO do Short 12 "Natal de Monstrinho!" (02/12, mesmo jeito dos Shorts da Fofolucos 09–11).

O NATAL na SALA DE NATAL (mon_natal): a ÁRVORE acende no "pisca, pisca", o GOGO vira PISCA-PISCA (canal `pisca`), o BILU
ganha a ESTRELA na pontinha do chifrinho (canal `estrela`), o ZUZU toca o SININHO no "plim, plim", o NHOQUE traz o PRESENTE;
no fim TUM-TUM na chaminé… o Bilu faz RAWR e quem aparece é o PAPAI NOEL, que ri: "HO, HO… RAWR!". Sala de Natal e Vila;
monstrinhos inteiros no quadro; sem texto por cima do joinha/botão; nunca "monstro".

Base: `toonstudio short fofolucos/ep12-natal-de-monstrinho --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/shfo12_natal_de_monstrinho.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "fofolucos" / "ep12-natal-de-monstrinho-short" / "episode.json"
NATAL, VILA = "mon_natal", "mon_vila"
CX = 1300.0
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
MAO = {"hand_n_x": -110, "hand_n_y": 20, "hand_n_bend": 0.5, "paw_n": 1}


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

def pisca(d, v0=0.0):
    """o olhão do Gogo de PISCA-PISCA: o halo colorido troca de cor sem parar."""
    return {"pisca": max(0.05, v0)}, (k(0, "step", pisca=max(0.05, v0)), k(d - 0.05, "linear", pisca=round(v0 + d * 3, 2)))


def mon(x, acts=(), canais=None, segura=None, **kw):
    """monstrinho com canais de fantasia (pisca/estrela) e item na mão."""
    st, ks = canais if canais else ({}, ())
    if segura:
        st = {**st, "holding": segura, **MAO}
    return per(x, acts=acts, keys=ks, **st, **kw)


EST = ({"estrela": 1.0}, ())


def arvore(x, d, depth=0.78, acende=None, key="arv", z=1):
    ks = [k(0, "step", luzes=0.0 if acende is not None else 1.0, bolinhas=1.0, estrela=0.0, pisca=0.0),
          k(d - 0.05, "linear", pisca=round(d * 3, 1))]
    if acende is not None:
        ks.append(k(acende, "step", luzes=1.0))
    return {key: {"start": {"x": x, "y": 1000, "z": z, "depth": depth}, "exposure": 1, "keys": sorted(ks, key=lambda q: q["t"])}}


def noel(x, d, depth=0.78, ho=(), key="pn", z=2):
    ks = [k(0, "step", aceno=0.0), k(d - 0.05, "linear", aceno=round(d * 1.5, 2))]
    for t in ho:
        ks += [k(t, "out", ho=1.0), k(t + 0.35, "out", ho=0.0)]
    return {key: {"start": {"x": x, "y": 1000, "z": z, "depth": depth}, "exposure": 1, "keys": sorted(ks, key=lambda q: q["t"])}}


def main() -> None:
    e, sc, loc, D = preparo(13)
    P = {}
    # 1 "Natal de monstrinho! / Pisca, pisca, faz assim!" — o GOGO dança e a ÁRVORE acende no "pisca"
    tp = loc(0, 1.513)
    P[0] = dict(bg=NATAL, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={GO: mon(CX - 115, [A("dance", 0.0, D[0] - 0.05, style="festa")], pisca(D[0]), turn=0.3, z=3)},
                props=arvore(CX + 150, D[0], acende=tp), sing=GO, fx=["estrelas"],
                calls=call(loc(0, 0.273), "NATAL DE MONSTRINHO!", "vermelho") + call(tp, "PISCA, PISCA!", "amarelo"))
    # 2 "Natal de monstrinho! / Rawr! Plim, plim, plim!" — o ZUZU dá o RAWR e toca o SININHO
    tr, tp = loc(1, 4.993), loc(1, 5.293)
    P[1] = dict(bg=NATAL, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={ZU: mon(CX, [A("dance", 0.0, tr - 0.05, style="festa"), A("rawr", tr, 0.3), A("sacudir", tp, D[1] - tp - 0.05)],
                               segura="sininho")},
                props={}, sing=ZU, calls=call(tr, "RAWR!", "vermelho") + call(tp + 0.3, "PLIM, PLIM, PLIM!", "amarelo"))
    # 3 "Natal de monstrinho! / Pisca, pisca, faz assim!" — a ESTRELA aparece na pontinha do chifrinho do BILU
    tp = loc(2, 8.473)
    P[2] = dict(bg=NATAL, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={BI: mon(CX + 130, [A("dance", 0.0, D[2] - 0.05, style="festa")],
                               ({"estrela": 0.0}, (k(0, "step", estrela=0.0), k(tp, "back", estrela=1.0))), turn=-0.3)},
                props=arvore(CX - 140, D[2]), sing=BI, fx=["estrelas"], calls=call(tp, "A ESTRELA!", "amarelo"))
    # 4 "Natal de monstrinho! / Rawr!" — o NHOQUE chega com o PRESENTE… e RAWR!
    tr = loc(3, 11.953)
    P[3] = dict(bg=NATAL, cam=cam((0, CX, 1.808), (D[3], CX, 1.808)),
                chars={NH: mon(CX - 110, [A("walk", 0.0, tr - 0.1, to_x=CX + 20), A("rawr", tr, D[3] - tr - 0.05)], segura="presente", turn=0.3)},
                props={}, sing=NH, calls=call(0.2, "UM PRESENTE!", "verde") + call(tr, "RAWR!", "vermelho"))
    # 5 "Plim, plim, plim!" — close no GOGO PISCA-PISCA
    P[4] = dict(bg=NATAL, cam=cam((0, CX, 2.0, 580), (D[4], CX, 2.15, 580)),
                chars={GO: mon(CX, [A("dance", 0.0, D[4] - 0.05, style="bracos")], pisca(D[4], 2.0))},
                props={}, sing=GO, fx=["estrelas"], calls=call(max(0.05, loc(4, 12.26)), "PLIM, PLIM, PLIM!", "amarelo"))
    # 6 "E você? Já fez seu pedido?" — close na MIMI falando com a criança… e pensando no pedido
    tj = loc(5, 16.593)
    P[5] = dict(bg=NATAL, cam=cam((0, CX, 1.95, 580), (D[5], CX, 2.05, 580)),
                chars={MI: per(CX, acts=[A("apontar_camera", 0.1, tj - 0.15), A("pensar", tj, D[5] - tj - 0.05)])}, props={}, sing=MI,
                calls=call(0.1, "E VOCÊ?", "rosa") + call(tj + 0.9, "SEU PEDIDO?", "verde"))
    # 7 "Dá um joinha!" — o Nhoque com o JOINHA acima da cabeça
    P[6] = dict(bg=NATAL, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)), chars={NH: per(CX, acts=[A("bacana", 0.1, D[6] - 0.15)])},
                props=joinha(), sing=NH, fx=["estrelas"], calls=[])
    # 8 "Chama o papai e a mamãe" — na Vila o Teco aponta e o Zuzu acena com o sininho
    P[7] = dict(bg=VILA, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)),
                chars={TE: per(CX - 130, 0.3, acts=[A("point", 0.2, D[7] - 0.25)]),
                       ZU: mon(CX + 140, [A("wave", 0.3, D[7] - 0.35)], segura="sininho", turn=-0.3)},
                props={}, sing=TE, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 9 "Pra se inscrever no canal! Rawr!" — o botão é clicado e o Gogo pisca-pisca faz o RAWR
    tc, tr = loc(8, 25.013), loc(8, 25.633)
    P[8] = dict(bg=NATAL, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={GO: mon(CX, [A("point", 0.2, tr - 0.3), A("rawr", tr, D[8] - tr - 0.05)], pisca(D[8]))},
                props=botao(D[8], aperta=(tc,)), sing=GO, fx=["coracoes"], calls=[])
    # 10 (instrumental) — TUM-TUM na chaminé… o Bilu faz RAWR — e era o PAPAI NOEL: "HO, HO, HO!"
    P[9] = dict(bg=NATAL, cam=cam((0, CX, 1.808), (D[9], CX, 1.86)),
                chars={BI: mon(CX - 140, [A("take", 0.1, 0.8), A("rawr", 1.0, 0.9), A("laugh", 2.0, D[9] - 2.05)], EST, turn=0.3, z=3)},
                props=noel(CX + 150, D[9], ho=(1.5, 2.2, 2.9)), sing=None, fx=["estrelas"],
                calls=call(0.1, "TUM, TUM, TUM!", "laranja") + call(1.5, "HO, HO, HO!", "vermelho"))
    # 11 "Fofolucos! Feliz Natal!" — o Teco, o Bilu da estrela e a Mimi dão TCHAU
    tf = loc(10, 32.553)
    P[10] = dict(bg=NATAL, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)),
                 chars={TE: per(CX - 185, 0.3, y=960, depth=0.72, z=2, acts=[A("wave", 0.3, D[10] - 0.35)]),
                        BI: mon(CX, [A("dance", 0.0, tf - 0.05, style="festa"), A("wave", tf, D[10] - tf - 0.05)], EST, depth=0.88),
                        MI: per(CX + 185, -0.3, y=960, depth=0.72, z=2, acts=[A("wave", 0.5, D[10] - 0.55)])},
                 props={}, sing=BI, calls=call(loc(10, 30.258), "FOFOLUCOS!", "roxo") + call(tf, "FELIZ NATAL!", "vermelho"))
    # 12 "Rawr!" — o Gogo pisca-pisca e o Bilu da estrela fazem o RAWR juntos
    tr = loc(11, 34.673)
    P[11] = dict(bg=NATAL, cam=cam((0, CX, 1.808), (D[11], CX, 1.9)),
                 chars={GO: mon(CX - 130, [A("dance", 0.0, tr - 0.05, style="festa"), A("rawr", tr, D[11] - tr - 0.05)], pisca(D[11]), turn=0.3),
                        BI: mon(CX + 145, [A("dance", 0.05, tr - 0.1, style="festa"), A("rawr", tr, D[11] - tr - 0.05)], EST, turn=-0.3)},
                 props={}, sing=GO, fx=["estrelas"], calls=call(tr, "RAWR!", "vermelho"))
    # 13 (fim) — o PAPAI NOEL acena ao lado da árvore piscando: "HO, HO… RAWR!"
    P[12] = dict(bg=NATAL, cam=cam((0, CX, 1.808), (D[12], CX, 1.9)),
                 chars={}, props={**arvore(CX - 125, D[12], key="arv2"), **noel(CX + 130, D[12], depth=0.78, ho=(0.3, 0.8), key="pn2")},
                 sing=None, fx=["estrelas"], calls=call(0.3, "HO, HO… RAWR!", "vermelho"))
    fecha(e, sc, P, {"arv": "arvore_natal", "arv2": "arvore_natal", "pn": "papai_noel", "pn2": "papai_noel"})


if __name__ == "__main__":
    main()

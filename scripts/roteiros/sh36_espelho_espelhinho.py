"""Roteiro PRÓPRIO do Short 36 "Espelho, Espelhinho" (02/12, mesmo jeito dos Shorts 17–35).

A BRINCADEIRA DO ESPELHO no quarto do Luisinho: o espelho de verdade (moldura dourada com vidro) e o "menino do espelho"
(o REFLEXO, um 2º Luisinho atrás do vidro) fazem tudo igual — tchauzinho, língua… mas na careta o reflexo RI! A Laurinha,
de fininho, está atrás de uma moldura VAZIA fazendo de espelho ("psiu!"); no fim o Luisinho descobre — era a Laurinha! — e ela
dá a piscadinha final. Sem a turma chibi (Bia/Davi/Nina/Mateo, que estavam na base automática). Uma da dupla por plano,
exceto o reflexo (é o próprio Luisinho) e a descoberta (interação); joinha e botão ACIMA da cabeça, sem texto por cima.

Base: `toonstudio short laurinha/ep36-espelho-espelhinho --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh36_espelho_espelhinho.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep36-espelho-espelhinho-short" / "episode.json"
QUARTO = "plano_quarto_azul"
MA = "mamae"
CX = 1300.0
LA, LU = "laurinha", "luisinho"
RF = "reflexo"                      # o "menino do espelho": um 2º Luisinho atrás do vidro (cast → luisinho)
MAO = {"hand_n_x": -110, "hand_n_y": 20, "hand_n_bend": 0.5, "paw_n": 1}
MOL_D = 0.86                        # moldura = 0,86 × o tamanho do personagem (igual ao vídeo longo)
XE, XM = CX - 180, CX + 122         # quem está na frente do espelho × onde fica o espelho (plano duplo)
YDUO = 544
DUO = 0.7                          # no plano duplo tudo menor, para o espelho e quem está na frente caberem no vertical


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


def gato(x, d, y=1010, depth=0.8, lado=-1.0, miau=(), aceno=(), pulos=(), key="gt", z=4):
    ks = [k(0, "step", lado=lado, y=y, rabo=0.0), k(d, "linear", rabo=round(d * 1.5, 2))]
    for t in miau:
        ks += [k(t, "out", miau=1.0), k(t + 0.4, "out", miau=0.0)]
    for t in aceno:
        ks += [k(t, "out", aceno=1.0)]
    for t, y0, y1 in pulos:
        ks += [k(t, "out", y=y0 - 150), k(t + 0.35, "in", y=y1)]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": sorted(ks, key=lambda q: q["t"])}}


def moldura(x, d, vidro=1.0, brilho=(0.4,), key="mol", esc=1.0):
    ks = [k(0, "step", vidro=vidro, brilho=0.0)]
    for t in brilho:
        ks += [k(t, "out", brilho=1.0), k(t + 0.5, "out", brilho=0.0)]
    return {key: {"start": {"x": x, "y": 1020, "z": 2, "depth": round(MOL_D * esc, 3)}, "exposure": 1, "keys": ks}}


def atras(x, acts=(), turn=-0.35, **kw):
    """quem está ATRÁS da moldura (z 1)."""
    return per(x, turn, z=1, acts=acts, **kw)


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 11, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)
    D = [s["duration"] for s in sc]
    P = {}
    CAM_DUO = lambda d: cam((0, CX, 1.808, YDUO), (d, CX, 1.808, YDUO))
    CAM_ESP = lambda d, x=CX: cam((0, x, 1.808), (d, x, 1.9))

    # 1 "Espelho, espelhinho! / Faz igual a mim!" — o Luisinho e o REFLEXO dão tchauzinho juntos
    tf = loc(0, 1.993)
    P[0] = dict(bg=QUARTO, cam=CAM_DUO(D[0]),
                chars={LU: per(XE, 0.35, depth=DUO, acts=[A("wave", tf, D[0] - tf - 0.05)]),
                       RF: atras(XM, depth=DUO, acts=[A("wave", tf, D[0] - tf - 0.05)])},
                props=moldura(XM, D[0], esc=DUO, brilho=(0.3,)), sing=LU,
                calls=call(loc(0, 0.073), "ESPELHO, ESPELHINHO!", "roxo") + call(tf, "FAZ IGUAL A MIM!", "laranja"))
    # 2 "Espelho, espelhinho! / Faz assim, assim!" — close no espelho: o reflexo mostra a LÍNGUA
    tf = loc(1, 5.473)
    P[1] = dict(bg=QUARTO, cam=CAM_ESP(D[1]),
                chars={RF: atras(CX, [A("lingua", tf, D[1] - tf - 0.05)], turn=-0.15)},
                props=moldura(CX, D[1], brilho=(0.4,)), sing=None,
                calls=call(tf, "FAZ ASSIM, ASSIM!", "verde"))
    # 3 "Espelho, espelhinho! / Faz igual a mim!" — o Luisinho faz CARETA… e o reflexo RI em vez de imitar!
    tc = loc(2, 8.673)
    P[2] = dict(bg=QUARTO, cam=CAM_DUO(D[2]),
                chars={LU: per(XE, 0.35, depth=DUO, acts=[A("careta", tc, 1.0), A("take", tc + 1.1, D[2] - tc - 1.15)]),
                       RF: atras(XM, depth=DUO, acts=[A("careta", tc, 0.6), A("laugh", tc + 0.65, D[2] - tc - 0.7)])},
                props=moldura(XM, D[2], esc=DUO, brilho=()), sing=LU,
                calls=call(loc(2, 6.753), "ESPELHO, ESPELHINHO!", "roxo") + call(tc + 0.7, "HI, HI!", "rosa"))
    # 4 "Espelho, espelhinho! / Faz assim, assim!" — atrás da moldura VAZIA, de fininho, a LAURINHA faz de espelho
    tf = loc(3, 12.213)
    P[3] = dict(bg=QUARTO, cam=CAM_ESP(D[3]),
                chars={LA: atras(CX, [A("sorriso", 0.1, tf - 0.15), A("careta", tf, D[3] - tf - 0.05)], turn=-0.15)},
                props=moldura(CX, D[3], vidro=0.0, brilho=()), sing=LA,
                calls=call(0.2, "PSIU!", "amarelo") + call(tf, "FAZ ASSIM, ASSIM!", "verde"))
    # 5 "E você? Imita quem?" — close no Luisinho falando com a criança… e mostra a língua
    ti = loc(4, 16.353)
    P[4] = dict(bg=QUARTO, cam=cam((0, CX, 1.95, 580), (D[4], CX, 2.05, 580)),
                chars={LU: per(CX, acts=[A("apontar_camera", 0.1, ti - 0.15), A("lingua", ti, D[4] - ti - 0.05)])},
                props={}, sing=LU, calls=call(0.1, "E VOCÊ?", "rosa") + call(ti, "IMITA QUEM?", "laranja"))
    # 6 "Dá um joinha!" — a Laurinha com o JOINHA acima da cabeça
    P[5] = dict(bg=QUARTO, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={LA: per(CX, acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LA, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — a mamãe entra no quarto acenando; o Luisinho aponta
    P[6] = dict(bg=QUARTO, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={LU: per(CX - 120, 0.3, acts=[A("point", 0.3, D[6] - 0.35)]),
                       MA: per(CX + 380, -0.3, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[6] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e a Laurinha faz o ZUM
    tc, z1 = loc(7, 22.813), loc(7, 23.573)
    P[7] = dict(bg=QUARTO, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[7] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 (instrumental) — a DESCOBERTA: o Luisinho olha a moldura vazia… era a LAURINHA! e os dois riem
    P[8] = dict(bg=QUARTO, cam=CAM_DUO(D[8]),
                chars={LU: per(XE, 0.35, depth=DUO, acts=[A("take", 0.2, 1.0), A("laugh", 1.3, D[8] - 1.35)]),
                       LA: atras(XM, depth=DUO, acts=[A("laugh", 0.3, D[8] - 0.35)])},
                props={**moldura(XM, D[8], esc=DUO, vidro=0.0, brilho=(0.25,)), **gato(CX - 25, D[8], depth=0.38, lado=1.0, miau=(1.4,), z=4)},
                sing=None, fx=["estrelas"], calls=call(0.3, "ERA A LAURINHA!", "rosa"))
    # 10 "Espelho, espelhinho! Tchau!" — o Luisinho dá TCHAU na frente do espelho; o gato mia
    tt = loc(9, 29.853)
    P[9] = dict(bg=QUARTO, cam=CAM_DUO(D[9]),
                chars={LU: per(XE, 0.35, depth=DUO, acts=[A("dance", 0.0, tt - 0.05, style="festa"), A("wave", tt, D[9] - tt - 0.05)])},
                props={**moldura(XM, D[9], esc=DUO, vidro=0.0, brilho=()), **gato(XM + 20, D[9], depth=0.38, lado=-1.0, miau=(tt,), key="gt2", z=4)},
                sing=LU, calls=call(tt, "TCHAU!", "amarelo"))
    # 11 "Pisca!" — a Laurinha dentro da moldura dá a PISCADINHA final, com brilho
    tp = max(0.1, loc(10, 30.993))
    P[10] = dict(bg=QUARTO, cam=CAM_ESP(D[10]),
                 chars={LA: atras(CX, [A("sorriso", tp, D[10] - tp - 0.05)], turn=-0.15)},
                 props=moldura(CX, D[10], vidro=0.0, brilho=(tp, tp + 0.7)), sing=None, fx=["estrelas"],
                 calls=call(tp, "PISCA!", "amarelo"))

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
    ELENCO = {"mol": "moldura", "gt": "gato", "gt2": "gato"}
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
        for nome in (s.get("characters") or {}):
            if nome not in e["cast"]:
                e["cast"][nome] = {"character": LU if nome == RF else nome}
    for nome in [n for n, c in e["cast"].items() if c.get("character") in ("bia", "davi", "nina", "mateo")]:
        del e["cast"][nome]                              # a turma chibi não é do canal (vinha da base automática)
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

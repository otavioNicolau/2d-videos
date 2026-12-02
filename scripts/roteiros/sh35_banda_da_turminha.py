"""Roteiro PRÓPRIO do Short 35 "Banda da Turminha" (02/12, mesmo jeito dos Shorts 17–34).

DIA DE CHUVA, a banda marcha pela casa: a Laurinha com o PENTE e a GARRAFINHA, o Luisinho com a COLHER e a PANELA-TAMBOR
(o panelão sem fogo, pequenininho), a vovó faz do BALDE um tambor, o vovô marcha com a PENEIRA… e no fim o GATO pula no
TECLADO — plim! — e fecha o show com o TÃ-RÃ. Sala, cozinha e quarto; uma da dupla por plano; pés no chão; joinha e botão
ACIMA da cabeça, sem texto por cima deles.

Base: `toonstudio short laurinha/ep35-banda-da-turminha --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh35_banda_da_turminha.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep35-banda-da-turminha-short" / "episode.json"
SALA, COZ, QUARTO = "plano_sala", "plano_cozinha", "plano_quarto_azul"
VO, VZ, MA = "vovo", "vovozinho", "mamae"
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


def call(t, text, color):
    return [{"t": round(t, 2), "text": text, "dur": 1.3, "color": color, "y": 170}]


def panela(x, d, y=1005, depth=0.42, key="pan", z=4):
    """a PANELA-TAMBOR: treme a cada batida."""
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1,
                  "keys": [k(0, "step", tampa=0.0, cheio=0.0, fogo=0.0, ploc=0.0, chama=0.0, treme=0.0),
                           k(d - 0.03, "linear", treme=round(d * 2.2, 2))]}}


def balde(x, d, y=1005, depth=0.8, key="bal", z=4):
    """o BALDE da vovó virado de boca pra baixo = tambor."""
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1,
                  "keys": [k(0, "step", cheio=0.0, vira=1.0)]}}


def teclado(x, d, y=1000, depth=0.95, tocando=True, key="tec", z=3):
    ks = [k(0, "step", tecla=0.0)] + ([k(d, "linear", tecla=round(d * 2, 1))] if tocando else [])
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def gato(x, d, y=1010, depth=0.8, lado=-1.0, miau=(), aceno=(), pulos=(), key="gt", z=4):
    ks = [k(0, "step", lado=lado, y=y, rabo=0.0), k(d, "linear", rabo=round(d * 1.5, 2))]
    for t in miau:
        ks += [k(t, "out", miau=1.0), k(t + 0.4, "out", miau=0.0)]
    for t in aceno:
        ks += [k(t, "out", aceno=1.0)]
    for t, y0, y1 in pulos:
        ks += [k(t, "out", y=y0 - 150), k(t + 0.35, "in", y=y1)]
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": sorted(ks, key=lambda q: q["t"])}}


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

    # 1 "Banda da turminha!" — a Laurinha MARCHA pela sala com o pente; o gato vem atrás
    P[0] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX - 60, 0.3, segura="pente", acts=[A("dance", 0.0, D[0] - 0.05, style="marcha")])},
                props=gato(CX + 190, D[0], depth=0.6, lado=-1.0, aceno=(loc(0, 2.02),)), sing=LA, fx=["notas"],
                calls=call(loc(0, 1.2), "BANDA DA TURMINHA!", "laranja"))
    # 2 "Marcha, marcha, vem!" — na cozinha o Luisinho bate a COLHER na PANELA-TAMBOR
    P[1] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={LU: per(CX - 110, 0.3, segura="colher", acts=[A("dance", 0.0, D[1] - 0.05, style="bracos")])},
                props=panela(CX + 150, D[1]), sing=LU, fx=["notas"], calls=call(loc(1, 3.1), "MARCHA, MARCHA, VEM!", "verde"))
    # 3 "Banda da turminha! / Toca você também!" — a VOVÓ fez do BALDE um tambor… e chama você
    tt = loc(2, 6.52)
    P[2] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={VO: per(CX - 110, 0.3, expr="joy", segura="colher",
                               acts=[A("dance", 0.0, tt - 0.05, style="bracos"), A("apontar_camera", tt, D[2] - tt - 0.05)])},
                props=balde(CX + 160, D[2]), sing=None, fx=["notas"], calls=call(tt, "TOCA VOCÊ TAMBÉM!", "rosa"))
    # 4 "Banda da turminha! / Marcha, marcha, vem!" — o VOVÔ marcha no quarto com a PENEIRA
    P[3] = dict(bg=QUARTO, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={VZ: per(CX, expr="joy", segura="peneira",
                               acts=[A("dance", 0.0, loc(3, 9.96) - 0.05, style="cintura"),
                                     A("dance", loc(3, 9.96), D[3] - loc(3, 9.96) - 0.05, style="marcha")])},
                props={}, sing=None, fx=["notas"], calls=call(loc(3, 9.96), "MARCHA, MARCHA!", "azul"))
    # 5 "Banda da turminha! / Toca você também!" — a Laurinha com PENTE e GARRAFINHA… e aponta pra você
    tt = loc(4, 13.4)
    P[4] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={LA: per(CX, segura="pente", segura_f="garrafinha",
                               acts=[A("dance", 0.0, tt - 0.05, style="cintura"), A("apontar_camera", tt, D[4] - tt - 0.05)])},
                props={}, sing=LA, fx=["notas"], calls=call(tt, "TOCA VOCÊ TAMBÉM!", "rosa"))
    # 6 "E você? Toca o quê?" — close no Luisinho com a colher, falando com a criança
    P[5] = dict(bg=SALA, cam=cam((0, CX, 1.95, 580), (D[5], CX, 2.05, 580)),
                chars={LU: per(CX, segura="colher", acts=[A("apontar_camera", 0.05, loc(5, 17.3) - 0.1),
                                                          A("dance", loc(5, 17.3), D[5] - loc(5, 17.3) - 0.05, style="bracos")])},
                props={}, sing=LU, calls=call(0.1, "E VOCÊ?", "rosa") + call(loc(5, 17.3), "TOCA O QUÊ?", "laranja"))
    # 7 "Dá um joinha!" — a Laurinha com o JOINHA acima da cabeça
    P[6] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)), chars={LA: per(CX, acts=[A("bacana", 0.1, D[6] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LA, fx=["estrelas"], calls=[])
    # 8 "Chama o papai e a mamãe" — a mamãe entra na sala acenando; o Luisinho aponta
    P[7] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)),
                chars={LU: per(CX - 120, 0.3, acts=[A("point", 0.3, D[7] - 0.35)]),
                       MA: per(CX + 380, -0.3, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[7] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 9 "Pra se inscrever no canal!" — a Laurinha aponta e o botão é clicado
    tc = min(loc(8, 25.24), D[8] - 0.4)
    P[8] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, D[8] - 0.25)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 10 "Zum, zum!" — o Luisinho faz o ZUM com a panela-tambor tremendo
    z1 = loc(9, 26.98)
    P[9] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LU: per(CX - 110, 0.3, segura="colher", acts=[A("dance", 0.0, z1 - 0.15, style="bracos"), A("zum", z1 - 0.1, D[9] - z1 + 0.05)])},
                props=panela(CX + 150, D[9]), sing=LU, calls=call(z1, "ZUM, ZUM!", "amarelo"))
    # 11 (instrumental) — o GATO pula no TECLADO… PLIM! e a Laurinha ri
    tp = 0.5
    P[10] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)),
                 chars={LA: per(CX - 150, 0.3, z=5, segura="pente", acts=[A("take", tp + 0.3, 0.7), A("laugh", tp + 1.05, D[10] - tp - 1.1)])},
                 props={**teclado(CX + 150, D[10], depth=0.7), **gato(CX + 150, D[10], y=1010, depth=0.65, lado=-1.0,
                                                          pulos=((tp, 1010, 800),), miau=(tp + 0.5, 1.6), z=4)},
                 sing=None, fx=["notas"], calls=call(tp + 0.4, "PLIM!", "roxo"))
    # 12 "Banda da turminha! Tchau!" — o Luisinho e o vovô da peneira dão TCHAU
    tt = loc(11, 32.42)
    P[11] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[11], CX, 1.9)),
                 chars={LU: per(CX - 130, 0.3, segura="colher", acts=[A("dance", 0.0, tt - 0.05, style="marcha"), A("wave", tt, D[11] - tt - 0.05)]),
                        VZ: per(CX + 150, -0.3, expr="joy", segura="peneira",
                                acts=[A("dance", 0.0, tt - 0.05, style="balanco"), A("wave", tt + 0.05, D[11] - tt - 0.1)])},
                 props={}, sing=LU, calls=call(loc(11, 30.22), "BANDA DA TURMINHA!", "laranja") + call(tt, "TCHAU!", "amarelo"))
    # 13 "Tã-rã!" — o GATO TECLADISTA fecha o show
    P[12] = dict(bg=SALA, cam=cam((0, CX, 1.808), (D[12], CX, 1.9)),
                 chars={}, props={**teclado(CX, D[12], depth=1.5, key="tec2"),
                                  **gato(CX, D[12], y=640, depth=1.2, lado=1.0, miau=(0.2,), aceno=(0.3,), key="gt2", z=5)},
                 sing=None, fx=["estrelas"], calls=call(max(0.05, loc(12, 33.06)), "TÃ-RÃ!", "vermelho"))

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
    ELENCO = {"pan": "panelao", "bal": "baldinho", "tec": "teclado_inst", "tec2": "teclado_inst", "gt": "gato", "gt2": "gato"}
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
        for nome in (s.get("characters") or {}):
            if nome not in e["cast"]:
                e["cast"][nome] = {"character": nome}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

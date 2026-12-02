"""Roteiro PRÓPRIO do Short 37 "Dança do Canguru" (02/12, mesmo jeito dos Shorts 17–36).

A DONA CANGURU (prop `canguru`, com o FILHOTE na bolsa) ensina a DANÇA DE PULINHO na praia e no jardim: patinha na frente,
tum, tum! A LAURINHA põe a MOCHILA NA FRENTE (canais `mochila_frente`/`mochila_mexe`) pra imitar a bolsa… a mochila mexe e
lá de dentro sai o BEBÊ CANGURU (`filhote_canguru`), que dá tchau com ela; no fim a dona Canguru vai embora pulando.
Sem a turma chibi (a Bia estava na base automática). Uma da dupla por plano (+ a dona Canguru); pés no chão (só os
pulinhos da dança); joinha e botão ACIMA da cabeça, sem texto por cima.

Base: `toonstudio short laurinha/ep37-danca-do-canguru --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh37_danca_do_canguru.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep37-danca-do-canguru-short" / "episode.json"
PRAIA, JARDIM, CAMPO, CASA = "plano_praia", "plano_jardim", "plano_campo", "plano_casa_frente"
MA = "mamae"
CX = 1300.0
LA, LU = "laurinha", "luisinho"
MAO = {"hand_n_x": -110, "hand_n_y": 20, "hand_n_bend": 0.5, "paw_n": 1}
CAN_D = 0.75                        # a dona Canguru um pouco mais alta que a dupla
FIL_D, FIL_Y = 0.45, 820            # o bebê canguru na mochila (na frente do peito da Laurinha)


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


def canguru(x, d, depth=CAN_D, y=1010, lado=-1.0, pula=True, cada=0.88, x1=None, filhote=1.0, aceno=False, key="can", z=2):
    """a DONA CANGURU: pulinhos no ritmo (sobe o y e estica no alto), anda pulando se `x1`, acena."""
    ks = [k(0, "step", lado=lado, filhote=filhote, pulo=0.0, boxe=0.0, y=y, rabo=0.0, aceno=0.0)]
    if pula:
        t = 0.1
        while t < d - 0.35:
            ks += [k(t, "out", y=y - 90, pulo=1.0), k(t + cada * 0.45, "in", y=y, pulo=0.0)]
            t += cada
    fim = {"rabo": round(d * 1.5, 2)}
    if aceno:
        fim["aceno"] = round(d * 1.2, 2)
    if x1 is not None:
        fim["x"] = x1
        ks[0]["pose"]["x"] = x
    ks.append(k(d - 0.04, "linear", **fim))
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": sorted(ks, key=lambda q: q["t"])}}


def filhote(x, d, y=FIL_Y, depth=FIL_D, sobe=None, aceno=False, key="fil", z=5):
    """o BEBÊ CANGURU saindo da mochila: `sobe` = quando ele aparece."""
    ks = [k(0, "step", lado=-1.0, pulo=0.0, aceno=0.0)]      # espiando da mochila (em pé tapava o rosto da Laurinha)
    if sobe is not None:
        ks += [k(sobe, "out", y=y - 30), k(sobe + 0.25, "in", y=y)]
    if aceno:
        ks.append(k(d - 0.04, "linear", aceno=round(d * 1.2, 2)))
    return {key: {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": ks}}


def mochila(d, mexe=True):
    ks = [k(0, "step", mochila_frente=1.0, mochila_mexe=0.0)]
    if mexe:
        ks.append(k(d - 0.05, "linear", mochila_mexe=round(d * 1.4, 2)))
    return ks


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
    C = lambda t, d: A("dance", t, d, style="canguru")

    # 1 "Dança do canguru! / Patinha na frente: tum, tum!" — na praia, a Laurinha dança ao lado da DONA CANGURU
    tt = loc(0, 3.16)
    P[0] = dict(bg=PRAIA, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LA: per(CX - 130, 0.3, acts=[C(0.0, D[0] - 0.05)])},
                props=canguru(CX + 150, D[0]), sing=LA,
                calls=call(loc(0, 0.12), "DANÇA DO CANGURU!", "laranja") + call(tt, "TUM, TUM!", "vermelho"))
    # 2 "Dança do canguru! / Pula com o bebê: tum, tum!" — close na dona Canguru pulando com o FILHOTE na bolsa
    tp = loc(1, 5.24)
    P[1] = dict(bg=PRAIA, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={}, props=canguru(CX, D[1], depth=0.9, lado=1.0, cada=0.88), sing=None, fx=["coracoes"],
                calls=call(tp, "PULA COM O BEBÊ!", "rosa") + call(loc(1, 6.76), "TUM, TUM!", "vermelho"))
    # 3 "Dança do canguru! / Patinha na frente: tum, tum!" — no jardim, o Luisinho faz a dança do canguru
    P[2] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={LU: per(CX, acts=[C(0.0, D[2] - 0.05)])}, props={}, sing=LU,
                calls=call(loc(2, 8.7), "PATINHA NA FRENTE!", "verde") + call(loc(2, 10.12), "TUM, TUM!", "vermelho"))
    # 4 "Dança do canguru! / Pula com o bebê: tum, tum!" — a Laurinha com a MOCHILA NA FRENTE… e sai o BEBÊ CANGURU!
    tb = loc(3, 13.26)
    P[3] = dict(bg=CAMPO, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={LA: per(CX, acts=[C(0.0, tb - 0.05), A("laugh", tb + 0.2, D[3] - tb - 0.25)], keys=mochila(D[3]))},
                props=filhote(CX + 15, D[3], sobe=tb), sing=LA,
                calls=call(loc(3, 12.18), "PULA COM O BEBÊ!", "rosa") + call(tb + 0.2, "O BEBÊ CANGURU!", "azul"))
    # 5 "E você? Pula igual canguru?" — close no Luisinho falando com a criança… e faz a dança
    tp = loc(4, 15.58)
    P[4] = dict(bg=JARDIM, cam=cam((0, CX, 1.95, 580), (D[4], CX, 2.05, 580)),
                chars={LU: per(CX, acts=[A("apontar_camera", 0.05, tp - 0.1), C(tp, D[4] - tp - 0.05)])}, props={}, sing=LU,
                calls=call(0.1, "E VOCÊ?", "rosa") + call(tp, "PULA IGUAL CANGURU?", "laranja"))
    # 6 "Dá um joinha!" — a Laurinha com o JOINHA acima da cabeça
    P[5] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={LA: per(CX, acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LA, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — a mamãe chega acenando; o Luisinho aponta
    P[6] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={LU: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[6] - 0.35)]),
                       MA: per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[6] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal!" — a Laurinha aponta e o botão é clicado
    tc = min(loc(7, 22.56), D[7] - 0.4)
    P[7] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, D[7] - 0.25)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 "Zum, zum! … Dança do canguru!" — o Luisinho faz o ZUM e dança com a dona Canguru no campo
    tz, td = max(0.05, loc(8, 23.12)), loc(8, 25.38)
    P[8] = dict(bg=CAMPO, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={LU: per(CX - 130, 0.3, acts=[A("zum", tz, 1.2), C(tz + 1.25, D[8] - tz - 1.3)])},
                props=canguru(CX + 150, D[8], key="can2"), sing=LU,
                calls=call(tz, "ZUM, ZUM!", "amarelo") + call(td, "DANÇA DO CANGURU!", "laranja"))
    # 10 "Tchau! Tum, tum!" — a Laurinha e o BEBÊ CANGURU na mochila dão TCHAU
    tt = max(0.05, loc(9, 26.12))
    P[9] = dict(bg=CAMPO, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LA: per(CX, acts=[A("wave", tt, D[9] - tt - 0.05)], keys=mochila(D[9], mexe=False))},
                props=filhote(CX + 15, D[9], aceno=True, key="fil2"), sing=LA,
                calls=call(tt, "TCHAU!", "amarelo") + call(loc(9, 26.84), "TUM, TUM!", "vermelho"))
    # 11 (fim) — a dona Canguru vai embora pulando pelo campo, acenando
    P[10] = dict(bg=CAMPO, cam=cam((0, CX, 1.808), (D[10], CX, 1.808)),
                 chars={}, props=canguru(CX - 60, D[10], depth=0.85, lado=1.0, x1=CX + 230, aceno=True, key="can3"),
                 sing=None, fx=["estrelas"], calls=call(0.3, "TCHAU, DONA CANGURU!", "laranja"))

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
    ELENCO = {"can": "canguru", "can2": "canguru", "can3": "canguru", "can4": "canguru", "fil": "filhote_canguru", "fil2": "filhote_canguru"}
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
        for nome in (s.get("characters") or {}):
            if nome not in e["cast"]:
                e["cast"][nome] = {"character": nome}
    for nome in [n for n, c in e["cast"].items() if c.get("character") in ("bia", "davi", "nina", "mateo")]:
        del e["cast"][nome]                              # a turma chibi não é do canal (vinha da base automática)
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

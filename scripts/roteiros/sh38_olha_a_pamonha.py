"""Roteiro PRÓPRIO do Short 38 "Olha a Pamonha!" (02/12, mesmo jeito dos Shorts 17–37).

O CARRO DA PAMONHA (prop `carro_pamonha`, alto-falante com o "bi-bi!") passa na rua; o pamonheiro é o VOVÔ CIÇO com a
pamonha quentinha; "quem quer? EU QUERO!" — a mão pra cima; a Laurinha dá o NHAC na pamonha aberta; no fim o carro vai
embora buzinando e o Luisinho prova a PAMONHA DE CHOCOLATE: "HUM!". Rua, cozinha e casa; uma da dupla por plano; pés no
chão; joinha e botão ACIMA da cabeça, sem texto por cima.

Base: `toonstudio short laurinha/ep38-olha-a-pamonha --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh38_olha_a_pamonha.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep38-olha-a-pamonha-short" / "episode.json"
RUA, COZ, CASA = "plano_rua", "plano_cozinha", "plano_casa_frente"
VC, MA = "vovo_cico", "mamae"
CX = 1300.0
LA, LU = "laurinha", "luisinho"
MAO = {"hand_n_x": -110, "hand_n_y": 20, "hand_n_bend": 0.5, "paw_n": 1}
CAR_D = 1.0                         # o carro da pamonha um pouco MAIS ALTO que os personagens (usuário, 02/12); no vertical
                                    # aparece a frente (cabine + alto-falante) e a caçamba sai pela borda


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


def carro(x, d, x1=None, buzina=(), key="car", z=1, depth=CAR_D, chega=None):
    """o CARRO DA PAMONHA: anda de x até x1 (rodas girando) e buzina ("bi-bi!")."""
    ks = [k(0, "step", buzina=0.0, roda=0.0, x=x)]
    for t in buzina:
        ks += [k(t, "out", buzina=1.0), k(t + 0.45, "out", buzina=0.0)]
    if x1 is not None:
        tf = chega if chega is not None else d - 0.04
        ks.append(k(tf, "out" if chega is not None else "linear", x=x1, roda=round(tf * 2.5, 2)))
    ks = [q for q in ks if q["t"] < d - 0.03]
    return {key: {"start": {"x": x, "y": 1030, "z": z, "depth": depth}, "exposure": 1, "keys": sorted(ks, key=lambda q: q["t"])}}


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

    # 1 "Olha a pamonha, pamonha! / Bi-bi! Quentinha, quentinha!" — o CARRO DA PAMONHA chega buzinando na rua
    tb = loc(0, 1.885)
    P[0] = dict(bg=RUA, cam=cam((0, CX, 1.808), (D[0], CX, 1.808)),
                chars={}, props=carro(CX - 900, D[0], x1=CX - 230, buzina=(tb, tb + 0.9), chega=tb), sing=None, fx=["estrelas"],
                calls=call(loc(0, 0.425), "OLHA A PAMONHA!", "laranja") + call(tb, "BI-BI!", "vermelho"))
    # 2 "Olha a pamonha! / Quem quer? Eu quero uma inteirinha!" — o Luisinho levanta a mão: EU QUERO!
    tq, te = loc(1, 5.545), loc(1, 5.985)
    P[1] = dict(bg=RUA, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={LU: per(CX, acts=[A("dance", 0.0, tq - 0.05, style="festa"), A("cheguei", te, D[1] - te - 0.05)])},
                props={}, sing=LU, calls=call(tq, "QUEM QUER?", "laranja") + call(te + 0.3, "EU QUERO!", "verde"))
    # 3 "Olha a pamonha! / Bi-bi! Quentinha, quentinha!" — o VOVÔ CIÇO, pamonheiro, mostra a pamonha quentinha
    tb, tq = loc(2, 8.985), loc(2, 9.832)
    P[2] = dict(bg=RUA, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={VC: per(CX - 95, 0.3, z=3, expr="joy", segura="pamonha", acts=[A("wave", 0.2, tb - 0.25), A("entregar", tb, D[2] - tb - 0.05)])},
                props=carro(CX - 120, D[2], buzina=(tb,), key="car2"), sing=None,
                calls=call(tb, "BI-BI!", "vermelho") + call(tq, "QUENTINHA!", "laranja"))
    # 4 "Olha a pamonha! / Quem quer? Eu quero uma inteirinha!" — na cozinha a Laurinha dança com a pamonha… e NHAC!
    tq, tn = loc(3, 12.645), loc(3, 13.941)
    P[3] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={LA: per(CX, segura="pamonha_aberta", acts=[A("dance", 0.0, tn - 0.05, style="festa"), A("eat", tn, D[3] - tn - 0.05)])},
                props={}, sing=LA, calls=call(tq, "QUEM QUER?", "laranja") + call(tn, "NHAC!", "verde"))
    # 5 "E você? Pamonha de quê?" — close no Luisinho falando com a criança… e pensa no sabor
    tp = loc(4, 16.605)
    P[4] = dict(bg=CASA, cam=cam((0, CX, 1.95, 580), (D[4], CX, 2.05, 580)),
                chars={LU: per(CX, y=930, acts=[A("apontar_camera", 0.05, tp - 0.1), A("pensar", tp, D[4] - tp - 0.05)])}, props={}, sing=LU,
                calls=call(0.1, "E VOCÊ?", "rosa") + call(tp, "PAMONHA DE QUÊ?", "laranja"))
    # 6 "Dá um joinha!" — a Laurinha com o JOINHA acima da cabeça
    P[5] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={LA: per(CX, y=930, acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LA, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — a mamãe chega acenando; o Luisinho aponta
    P[6] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={LU: per(CX - 120, 0.3, y=930, acts=[A("point", 0.3, D[6] - 0.35)]),
                       MA: per(CX + 380, -0.3, y=930, acts=[A("walk", 0.0, 0.8, to_x=CX + 150), A("wave", 0.85, D[6] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e a Laurinha faz o ZUM
    tc, z1 = loc(7, 24.365), loc(7, 25.645)
    P[7] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={LA: per(CX, y=930, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[7] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 "Olha a pamonha! Tchau!" — o carro vai embora buzinando e a Laurinha dá TCHAU com a pamonha
    tt = loc(8, 29.085)
    P[8] = dict(bg=RUA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)),
                chars={LA: per(CX - 150, 0.3, z=3, segura="pamonha", acts=[A("wave", 0.2, D[8] - 0.25)])},
                props=carro(CX - 100, D[8], x1=CX + 900, buzina=(0.3, tt), key="car3"), sing=LA,
                calls=call(0.1, "OLHA A PAMONHA!", "laranja") + call(tt, "TCHAU!", "amarelo"))
    # 10 "Hum!" — o Luisinho prova a PAMONHA DE CHOCOLATE
    th = max(0.1, loc(9, 30.945))
    P[9] = dict(bg=CASA, cam=cam((0, CX, 1.9, 560), (D[9], CX, 2.0, 560)),
                chars={LU: per(CX, y=930, segura="pamonha_chocolate", acts=[A("eat", 0.1, D[9] - 0.15)])},
                props={}, sing=LU, fx=["coracoes"], calls=call(th, "HUM!", "rosa"))
    # 11 (fim) — o Luisinho lambe o beiço: era de CHOCOLATE!
    P[10] = dict(bg=CASA, cam=cam((0, CX, 1.9, 560), (D[10], CX, 2.0, 560)),
                 chars={LU: per(CX, y=930, segura="pamonha_chocolate", acts=[A("lingua", 0.1, 1.3), A("sorriso", 1.5, D[10] - 1.55)])},
                 props={}, sing=None, fx=["estrelas"], calls=call(0.2, "DE CHOCOLATE!", "laranja"))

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
    ELENCO = {"car": "carro_pamonha", "car2": "carro_pamonha", "car3": "carro_pamonha"}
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

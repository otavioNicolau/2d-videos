"""Roteiro PRÓPRIO do Short 30 "Bi-Bi, Fom-Fom!" (27/11, mesmo jeito dos Shorts 17–20).

O PASSEIO NA RUA: a Laurinha dirige o CARRINHO ABERTO (rodas girando, ela "sentada" atrás da lataria) e o Luisinho a
MOTINHA; o SEMÁFORO fica vermelho (para) e verde (vai!); "sai da frente!" — a mamãe pata atravessa com os patinhos e
o carro freia; o ÔNIBUS passa; buzina BI-BI! No fim os dois vão embora acenando. Uma da dupla por plano; sem texto por
cima do joinha/botão.

Base: `toonstudio short laurinha/ep30-bibi-fomfom --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh30_bibi_fomfom.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep30-bibi-fomfom-short" / "episode.json"
RUA, CASA = "plano_rua", "plano_casa_frente"
MA = "mamae"
CX = 1300.0
LA, LU = "laurinha", "luisinho"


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


DEP = 0.85                                                  # carro/moto e quem dirige, na mesma escala


def dirige(quem, x0, x1, d, veic="carrinho_aberto", cor=1.0, t0=0.0, t1=None, acts=(), turn=0.3):
    """quem dirige o veículo de x0 a x1 (entre t0 e t1): personagem ATRÁS da lataria, os dois andando juntos."""
    t1 = d if t1 is None else t1
    dx = -40 if veic == "carrinho_aberto" else -30
    y = 875 if veic == "carrinho_aberto" else 860
    pose = {"cor": cor} if veic == "carrinho_aberto" else {}
    ch = per(x0 + dx, turn, y=y, depth=DEP, acts=acts,
             keys=[k(0, "step", x=x0 + dx), k(t0, "step", x=x0 + dx), k(t1, "inout", x=x1 + dx)])
    ve = {"start": {"x": x0, "y": 930, "z": 4, "depth": DEP}, "exposure": 1,
          "keys": [k(0, "step", x=x0, roda=0.0, **pose), k(t0, "step", x=x0), k(t1, "inout", x=x1, roda=round((t1 - t0) * 3 if x1 != x0 else 0, 2))]}
    return {quem: ch}, {("carrinho_aberto" if veic == "carrinho_aberto" else "moto"): ve}


def semaforo(x, verde_em, d):
    return {"sem": {"start": {"x": x, "y": 940, "z": 2, "depth": 0.6}, "exposure": 1,
                    "keys": [k(0, "step", luz=0.0), k(verde_em - 0.4, "step", luz=1.0), k(verde_em, "step", luz=2.0)]}}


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

    # 1 "Bi-bi, fom-fom! / Lá vem o carro!" — a Laurinha chega dirigindo o carrinho (a câmera acompanha)
    c, p = dirige(LA, CX - 520, CX, D[0], t1=1.0, acts=[A("wave", 1.3, D[0] - 1.35)])
    P[0] = dict(bg=RUA, cam=cam((0, CX + 40, 1.808), (D[0], CX + 40, 1.9)), chars=c, props=p, sing=LA,
                calls=call(loc(0, 0.12), "BI-BI, FOM-FOM!", "amarelo") + call(loc(0, 2.58), "LÁ VEM O CARRO!", "rosa"))
    # 2 "Bi-bi, fom-fom! / Sai da frente!" — o Luisinho na MOTINHA freia de repente
    ts = loc(1, 5.3)
    c, p = dirige(LU, CX - 520, CX, D[1], veic="moto", t1=1.0, acts=[A("take", ts, 0.8), A("laugh", ts + 0.9, D[1] - ts - 0.95)])
    P[1] = dict(bg=RUA, cam=cam((0, CX + 30, 1.808), (D[1], CX + 30, 1.808)), chars=c, props=p, sing=LU,
                calls=call(ts, "SAI DA FRENTE!", "vermelho"))
    # 3 "Bi-bi, fom-fom! / Lá vem o carro!" — o SEMÁFORO: vermelho, a Laurinha espera… verde, vai!
    tv = loc(2, 9.72)
    c, p = dirige(LA, CX - 80, CX + 420, D[2], t0=tv, t1=D[2], acts=[A("pensar", 0.2, tv - 0.3), A("cheguei", tv, D[2] - tv - 0.05)])
    P[2] = dict(bg=RUA, cam=cam((0, CX, 1.808), (tv, CX, 1.808), (D[2], CX + 200, 1.808)), chars=c, props={**p, **semaforo(CX + 210, tv, D[2])},
                sing=LA, calls=call(0.3, "VERMELHO… PARA!", "vermelho") + call(tv, "VERDE, VAI!", "verde"))
    # 4 "Bi-bi, fom-fom! / Sai da frente!" — a mamãe PATA atravessa com os patinhos e o carro espera
    ts = loc(3, 12.74)
    c, p = dirige(LA, CX - 120, CX - 120, D[3], acts=[A("point", 0.3, ts - 0.4), A("laugh", ts, D[3] - ts - 0.05)])
    patos = {f"p{i}": {"start": {"x": CX + 60 + 80 * i, "y": 1030, "z": 5, "depth": 0.45 if i else 0.6}, "exposure": 1,
                       "keys": [k(0, "step", x=CX + 160 + 70 * i, quem=0.0, asas=0.0, pulo=0.0),
                                k(D[3], "linear", x=CX - 60 + 70 * i)] + [k(ts, quem=1.0), k(ts + 0.4, quem=0.0)]} for i in range(4)}
    P[3] = dict(bg=RUA, cam=cam((0, CX, 1.808), (D[3], CX, 1.808)), chars=c, props={**p, **patos}, sing=LA,
                calls=call(ts, "QUÉM, QUÉM!", "amarelo"))
    # 5 "Gostou do passeio?" — close na Laurinha no carrinho falando com a criança
    c, p = dirige(LA, CX + 40, CX + 40, D[4], acts=[A("apontar_camera", 0.1, D[4] - 0.15)])
    P[4] = dict(bg=RUA, cam=cam((0, CX, 2.2, 600), (D[4], CX, 2.35, 600)), chars=c, props=p, sing=LA, calls=call(0.2, "GOSTOU?", "rosa"))
    # 6 "Dá um joinha!" — o Luisinho com o JOINHA acima da cabeça
    P[5] = dict(bg=RUA, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={LU: per(CX, acts=[A("bacana", 0.1, D[5] - 0.15)])},
                props={"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=LU, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — a Laurinha chega de carrinho em casa e a mamãe acena
    c, p = dirige(LA, CX - 330, CX - 120, D[6], t1=1.0, acts=[A("point", 1.1, D[6] - 1.15)])
    P[6] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={**c, MA: per(CX + 190, -0.3, y=930, expr="joy", acts=[A("wave", 0.3, D[6] - 0.35)])}, props=p, sing=LA,
                calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal! Zum," — o botão é clicado e a Laurinha faz o ZUM
    tc, z1 = loc(7, 21.22), loc(7, 22.67)
    P[7] = dict(bg=RUA, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[7] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 "…zum!" — o Luisinho na motinha faz o ZUM e o ÔNIBUS passa atrás
    z2 = max(0.05, loc(8, 23.3))
    c, p = dirige(LU, CX - 60, CX - 60, D[8], veic="moto", acts=[A("zum", z2, 1.5), A("wave", 1.8, D[8] - 1.85)])
    P[8] = dict(bg=RUA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)), chars=c,
                props={**p, "bus": {"start": {"x": CX - 900, "y": 900, "z": 1, "depth": 0.5}, "exposure": 1,
                                    "keys": [k(0, "step", x=CX - 900, roda=0.0), k(D[8], "linear", x=CX + 900, roda=8.0)]}},
                sing=LU, calls=call(z2, "ZUM!", "amarelo"))
    # 10 "Bi-bi, fom-fom! Tchau!" — a Laurinha vai embora de carrinho acenando
    tt = loc(9, 28.18)
    c, p = dirige(LA, CX - 60, CX + 450, D[9], t0=tt, t1=D[9], acts=[A("dance", 0.0, tt - 0.05, style="cabeca"), A("wave", tt, D[9] - tt - 0.05)])
    P[9] = dict(bg=RUA, cam=cam((0, CX - 20, 1.808), (D[9], CX - 20, 1.808)), chars=c, props=p, sing=LA,
                calls=call(tt, "TCHAU!", "amarelo"))
    # 11 "Bi-bi!" — o Luisinho passa de motinha buzinando e vai embora
    c, p = dirige(LU, CX - 520, CX, D[10], veic="moto", t1=1.0, acts=[A("wave", 1.1, D[10] - 1.15)])
    P[10] = dict(bg=RUA, cam=cam((0, CX + 30, 1.808), (D[10], CX + 30, 1.95)), chars=c, props=p, sing=None,
                 calls=call(0.3, "BI-BI!", "amarelo"))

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
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

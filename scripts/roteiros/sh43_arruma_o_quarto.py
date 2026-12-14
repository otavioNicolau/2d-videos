"""Roteiro PRÓPRIO do Short 43 "Arruma o Quarto!" (14/12, mesmo jeito dos Shorts 17–42).

O QUARTO DO LUISINHO (plano_quarto_azul_cama, sem o abajur) e a ideia genial: esconder tudo DEBAIXO DA CAMA. Abre com o
passo "arruma" no meio da bagunça (meia no chão, pião rodando); a Laurinha AGACHA e ENFIA o carrinho debaixo da cama no
"rapidinho" (`enfiar`); o Luisinho dança do lado da cama que já treme de tão cheia; no "tá tudo limpinho" a Laurinha faz
estátua inocente… e a CAMA SOBE em cima da pilha. Convite: a mamãe com o JOINHA acima da cabeça, papai e mamãe acenando no
quarto, a Laurinha e o botão; tchau dançando e, no último "zum, zum", a cama sobe de novo (sobrou um pião!).
Uma da dupla por plano; pés no chão; adultos 1,3× (o plano com adulto encolhe junto); textos do mesmo plano nunca juntos.

Base: `toonstudio short laurinha/ep43-arruma-o-quarto --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh43_arruma_o_quarto.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep43-arruma-o-quarto-short" / "episode.json"
QUARTO = "plano_quarto_azul_cama"
PA, MA = "papai", "mamae"
LA, LU = "laurinha", "luisinho"
CX = 1950.0                        # o lado da prateleira de livros (no meio do quarto só tem parede de bolinhas)
CHAO = 930
F = 0.8                            # plano com adulto ou com a cama inteira: todo mundo encolhe junto pra caber no vertical
ADULTO = round(1.3 * F, 3)         # adultos 1,3× as crianças (canal.json, 11/12)
CAMA_D = round(0.5 * F, 3)         # a cama no mesmo tamanho relativo do vídeo longo (prop 0,5 × criança 1,0)
CARRINHO, PIAO, URSO = 0, 1, 3


def cam(*keys):
    out = []
    for i, k in enumerate(keys):
        t, x, z = k[:3]
        y = k[3] if len(k) > 3 else 544.0
        out.append({"t": round(t, 3), "x": x, "y": y, "zoom": z, **({"ease": "inout"} if i else {})})
    return out


FIXA = cam((0, CX, 1.808))
SOLO = (2.15, 2.22, 620.0)         # uma criança sozinha: mais perto (o quarto no vertical mostrava parede vazia demais)
COM_CAMA = (2.0, 2.05, 600.0)      # criança + cama inteira


def fixa(d, z0=1.808, z1=1.808, y=544.0):
    return cam((0, CX, z0, y), (d, CX, z1, y))


def per(x, turn=0.15, y=CHAO, depth=1.0, acts=(), keys=(), expr="happy", z=3, **st):
    d = {"start": {"x": x, "y": y, "turn": turn, "expr": expr, "z": z, "depth": depth, **st}, "exposure": 1,
         "actions": [dict(a) for a in acts]}
    if keys:
        d["keys"] = list(keys)
    return d


def adulto(x, acts=(), turn=0.25, **kw):
    kw.setdefault("expr", "joy")
    return per(x, turn=turn, depth=ADULTO, acts=acts, **kw)


def A(do, t, dur, **kw):
    return {"do": do, "t": round(t, 3), "dur": round(max(0.3, dur), 3), **kw}


def k(t, ease=None, **pose):
    d = {"t": round(max(0.0, t), 3), "pose": pose}
    if ease:
        d["ease"] = ease
    return d


def prop(x, y, depth, *keys, z=1):
    return {"start": {"x": x, "y": y, "z": z, "depth": depth}, "exposure": 1, "keys": list(keys)}


def cama(x, *keys, depth=CAMA_D, **fixo):
    base = {"bagunca": 0.0, "sobe": 0.0, "lanche": 0.0, "treme": 0.0, **fixo}
    return prop(x, CHAO, depth, k(0, "step", **base), *keys)


def brinq(x, tipo, d, tam=1.4, depth=0.5, y=CHAO + 30, z=4, roda=True):
    ks = [k(0, "step", tipo=float(tipo), tam=tam, ang=0.0, fase=0.0)]
    if tipo == PIAO and roda:
        ks.append(k(d - 0.04, "linear", fase=round(d * 6, 2)))     # o pião sempre rodando
    return prop(x, y, depth, *ks, z=z)


def calls(*itens, fim=None):
    """textos do mesmo plano em sequência: cada um dura até o próximo entrar (nunca dois juntos na tela)."""
    out = []
    for i, (t, text, color) in enumerate(itens):
        prox = itens[i + 1][0] if i + 1 < len(itens) else (fim or t + 1.4)
        out.append({"t": round(t, 2), "text": text, "dur": round(max(0.5, min(1.4, prox - t - 0.08)), 2), "color": color, "y": 170})
    return out


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 10, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)                                   # noqa: E731
    D = [s["duration"] for s in sc]
    P = {}

    # 1 "Arruma, arruma, arruma o quarto!" — o Luisinho dança o "arruma" no meio da bagunça: meia no chão, pião rodando
    P[0] = dict(cam=fixa(D[0], *SOLO),
                chars={LU: per(CX, acts=[A("dance", 0.0, D[0], style="arruma")])},
                props={"m1": prop(CX - 170, CHAO + 40, 0.32, k(0, "step", cor=1.0, suja=0.6), z=4),
                       "pi": brinq(CX + 175, PIAO, D[0], tam=1.3, depth=0.45)},
                sing=LU, calls=calls((0.1, "ARRUMA O QUARTO!", "azul")))
    # 2 "Debaixo da cama, rapidinho!" — a Laurinha AGACHA e ENFIA o carrinho debaixo da cama (a bagunça aparece nas bordas)
    tr = loc(1, 5.333)
    P[1] = dict(cam=fixa(D[1], *COM_CAMA),
                chars={LA: per(CX - 140, turn=0.4, depth=F, acts=[A("segurar", 0.1, tr - 0.15, item="carrinho"),
                                                                  A("enfiar", tr - 0.1, 1.3)])},
                props={"cama": cama(CX + 125, k(tr + 0.35, "out", bagunca=1.0), bagunca=0.45)},
                sing=LA, calls=calls((0.1, "DEBAIXO DA CAMA…", "verde"), (tr, "RAPIDINHO!", "laranja"), fim=D[1]))
    # 3 "Arruma, arruma, arruma o quarto!" — o Luisinho dança do lado da cama… que já TREME de tão cheia
    P[2] = dict(cam=fixa(D[2], *COM_CAMA),
                chars={LU: per(CX + 140, turn=-0.3, depth=F, acts=[A("dance", 0.0, D[2], style="arruma")])},
                props={"cama": cama(CX - 125, k(D[2] - 0.04, "linear", treme=round(D[2] * 3, 2)), bagunca=1.0)},
                sing=LU, calls=calls((0.1, "ARRUMA, ARRUMA!", "azul")))
    # 4 "Ninguém vai ver, tá tudo limpinho!" — estátua inocente… e a CAMA SOBE em cima da pilha de brinquedos
    tt, tl = loc(3, 11.033), loc(3, 11.653)
    P[3] = dict(cam=fixa(D[3], *COM_CAMA),
                chars={LA: per(CX - 140, turn=0.25, depth=F, acts=[A("estatua", 0.3, tl - 0.3, pose="bracos"),
                                                                   A("take", tl + 0.25, D[3] - tl - 0.3)])},
                props={"cama": cama(CX + 125, k(tl, "step"), k(tl + 0.7, "back", sobe=1.0),
                                    k(D[3] - 0.04, "linear", treme=round(D[3] * 3, 2)), bagunca=1.0)},
                sing=LA, fx=["estrelas"], calls=calls((0.1, "NINGUÉM VAI VER…", "roxo"), (tt, "TÁ TUDO LIMPINHO!", "verde"), fim=D[3]))
    # 5 "Seu quarto tá bagunçado?" — close: o Luisinho pergunta pra criança
    P[4] = dict(cam=fixa(D[4], 2.35, 2.45, 600),
                chars={LU: per(CX, acts=[A("apontar_camera", 0.1, D[4] - 0.15)])}, props={}, sing=LU,
                calls=calls((0.1, "E O SEU QUARTO?", "verde")))
    # 6 "Dá um joinha!" — a mamãe com o JOINHA acima da cabeça
    P[5] = dict(cam=fixa(D[5], 1.9, 1.95, 560), chars={MA: adulto(CX, acts=[A("bacana", 0.1, D[5] - 0.15)], turn=0.15)},
                props={"joinha": prop(CX, 330, 0.5, k(0, escala=0.0), k(0.3, "back", escala=1.0), z=4)},
                sing=None, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — os dois acenando no quarto arrumado
    P[6] = dict(cam=FIXA,
                chars={PA: adulto(CX - 135, acts=[A("wave", 0.15, D[6] - 0.2)], turn=0.3),
                       MA: adulto(CX + 135, acts=[A("wave", 0.3, D[6] - 0.35)], turn=-0.3)},
                props={}, sing=None, calls=calls((0.2, "CHAMA O PAPAI E A MAMÃE!", "verde")))
    # 8 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e a Laurinha faz o ZUM
    tc, z1 = loc(7, 21.773), loc(7, 22.453)
    P[7] = dict(cam=fixa(D[7], 1.95, 1.95, 560),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[7] - z1 + 0.05)])},
                props={"botao": prop(CX, 260, 0.55, k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                     k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0), z=4)},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 "Arruma o quarto! Tchau!" — o Luisinho dança o "arruma" no quarto arrumadinho e dá TCHAU
    tch = loc(8, 26.453)
    P[8] = dict(cam=fixa(D[8], *SOLO),
                chars={LU: per(CX, acts=[A("dance", 0.0, tch - 0.05, style="arruma"), A("wave", tch, D[8] - tch - 0.05)])},
                props={}, sing=LU, fx=["estrelas"], calls=calls((0.1, "ARRUMA O QUARTO!", "azul"), (tch, "TCHAU!", "amarelo"), fim=D[8]))
    # 10 "Zum, zum!" (fim) — o último zum… e a cama SOBE de novo: sobrou um pião lá embaixo!
    tz = loc(9, 28.033)
    P[9] = dict(cam=fixa(D[9], 2.0, 2.08, 600),
                chars={LU: per(CX - 140, turn=0.3, depth=F, acts=[A("zum", max(0.05, tz), 1.0), A("take", 1.4, 0.8),
                                                                  A("laugh", 2.2, D[9] - 2.25)])},
                props={"cama": cama(CX + 125, k(1.2, "step"), k(1.6, "back", sobe=0.45, bagunca=0.3),
                                    k(D[9] - 0.04, "linear", treme=round(D[9] * 3, 2)))},
                sing=LU, calls=calls((max(0.05, tz), "ZUM, ZUM!", "amarelo")))

    for i, s in enumerate(sc):
        p = P[i]
        s["background"] = QUARTO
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
        for nome in (s.get("characters") or {}):
            if nome not in e["cast"]:
                e["cast"][nome] = {"character": nome}
    usados = {n for s in sc for n in list(s["characters"]) + list(s["props"])}
    for nome in [n for n in e["cast"] if n not in usados]:
        del e["cast"][nome]                              # nada de bateria/teclado/ursinho sobrando no elenco
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

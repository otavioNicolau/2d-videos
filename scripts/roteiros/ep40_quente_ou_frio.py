"""Roteiro verso a verso de 40 "Quente ou Frio?" (take "Quente ou Frio", 2:51, 136 BPM, Ré maior, Style "batida nova"
(suingueira), nota 4,8; letra na receita dos Fofolucos, reescrita 07/12) → canais/laurinha/musicas/40_quente_ou_frio/roteiro.json.

A brincadeira de QUENTE OU FRIO no JARDIM DA VOVÓ: a vovó esconde um PRESENTE (prop novo `presente`) lá no fundo do
jardim; o Luisinho procura e a Laurinha guia pela voz — chegou pertinho: QUENTE! (abana o rosto, suando, sol forte e
ondinhas de calor — fx novo `calor`); foi pra longe: FRIO! (treme com NEVE na cabeça e bochecha azulada — canal novo
`frio` da dupla, fx novo `neve`). Refrão = A DANÇA: estilo novo `abana` (as duas mãozinhas abanando o rosto) / `treme` +
"zum, zum!" + CONGELOU (estátua). Ponte = comandos (quente: abana / frio: treme / quentinho… achou: pula!). 2º verso = a
VIRADA com piada: o presente estava EMBAIXO DO SOL QUENTE — era um PICOLÉ DE MORANGO (com carinha), o sol foi mais ligeiro,
virou SUCO na caixinha e espirrou no Luisinho (canal novo `melado`). Intervalo 2: banho, banda, a vovó traz picolé pra
todos e a brincadeira continua no jardim.
07/12 (usuário: "evite usar contexto de outros vídeos… só reutilize quando estiver no contexto da cena"): TUDO acontece no
JARDIM DA VOVÓ (+ a frente da casa, a cozinha e o banho, que a história pede). O FRIO é o canto longe do presente com a
neve caindo (a brincadeira desenhada ao pé da letra), não o polo gelado; sem pinguim, praia, parque, rua, ventilador, gato.
Coadjuvantes só os que moram ali: a vovó (dona do jardim), a joaninha e a formiguinha (bichinhos do jardim), a mamãe (letra).
Padrão da Laurinha: escala 1,7, no máximo 2 personagens grandes por plano, BU; movimento B (pés no chão, danças largas,
"zum!"); coadjuvantes só da turma de bichinhos.
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/ep40_quente_ou_frio.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, LA, LU, Roteiro, busto, cab, call, corpo  # noqa: E402

R = Roteiro("laurinha/ep40-quente-ou-frio", "40_quente_ou_frio", "luisinho")
CASA, COZ, JARDIM, BAN = "plano_casa_frente", "plano_cozinha", "plano_jardim", "plano_banheiro"
VO, MA, FO, JO = "vovo", "mamae", "formiguinha", "joaninha"
CHAO = 930
PR_X = 1750                      # onde a vovó escondeu o presente (fundo do jardim, à direita)


def dur(T):
    return [round(t1 - t0, 2) for t0, t1, _ in T]


def a(x, *acoes, turn=0.0, **kw):
    out = []
    for ac in acoes:
        do, t = ac[0], (ac[1] if len(ac) > 1 else 0.0)
        d = {"t": t, "do": do, "dur": "resto"}
        if do == "dance":
            d["style"] = ac[2] if len(ac) > 2 else "festa"
        elif do == "esfregar":
            d["onde"] = ac[2] if len(ac) > 2 else "cabeca"
        elif do == "derreter":
            d["parte"] = ac[2] if len(ac) > 2 else "bracinho"
        elif do == "comer":
            d["item"] = ac[2] if len(ac) > 2 else "picole"
        elif do == "jump":
            d = {"t": t, "do": "jump", "dur": 0.8, "height": ac[2] if len(ac) > 2 else 150}
        elif len(ac) > 2:
            d["dur"] = ac[2]
        out.append(d)
    return {"x": x, "turn": turn, "acoes": out, **kw}


def g(x, *acoes, turn=0.0, **kw):
    return a(x, *acoes, turn=turn, y=1010, depth=0.85, **kw)


def fundo(at, depth=0.85):
    return at | {"depth": depth}


def BU(x=1300, y=580):
    return {"x": x, "y": y, "zoom": 1.32, "zoom_fim": 1.38}


def obj(id_, x, y, depth, d, z=1, fixo=None, lin=None, pts=None):
    d = max(0.6, d)
    ks = [{"t": 0.0, "pose": dict(fixo or {}), "ease": "step"}]
    for c, (v0, v1) in (lin or {}).items():
        ks[0]["pose"][c] = float(v0)
        ks.append({"t": round(d - 0.06, 2), "pose": {c: float(v1)}, "ease": "linear"})
    for c, vs in (pts or {}).items():
        ks += [{"t": round(t, 2), "pose": {c: float(v)}, "ease": "out"} for t, v in vs]
    return {"id": id_, "x": x, "y": y, "z": z, "depth": depth, "keys": sorted(ks, key=lambda k: k["t"])}


def anda(at, x1, d, como="walk", t0=0.0):
    at["acoes"] = [{"t": t0, "do": como, "to_x": float(x1), "dur": round(max(0.6, d) - t0 - 0.1, 2)}]
    return at


def em(t0, versos, *alvos, default=0.4):
    return R.tp(t0, versos, *alvos, default=default)


def ks(fixo=None, *muda):
    """canais de pose do personagem: `fixo` desde o começo; `muda` = (t, canal, valor) — o melado, a neve, o suor."""
    k = [{"t": 0.0, "pose": dict(fixo or {}), "ease": "step"}]
    k += [{"t": round(t, 2), "pose": {c: float(v)}, "ease": "out"} for t, c, v in muda]
    return {"keys": k}


QUENTE = {"suor": 1.0}
FRIO = {"frio": 1.0}


def sol(d, x=2510, y=470, depth=0.36, boca=(), pisca=None, key="sol", z=0):
    pts = {}
    if boca:
        pts["boca"] = [p for t in boca for p in ((round(t, 2), 1.0), (round(t + 0.4, 2), 0.0))]
    if pisca is not None:
        pts["lid"] = [(round(pisca, 2), 1.0), (round(pisca + 0.3, 2), 0.0)]
    return {key: obj("sol", x, y, depth, d, z=z, lin={"giro": (0.0, round(max(0.6, d) * 0.4, 2))}, pts=pts or None)}


def presente(d, x=PR_X, depth=0.55, brilho=0.0, aberto=0.0, abre=None, picole=None, com_picole=0.0, derrete=None, derretido=0.0,
             espirra=None, key="pr", z=2):
    """o PRESENTE da vovó (origem no chão): `abre` t em que a tampa pula; `picole` t em que o picolé sobe; `derrete` (t0, t1);
    `espirra` t do suco espirrando; `brilho` estrelinhas em volta."""
    d = max(0.6, d)
    fixo = {"abre": aberto, "picole": com_picole, "derrete": derretido, "espirra": 0.0, "brilho": brilho}
    pts = {}
    if abre is not None:
        pts["abre"] = [(abre, 0.0), (round(abre + 0.7, 2), 1.0)]
    if picole is not None:
        pts["picole"] = [(picole, 0.0), (round(picole + 0.8, 2), 1.0)]
    if derrete is not None:
        pts["derrete"] = [(derrete[0], derretido), (derrete[1], 1.0)]
    if espirra is not None:
        pts["espirra"] = [(espirra, 0.0), (round(espirra + 0.9, 2), 1.0)]
    out = obj("presente", x, CHAO + 10, depth, d, z=z, fixo=fixo, lin={"fase": (0.0, round(d * 1.2, 2))}, pts=pts or None)
    for k in out["keys"]:                       # as curvas (abre/derrete/espirra) em linha reta, sem pular
        if any(c in k["pose"] for c in ("abre", "picole", "derrete", "espirra")):
            k["ease"] = "linear"
    return {key: out}


def moita(d, x, depth=0.45, key="mt", z=1, balanca=None):
    pts = {"balanca": [(round(balanca, 2), 1.0), (round(balanca + 0.6, 2), 0.0)]} if balanca is not None else None
    return {key: obj("moita", x, CHAO - 60, depth, d, z=z, lin={"onda": (0.0, round(max(0.6, d), 1))}, pts=pts)}


def longe(cam=None, **kw):
    """o FRIO da brincadeira: o canto do jardim LONGE do presente, com a neve caindo (sem sair do jardim)."""
    return {"cenario": JARDIM, "camera": cam or corpo(1100), "fx": ["neve"], **kw}


def gotas(d, x, y, n=3, key="gt_", depth=0.13):
    return {f"{key}{i}": obj("gotinha", x + (i - 1) * 150, y, depth, d, z=6, fixo={},
                             lin={"y": (y, y + 260 + 40 * i)}) for i in range(n)}


def banda(d, cen=JARDIM, extra=None, obj_extra=None, fx=None):
    p = R.banda(cen, d, teclado=True, sax=LA, bateria=LU, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04},
                extra=extra or {}, fx=fx)
    p["cantam"] = [LA]
    if obj_extra:
        p["objetos"].update(obj_extra)
    return p


# ───────── intro: que calor! quente ou frio? ─────────
T = R.tempos("intro#1", [{"seg": 4.0}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 2.4}, {"seg": 2.2}, {"seg": 0.0}])
d = dur(T)
tz = em(T[1][0], T[1][2], "zum", default=round(d[1] * 0.6, 2))
R.partes["intro#1"] = [
    {"seg": 4.0, "cenario": JARDIM, "camera": {"x": 1300, "y": 560, "zoom": 1.0, "zoom_fim": 1.15}, "fx": ["calor"],
     "titulo": "o jardim da vovó num calorão", "objetos": {**sol(d[0], x=1900, y=540, depth=0.45, boca=(1.2,)),
                                                          **presente(d[0], x=PR_X - 300, depth=0.4, brilho=1.0)}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300), "titulo": "que calor", "cantam": [LA], "fx": ["calor"],
     "callout": [call(0.2, "QUE CALOR, GENTE!", "laranja"), call(round(tz, 2), "ZUM, ZUM!", "amarelo")],
     "objetos": sol(d[1]),
     "atores": {LA: a(900, ("dance", 0.0, "abana"), ("zum", round(tz, 2)), turn=0.35, **ks(QUENTE)),
                LU: fundo(a(1800, ("ofegante", 0.1), turn=-0.3, **ks(QUENTE)), 0.85)}},
    R.dividida({"cenario": JARDIM, "camera": {"x": 1500, "y": 560, "zoom": 1.45, "zoom_fim": 1.52}, "fx": ["calor"],
                "objetos": presente(d[2], depth=0.5, brilho=1.0),
                "atores": {LA: a(1250, ("dance", 0.0, "abana"), turn=0.3, **ks(QUENTE))}},
               longe({"x": 1000, "y": 560, "zoom": 1.45, "zoom_fim": 1.52},
                     atores={LU: a(1000, ("dance", 0.0, "treme"), turn=-0.2, **ks(FRIO))}),
               linhas=1, layout="diagonal", callout=[call(0.1, "QUENTE OU FRIO?", "laranja")]),
    {"linhas": 1, "cenario": JARDIM, "camera": BU(1300), "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "LAURINHA E LUISINHO!", "roxo")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("fofinho", 0.1), turn=-0.35)}},
    {**banda(d[4]), "titulo": "a banda no jardim"},
    {"seg": 2.2, "cenario": JARDIM, "camera": {"x": PR_X, "y": 640, "zoom": 1.55, "zoom_fim": 1.7}, "titulo": "o presente escondido",
     "objetos": {**presente(d[5], depth=0.6, brilho=1.0), **moita(d[5], PR_X - 480, depth=0.55, balanca=0.8)}},
    {"seg": 0.0, "cenario": JARDIM, "camera": busto(1150), "titulo": "a vovó tem um segredo",
     "atores": {VO: a(1150, ("sorriso", 0.1), ("pensar", round(max(0.3, d[6] * 0.45), 2)), turn=0.3, expr="joy")}},
]


# ───────── 1º verso: a vovó esconde o presente; quente ou frio ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": CASA, "camera": corpo(1300), "callout": [call(0.3, "A VOVÓ ESCONDEU UM PRESENTE!", "rosa")],
     "atores": {VO: anda(a(700, turn=0.4, segura="presente", expr="joy"), 1500, d[0], como="sneak")}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1500), "callout": [call(0.3, "LÁ NO FUNDO DO JARDIM!", "verde")],
     "objetos": presente(d[1], brilho=1.0),
     "atores": {VO: a(1100, ("wave", 0.2), ("pensar", round(d[1] * 0.55, 2)), turn=0.35, expr="joy")}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300), "callout": [call(0.3, "O LUISINHO FOI PROCURAR!", "azul")],
     "atores": {LU: anda(a(500, turn=0.4), 1250, d[2], como="sneak"),
                LA: fundo(a(1900, ("look_around", 0.2), turn=-0.3), 0.85)}},
    R.dividida({"cenario": JARDIM, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LA: a(1300, ("cheguei", 0.1), ("apontar_camera", round(d[3] * 0.5, 2)), turn=0.2)}},
               {"cenario": JARDIM, "camera": {"x": 900, "y": 560, "zoom": 1.4, "zoom_fim": 1.48},
                "objetos": moita(d[3], 1350, depth=0.5),
                "atores": {LU: a(850, ("look_around", 0.1), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.3, "E A LAURINHA AJUDOU!", "rosa")]),
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1450), "callout": [call(0.3, "SE ELE CHEGA PERTINHO…", "laranja")],
     "objetos": {**presente(d[4], brilho=0.6), **moita(d[4], 450, depth=0.5)},
     "atores": {LU: anda(a(700, turn=0.4), 1300, d[4], como="sneak")}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1400), "fx": ["calor"], "callout": [call(0.3, "É QUENTE! VAI SE ABANAR!", "vermelho")],
     "objetos": {**presente(d[5], brilho=1.0), **sol(d[5], x=150, boca=(0.6,))},
     "atores": {LU: a(1250, ("dance", 0.1, "abana"), turn=0.3, **ks(QUENTE)),
                LA: fundo(a(450, ("point", 0.3), ("laugh", round(d[5] * 0.6, 2)), turn=0.3), 0.85)}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300, x_fim=1050), "callout": [call(0.3, "SE ELE VAI PRA LONGE…", "azul")],
     "objetos": presente(d[6], x=2150, depth=0.4, brilho=0.6),
     "atores": {LU: anda(a(1600, turn=-0.4), 600, d[6], como="sneak")}},
    {"linhas": 1, **longe(corpo(1100)), "callout": [call(0.3, "É FRIO! VAI TREMER!", "azul")],
     "atores": {LU: a(800, ("dance", 0.0, "treme"), turn=0.3, **ks({}, (0.4, "frio", 1.0))),
                LA: fundo(a(1900, ("point", 0.2), ("laugh", round(d[7] * 0.6, 2)), turn=-0.3), 0.85)}},
]


# ───────── refrão: quente ou frio? abana, abana, abanou! / zum, zum! tremeu, congelou! ─────────
# 07/12: os 3 refrões no JARDIM (a brincadeira não sai dali) e a história andando entre eles — 1º: o presente ainda
# escondido; 2º (logo depois do "se melou inteiro"): o Luisinho dança MELADO de suco; 3º (depois que a vovó trouxe
# picolé pra todos): o frio é o picolé gelado na mão. Coadjuvante = bichinho do jardim / a vovó.
REF = {
    1: dict(dupla=(LA, LU), close=LU, trio=(LA, FO, LU), coad=FO, xq=1100, xf=1000,
            pres=dict(brilho=1.0), lu={}, picole=False),
    2: dict(dupla=(LU, LA), close=LA, trio=(LU, JO, LA), coad=JO, xq=1500, xf=900,
            pres=dict(aberto=1.0, com_picole=1.0, derretido=1.0), lu={"melado": 1.0}, picole=False),
    3: dict(dupla=(LA, LU), close=LU, trio=(LA, VO, LU), coad=VO, xq=1200, xf=1100,
            pres=dict(aberto=1.0, com_picole=1.0, derretido=1.0), lu={}, picole=True),
}
XS = ((800, 1800), (650, 1550), (1000, 2000), (700, 1700))
GRUPOS = [2, 2, 2, 2]                # QUENTE (pergunta + abana) · FRIO (pergunta + zum + congelou) — duas vezes
CAL_ABANA = "ABANA, ABANA, ABANOU!"
CAL_CONG = "ZUM, ZUM! TREMEU, CONGELOU!"


def congela(t0, versos, dd):
    """tempos do "zum, zum!" e do "congelou" (a estátua) e a neve crescendo no "tremeu"."""
    tz = em(t0, versos, "zum", default=round(dd * 0.4, 2))
    tc = em(t0, versos, "congelou", default=round(dd * 0.8, 2))
    tt = em(t0, versos, "tremeu", default=round(dd * 0.6, 2))
    return tz, tc, tt


def refrao(n):
    """4 planos, todos no jardim: QUENTE (a dupla abanando perto do presente, no sol) · tela dividida perto | longe (um
    abana no sol, o outro treme, zum, congela na neve) · a turma do jardim abanando · FRIO com o coadjuvante."""
    T = R.tempos(f"refrao#{n}", [{"linhas": k} for k in GRUPOS])
    out = []
    cfg = REF[n]

    def pose(c, base):                      # o Luisinho continua melado no 2º refrão
        return base | (cfg["lu"] if c == LU else {})

    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tab = em(t0, versos, "abana", default=round(dd * 0.45, 2))
        tz, tc, tt = congela(t0, versos, dd)
        cal_frio = [call(0.05, "QUENTE OU FRIO?", "laranja"), call(round(max(0.6, tz - 0.05), 2), CAL_CONG, "azul")]
        if i == 0:
            q1, q2 = cfg["dupla"]
            x1, x2 = XS[n % 4]
            out.append({"linhas": 2, "cenario": JARDIM, "camera": corpo(1300), "fx": ["calor"],
                        "objetos": {**sol(dd, boca=(0.5,)), **presente(dd, x=cfg["xq"], depth=0.4, **cfg["pres"])},   # xq = no vão entre os dois (nunca atrás das pernas)
                        "callout": [call(0.05, "QUENTE OU FRIO?", "laranja"), call(round(tab, 2), CAL_ABANA, "vermelho")],
                        "atores": {q1: a(x1, ("dance", 0.0, "abana"), turn=0.3, **ks(pose(q1, QUENTE))),
                                   q2: a(x2, ("dance", 0.1, "abana"), turn=-0.3, **ks(pose(q2, QUENTE)))}})
        elif i == 1:
            q = cfg["close"]
            outro = cfg["dupla"][0] if cfg["dupla"][0] != q else cfg["dupla"][1]
            frio_q = a(1000, ("pensar", 0.0), ("dance", round(max(0.3, tz - 0.6), 2), "treme"), ("zum", round(tz, 2)),
                       ("estatua", round(tc, 2)), turn=-0.2,
                       **ks(pose(q, {}), (round(max(0.3, tz - 0.6), 2), "frio", 0.4), (tt, "frio", 1.0)))
            out.append(R.dividida({"cenario": JARDIM, "camera": {"x": 1500, "y": 560, "zoom": 1.45, "zoom_fim": 1.52},
                                   "fx": ["calor"], "objetos": presente(dd, x=1800, depth=0.5, **cfg["pres"]),
                                   "atores": {outro: a(1350, ("dance", 0.0, "abana"), turn=0.3, **ks(pose(outro, QUENTE)))}},
                                  longe({"x": 1000, "y": 560, "zoom": 1.45, "zoom_fim": 1.52}, atores={q: frio_q}),
                                  linhas=2, layout="diagonal", callout=cal_frio))
        elif i == 2:
            trio = cfg["trio"]
            out.append({"linhas": 2, "cenario": JARDIM, "camera": {"x": 1300, "y": 600, "zoom": 1.0, "zoom_fim": 1.06},
                        "flash": n == 1, "fx": ["calor", "estrelas"],
                        "callout": [call(0.05, "QUENTE OU FRIO?", "laranja"), call(round(tab, 2), CAL_ABANA, "vermelho")],
                        "atores": {c: fundo(a(x, ("dance", 0.05 * j, "abana"), turn=tv_,
                                              **({"expr": "joy"} if c == VO else {}), **ks(pose(c, QUENTE) if c in (LA, LU) else {})),
                                            0.85)
                                   for j, (c, x, tv_) in enumerate(zip(trio, (650, 1300, 1950), (0.25, 0.0, -0.25)))}})
        else:
            q, c2 = cfg["dupla"][1], cfg["coad"]
            pic = {"segura": "picole"} if cfg["picole"] else {}
            out.append({"linhas": 2, **longe(corpo(1300)), "callout": cal_frio,
                        "atores": {q: a(750, ("dance", 0.0, "treme"), ("zum", round(max(0.05, tz), 2)), ("estatua", round(tc, 2)),
                                        turn=0.3, **pic, **ks(pose(q, {"frio": 0.4}), (tt, "frio", 1.0))),
                                   c2: fundo(a(1650, ("dance", 0.1, "treme"), ("estatua", round(tc, 2)), turn=-0.3,
                                               **({"expr": "joy"} if c2 == VO else {})), 0.85)}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 2.8}, {"seg": 2.3}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": BU(1300), "callout": [call(0.2, "BORA, TURMINHA!", "laranja")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("cheguei", 0.3), turn=-0.35)}},
    R.dividida({"cenario": JARDIM, "camera": {"x": 1000, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LA: a(1000, ("wave", 0.1), turn=0.2)}},
               {"cenario": JARDIM, "camera": {"x": 1650, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LU: a(1650, ("wave", 0.2), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.1, "LAURINHA E LUISINHO!", "roxo")]),
    {"seg": d[2], "cenario": JARDIM, "camera": {"x": PR_X - 100, "y": 520, "zoom": 1.3, "zoom_fim": 1.4}, "fx": ["calor"],
     "titulo": "o sol de olho no presente (e ele vai derreter o picolé…)",
     "objetos": {**sol(d[2], x=PR_X - 350, y=560, depth=0.5, boca=(0.4,), pisca=1.4), **presente(d[2], depth=0.55, brilho=1.0)}},
    {"seg": d[3], **longe(corpo(1300)), "titulo": "a formiguinha e a joaninha também brincam: frio!",
     "atores": {FO: fundo(a(900, ("dance", 0.0, "treme"), turn=0.3), 0.8),
                JO: fundo(a(1700, ("dance", 0.1, "treme"), ("estatua", round(d[3] * 0.6, 2)), turn=-0.3), 0.8)}},
    {"seg": 0.0, "cenario": JARDIM, "camera": corpo(1500), "titulo": "a moita mexeu: o presente tá ali?",
     "objetos": {**presente(d[4], brilho=1.0), **moita(d[4], PR_X - 450, depth=0.55, balanca=0.4)},
     "atores": {VO: fundo(a(800, ("sorriso", 0.2), turn=0.35, expr="joy"), 0.85)}},
]


# ───────── ponte: os comandos ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4)
d = dur(T)
tpula = em(T[3][0], T[3][2], "pula", default=round(d[3] * 0.4, 2))
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300), "fx": ["calor"], "callout": [call(0.1, "QUENTE! ABANA!", "vermelho")],
     "objetos": {**sol(d[0]), **presente(d[0], x=1300, depth=0.4, brilho=1.0)},
     "atores": {LA: a(800, ("dance", 0.0, "abana"), turn=0.35, **ks(QUENTE)),
                VO: fundo(a(1850, ("dance", 0.1, "abana"), turn=-0.3, expr="joy"), 0.85)}},
    {"linhas": 1, **longe(BU(1100)), "callout": [call(0.1, "FRIO! TREME!", "azul")],
     "atores": {LU: a(1100, ("dance", 0.0, "treme"), **ks(FRIO))}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1450), "callout": [call(0.1, "QUENTINHO, QUENTINHO…", "laranja")],
     "objetos": presente(d[2], brilho=1.0),
     "atores": {LU: anda(a(700, turn=0.4), 1250, d[2], como="sneak")}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1450), "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "ACHOU! PULA, GENTE!", "verde")],
     "objetos": presente(d[3], brilho=1.0),
     "atores": {LU: a(1150, ("jump", round(tpula, 2), 170), turn=0.35), LA: fundo(a(500, ("jump", round(tpula + 0.15, 2), 150), turn=0.3), 0.85)}},
]


# ───────── 2º verso: a VIRADA — era um picolé, e o sol foi mais ligeiro ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
tab_ = round(d[2] * 0.35, 2)
tesp = em(T[7][0], T[7][2], "melou", default=round(d[7] * 0.4, 2))
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1450), "fx": ["estrelas"], "callout": [call(0.3, "O LUISINHO ACHOU A CAIXA!", "verde")],
     "objetos": presente(d[0], brilho=1.0),
     "atores": {LU: a(1150, ("shock_reaction", 0.2), ("cheguei", round(d[0] * 0.5, 2)), turn=0.35)}},
    {"linhas": 1, "cenario": JARDIM, "camera": {"x": 1500, "y": 520, "zoom": 1.05, "zoom_fim": 1.15}, "fx": ["calor"],
     "callout": [call(0.3, "BEM EMBAIXO DO SOL QUENTE!", "laranja")],
     "objetos": {**sol(d[1], x=PR_X, y=560, depth=0.5, boca=(0.5, 1.6)), **presente(d[1])},
     "atores": {LU: a(1050, ("dance", 0.0, "abana"), ("derreter", round(d[1] * 0.5, 2), "bracinho"), turn=0.35, **ks(QUENTE))}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1450), "callout": [call(0.3, "ABRIU CORRENDO, ANIMADO!", "rosa")],
     "objetos": presente(d[2], abre=tab_),
     "atores": {LU: a(1150, ("take", 0.0), ("jump", round(tab_ + 0.3, 2), 120), turn=0.35)}},
    R.dividida({"cenario": JARDIM, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LU: a(1300, ("shock_reaction", 0.1), turn=0.2, expr="surprised")}},
               {"cenario": JARDIM, "camera": {"x": PR_X, "y": 600, "zoom": 1.25, "zoom_fim": 1.32},
                "objetos": presente(d[3], depth=0.6, aberto=1.0, picole=0.2)},
               linhas=1, layout="diagonal", callout=[call(0.2, "QUE PRESENTE DIFERENTE!", "verde")]),
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1450), "fx": ["coracoes"], "callout": [call(0.3, "UM PICOLÉ DE MORANGO!", "rosa")],
     "objetos": presente(d[4], aberto=1.0, com_picole=1.0),
     "atores": {LU: a(1100, ("sorriso", 0.1), ("lingua", round(d[4] * 0.5, 2)), turn=0.35)}},
    {"linhas": 1, "cenario": JARDIM, "camera": {"x": 1500, "y": 480, "zoom": 1.2, "zoom_fim": 1.32}, "fx": ["calor"],
     "callout": [call(0.3, "MAS O SOL FOI MAIS LIGEIRO!", "laranja")],
     "objetos": {**sol(d[5], x=1200, y=700, depth=0.6, boca=(0.4, 1.2, 2.0), pisca=1.6), **presente(d[5], x=PR_X + 200, aberto=1.0, com_picole=1.0,
                                                                                               derrete=(0.6, round(d[5], 2)), key="pr6")}},
    {"linhas": 1, "cenario": JARDIM, "camera": {"x": PR_X, "y": 640, "zoom": 1.5, "zoom_fim": 1.6}, "fx": ["calor"],
     "callout": [call(0.3, "VIROU SUCO NA CAIXINHA!", "rosa")],
     "objetos": presente(d[6], depth=0.6, aberto=1.0, com_picole=1.0, derretido=0.35, derrete=(0.1, round(d[6] * 0.8, 2)))},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1450), "tremor": [round(tesp, 2)],
     "callout": [call(0.2, "E O LUISINHO…", "azul"), call(round(tesp, 2), "SE MELOU INTEIRO!", "rosa")],
     "objetos": presente(d[7], aberto=1.0, com_picole=1.0, derretido=1.0, espirra=round(tesp - 0.2, 2)),
     "atores": {LU: a(1200, ("look_around", 0.0), ("shock_reaction", round(tesp, 2)), turn=0.35,
                      **ks({"melado": 0.0}, (round(tesp + 0.15, 2), "melado", 1.0))),
                LA: fundo(a(450, ("laugh", round(tesp + 0.4, 2)), turn=0.3), 0.85)}},
]


# ───────── intervalo 2 (instrumental): o banho, a banda, a vovó traz picolé pra todo mundo, o polo gelado ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
dd2 = [round(D2 * f_, 2) for f_ in (0.17, 0.16, 0.17, 0.17, 0.16)]
dd2.append(round(D2 - sum(dd2), 2))
R.partes["intervalo#2"] = [
    {"seg": dd2[0], "cenario": JARDIM, "camera": corpo(1300), "titulo": "o pé grudou no suco",
     "objetos": presente(dd2[0], x=1900, aberto=1.0, com_picole=1.0, derretido=1.0),
     "atores": {LU: a(1200, ("grudado", 0.1), turn=0.35, **ks({"melado": 1.0}))}},
    {"seg": dd2[1], "cenario": BAN, "camera": corpo(1300), "fx": ["bolhas"], "titulo": "o Luisinho toma banho do suco",
     "objetos": gotas(dd2[1], 1300, CHAO - 300, n=2, key="pgb"),
     "atores": {LU: a(1300, ("esfregar", 0.1, "cabeca"), ("sacudir", round(dd2[1] * 0.6, 2)),
                      **ks({"melado": 1.0}, (round(dd2[1] * 0.55, 2), "melado", 0.0)))}},
    {**banda(dd2[2]), "titulo": "a banda no jardim (o Luisinho já limpinho)"},
    {"seg": dd2[3], "cenario": COZ, "camera": BU(1300), "fx": ["coracoes"], "titulo": "a vovó pega picolé pra todo mundo",
     "atores": {VO: a(1700, ("entregar", 0.2), turn=-0.35, expr="joy", segura="picole"),
                LU: a(900, ("receber", 0.5), ("abraco", round(dd2[3] * 0.6, 2)), turn=0.35)}},
    {"seg": dd2[4], "cenario": JARDIM, "camera": corpo(1300), "fx": ["calor"],
     "titulo": "no jardim, picolé comido rapidinho — antes que o sol derreta!",
     "objetos": sol(dd2[4], x=2300, boca=(0.5,), pisca=round(dd2[4] * 0.6, 2)),
     "atores": {LA: a(800, ("comer", 0.3, "picole"), turn=0.35),
                LU: fundo(a(1450, ("comer", 0.5, "picole"), turn=-0.3), 0.85)}},
    {"seg": 0.0, **longe(BU(1100)), "titulo": "picolé gelado: a brincadeira volta pro frio",
     "atores": {LA: a(900, ("dance", 0.0, "treme"), turn=0.3, segura="picole", **ks(FRIO)),
                JO: fundo(a(1700, ("dance", 0.1, "treme"), turn=-0.3), 0.85)}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": cab(1300), "callout": [call(0.2, "E VOCÊ? QUENTE OU FRIO?", "laranja")],
     "atores": {LU: a(1300, ("apontar_camera", 0.1), segura="picole")}},
    {"linhas": 1, "cenario": "danca_raios_verde", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {JO: g(640, ("bacana", 0.2), turn=0.2) | {"depth": 1.0}}},
    {"linhas": 1, "cenario": CASA, "camera": BU(1300), "callout": [call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")],
     "atores": {LU: a(880, ("point", 0.1), turn=0.3), MA: a(1720, ("wave", 0.2), turn=-0.3)}},
    {"linhas": 1, "cenario": "danca_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {LA: g(560, ("point", 0.2), ("zum", max(0.6, round(d[3] - 1.4, 2))), turn=0.2) | {"depth": 1.0}}},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": round(min(2.8, dfim - 0.8), 2), "cenario": JARDIM, "camera": corpo(1300), "fx": ["notas"],
     "callout": [call(0.2, "QUENTE OU FRIO?", "laranja"), call(1.4, "TCHAU!", "amarelo")],
     "objetos": sol(2.8),
     "atores": {LA: a(700, ("wave", 0.0), turn=0.35), LU: a(1900, ("beijo", 0.1), ("wave", 1.3), turn=-0.35)}},
    {"seg": 0.0, **longe(cab(1100)), "flash": True,
     "callout": [call(0.2, "ZUM, ZUM!", "amarelo")], "titulo": "o último zum: congelou!",
     "atores": {LA: a(1100, ("zum", 0.1), ("estatua", 1.2), **ks({}, (0.9, "frio", 1.0)))}},
]


# ── vida no cenário: nuvens no céu e o canteiro do jardim (07/12: sem gato/semáforo — não são desta história) ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    if cen in (CASA, JARDIM) and not any(k.startswith(("nv", "sol")) for k in ob):
        for i, x0 in enumerate(((300, 1700, 900, 2100)[j % 4],)):           # uma nuvem (render leve: alvo 1,8–3,0)
            ob[f"nv{i}"] = obj("nuvem", x0, 240 + 50 * i, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 260)})
    if cen == JARDIM and not sb.get("tela_dividida") and not any(k.startswith(("ct", "bat")) for k in ob):   # canteiro de flores
        # 07/12 (usuário: "os objetos estão acima do canteiro"): o canteiro fica SEMPRE do lado oposto ao presente — por
        # cima dele o presente parecia flutuar em cima das flores
        prs = [o["x"] for kk, o in ob.items() if o.get("id") == "presente"]
        xc = (450 if prs[0] > 1300 else 2200) if prs else (450, 2200)[j % 2]
        ob["ct"] = obj("canteiro", xc, CHAO - 80, 0.32, dd, z=1, lin={"vento": (0.0, round(dd, 1))})   # atrás da linha dos pés
    if not ob:
        sb.pop("objetos", None)


for chave, planos in R.partes.items():
    k_info = chave if chave in R.info else f"{chave}#1"
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(k_info, planos))):
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), j)

R.salvar("Roteiro de 40 'Quente ou Frio?' (take 'Quente ou Frio', 2:51, Style batida nova, nota 4,8; letra na receita dos "
         "Fofolucos): a brincadeira de quente ou frio no jardim da vovó — o presente escondido (prop novo `presente`), o "
         "Luisinho procura e a Laurinha guia pela voz; QUENTE = abana (estilo novo `abana`, suor, sol, fx novo `calor`), FRIO = "
         "treme (canal novo `frio`: neve na cabeça, fx novo `neve`) e congela; a virada: era um picolé de morango, o sol "
         "derreteu, virou suco e espirrou no Luisinho (canal novo `melado`). Tudo no jardim da vovó (07/12: nada de outros "
         "vídeos). Gerado por scripts/roteiros/ep40_quente_ou_frio.py.")

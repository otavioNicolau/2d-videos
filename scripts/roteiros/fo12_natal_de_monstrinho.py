"""Roteiro verso a verso do canal FOFOLUCOS — 12 "Natal de Monstrinho!" (take inteiro, 2:42, 136 BPM, estilo F5, nota 4,5)
→ canais/fofolucos/musicas/12_natal_de_monstrinho/roteiro.json.

O NATAL na Vila Monstrinha, na SALA DE NATAL (cenário novo `mon_natal`: lareira com chaminé, meias, festão, janela de
noite): a turma monta a ÁRVORE (`arvore_natal`) — o BILU põe a ESTRELA na pontinha do chifrinho (canal novo `estrela`
do monstrinho; a árvore fica sem estrela, a estrela é dele o vídeo todo) e o GOGO pisca o olhão e vira PISCA-PISCA
(canal novo `pisca`: halo colorido trocando de cor nos olhinhos das hastes). Refrão = "pisca, pisca, faz assim! rawr!
plim, plim, plim!" (a turma dança em volta da árvore, sininho na mão — item novo `sininho`). Ponte = comandos de enfeitar
(bolinha, festão, pisca, levanta a mão; presente — item novo `presente` —, gira, abraço, noite bonita). 2º verso = a
VIRADA: de noite, TUM-TUM-TUM na chaminé; a turma escondidinha atrás da árvore faz RAWR um por um… era o PAPAI NOEL
(`papai_noel`), que ri e responde "HO, HO… RAWR!".
Bíblia: canais/fofolucos/BIBLIA_VISUAL.md — CABEÇA / BUSTO / CORPO, chifres/antenas no quadro, closes do Zuzu em BUSTO,
nunca monstrinho na frente da própria cor, nunca "monstro".
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/fo12_natal_de_monstrinho.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, Roteiro, busto, cab, call, corpo  # noqa: E402

R = Roteiro("fofolucos/ep12-natal-de-monstrinho", "12_natal_de_monstrinho", "gogo")
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
NATAL, VILA, NOITE, PALCO, CEU = "mon_natal", "mon_vila", "mon_noite", "mon_palco", "mon_abertura"
QUARTO, FESTA, ESCOLA, JAN, PARQUE, COZ, CAMPO = "mon_quarto", "mon_festa", "mon_escola", "mon_jantar", "mon_parque", "mon_cozinha", "mon_campinho"
CHAO = 935
XL = 2000                         # a lareira (com a chaminé) fica à direita da sala


def dur(T):
    return [round(t1 - t0, 2) for t0, t1, _ in T]


def a(x, *acoes, turn=0.0, **kw):
    out = []
    for ac in acoes:
        do, t = ac[0], (ac[1] if len(ac) > 1 else 0.0)
        d = {"t": t, "do": do, "dur": "resto"}
        if do == "dance":
            d["style"] = ac[2] if len(ac) > 2 else "festa"
        elif do == "jump":
            d = {"t": t, "do": "jump", "dur": 0.8, "height": ac[2] if len(ac) > 2 else 140}
        elif len(ac) > 2:
            d["dur"] = ac[2]
        out.append(d)
    return {"x": x, "turn": turn, "acoes": out, **kw}


def g(x, *acoes, turn=0.0, **kw):
    return a(x, *acoes, turn=turn, y=1010, depth=0.85, **kw)


def obj(id_, x, y, depth, d, z=1, fixo=None, lin=None, pts=None):
    d = max(0.6, d)
    ks = [{"t": 0.0, "pose": dict(fixo or {}), "ease": "step"}]
    for c, (v0, v1) in (lin or {}).items():
        ks[0]["pose"][c] = float(v0)
        ks.append({"t": round(d - 0.06, 2), "pose": {c: float(v1)}, "ease": "linear"})
    for c, vs in (pts or {}).items():
        ks += [{"t": round(t, 2), "pose": {c: float(v)}, "ease": "out"} for t, v in vs]
    return {"id": id_, "x": x, "y": y, "z": z, "depth": depth, "keys": sorted(ks, key=lambda k: k["t"])}


def anda(at, x1, d, como="sneak", t0=0.0):
    at["acoes"] = [{"t": t0, "do": como, "to_x": float(x1), "dur": round(max(0.6, d) - t0 - 0.1, 2)}]
    return at


def em(t0, versos, *alvos, default=0.4):
    return R.tp(t0, versos, *alvos, default=default)


def pisca(d, v0=0.0):
    """o olhão do Gogo de PISCA-PISCA: o halo colorido troca de cor sem parar."""
    d = max(0.6, d)
    return {"pose": {"pisca": max(0.05, v0)}, "keys": [{"t": 0.0, "pose": {"pisca": max(0.05, v0)}, "ease": "step"},
                                                      {"t": round(d - 0.05, 2), "pose": {"pisca": round(v0 + d * 3, 2)}, "ease": "linear"}]}


def estrela(v0=1.0, v1=None, t1=None):
    """a estrela de Natal na pontinha do chifrinho do Bilu."""
    if v1 is None:
        return {"pose": {"estrela": float(v0)}}
    return {"pose": {"estrela": float(v0)}, "keys": [{"t": 0.0, "pose": {"estrela": float(v0)}, "ease": "step"},
                                                     {"t": round(t1, 2), "pose": {"estrela": float(v1)}, "ease": "back"}]}


def arvore(d, x=1300, depth=0.95, luzes=1.0, bolinhas=1.0, key="arv", z=1, acende=None, lin_bol=None):
    """a ÁRVORE DE NATAL (sem estrela: a estrela está no chifrinho do Bilu). `acende` = quando o pisca-pisca liga."""
    pts = {"luzes": [(round(acende, 2), 1.0)]} if acende is not None else None
    lin = {"pisca": (0.0, round(max(0.6, d) * 3, 1))}
    if lin_bol:
        lin["bolinhas"] = lin_bol
    return {key: obj("arvore_natal", x, CHAO + 10, depth, d, z=z, fixo={"luzes": 0.0 if acende is not None else luzes,
                                                                         "bolinhas": bolinhas, "estrela": 0.0}, lin=lin, pts=pts)}


def noel(d, x=XL, depth=0.75, key="pn", z=2, ho=(), aceno=True):
    pts = {"ho": [p for t in ho for p in ((round(t, 2), 1.0), (round(t + 0.35, 2), 0.0))]} if ho else None
    return {key: obj("papai_noel", x, CHAO + 10, depth, d, z=z, lin={"aceno": (0.0, round(max(0.6, d) * 1.5, 2))} if aceno else None,
                     pts=pts)}


def banda(cen, d, extra=None, obj_extra=None):
    p = R.banda(cen, d, teclado=True, sax=ZU, bateria=BI, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04}, extra=extra)
    p["atores"][BI].update(estrela())
    p["cantam"] = [ZU]
    if obj_extra:
        p["objetos"].update(obj_extra)
    return p


def dancam(quem, d, style="festa", xs=(380, 960, 1540), turns=(0.2, 0.0, -0.2), **kw):
    out = {}
    for j, (c, x, tv) in enumerate(zip(quem, xs, turns)):
        at = g(x, ("dance", 0.05 * j, style), turn=tv) | kw
        if c == GO:
            at.update(pisca(d))
        elif c == BI:
            at.update(estrela())
        out[c] = at
    return out


# ───────── intro ─────────
T = R.tempos("intro#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 2.8}, {"seg": 0.0}])
d = dur(T)
tr = em(T[1][0], T[1][2], "rawr", default=round(d[1] * 0.6, 2))
R.partes["intro#1"] = [
    {"linhas": 1, "cenario": NATAL, "camera": corpo(1300), "titulo": "natal de monstrinho", "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.3, "NATAL DE MONSTRINHO!", "vermelho")],
     "objetos": arvore(d[0], x=1650, acende=round(d[0] * 0.45, 2)),
     "atores": {GO: a(900, ("dance", 0.0, "festa"), turn=0.3, **pisca(d[0]))}},
    {"linhas": 1, "cenario": NATAL, "camera": busto(1450), "cantam": [GO], "tremor": [round(tr, 2)],
     "callout": [call(0.2, "PISCA, PISCA…", "amarelo"), call(round(tr, 2), "RAWR!", "vermelho")],
     "atores": {GO: a(1450, ("dance", 0.0, "bracos"), ("rawr", round(tr, 2)), **pisca(d[1]))}},
    {"seg": 2.8, "cenario": NATAL, "camera": corpo(1300), "cantam": [GO], "titulo": "a turma enfeita a árvore", "fx": ["estrelas"],
     "objetos": arvore(d[2], x=1300, depth=0.95, key="arv0", lin_bol=(0.2, 1.0)),
     "atores": {TE: a(750, ("take", 0.2), turn=0.35), MI: a(1850, ("dance", 0.1, "cabeca"), turn=-0.35)}},
    {"seg": 0.0, "cenario": "mon_raios_vermelho", "camera": GCAM, "flash": True, "fx": ["estrelas"], "cantam": [GO],
     "callout": [call(0.1, "FOFOLUCOS! RAWR!", "roxo")], "titulo": "fofolucos! rawr!",
     "atores": {TE: g(210, ("rawr", 0.3), turn=0.2), GO: g(710, ("rawr", 0.38), **pisca(d[3])), BI: g(1210, ("rawr", 0.46), **estrela()),
                MI: g(1710, ("rawr", 0.54), turn=-0.2)}},
]


# ───────── 1º verso: a árvore, a estrela no chifrinho e o pisca-pisca ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": VILA, "camera": corpo(1300, 1450), "cantam": [GO], "callout": [call(0.3, "CHEGOU DEZEMBRO NA VILA!", "verde")],
     "atores": {TE: anda(a(700, turn=0.4, expr="joy"), 1200, d[0], como="walk"), MI: a(1850, ("wave", 0.2), turn=-0.3)}},
    R.dividida({"cenario": NATAL, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [GO],
                "atores": {NH: anda(a(1000, turn=0.4, segura="presente"), 1500, d[1], como="walk")}},
               {"cenario": FESTA, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "atores": {ZU: a(1300, ("sacudir", 0.1), turn=-0.3, segura="sininho")}},
               linhas=1, layout="diagonal", callout=[call(0.2, "A TURMA QUIS ENFEITAR!", "laranja")]),
    {"linhas": 1, "cenario": NATAL, "camera": {"x": 1300, "y": 520, "zoom": 1.0, "zoom_fim": 1.1}, "cantam": [GO],
     "callout": [call(0.2, "UMA ÁRVORE BEM GRANDE!", "verde")],
     "objetos": arvore(d[2], x=1450, depth=1.05, luzes=0.0, bolinhas=0.0, key="arv1"),
     "atores": {TE: a(800, ("look_around", 0.1), turn=0.4, expr="surprised")}},
    {"linhas": 1, "cenario": QUARTO, "camera": busto(800), "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.2, "PRO PAPAI NOEL CHEGAR!", "vermelho")],
     "atores": {MI: a(800, ("pensar", 0.1), turn=-0.2)}},
    {"linhas": 1, "cenario": NATAL, "camera": corpo(1250), "cantam": [GO], "callout": [call(0.2, "O BILU PEGOU A ESTRELA…", "amarelo")],
     "objetos": arvore(d[4], x=1700, key="arv2", bolinhas=0.6),
     "atores": {BI: a(900, ("take", 0.2), turn=0.35, segura="estrela_natal")}},
    {"linhas": 1, "cenario": NATAL, "camera": {"x": 1300, "y": 470, "zoom": 1.3, "zoom_fim": 1.38}, "cantam": [GO], "flash": True,
     "fx": ["estrelas"], "callout": [call(0.3, "NA PONTINHA DO CHIFRINHO!", "laranja")],
     "atores": {BI: a(1300, ("cheguei", 0.2), **estrela(0.0, 1.0, min(0.8, d[5] * 0.5)))}},
    {"linhas": 1, "cenario": NATAL, "camera": cab(1300), "cantam": [GO], "callout": [call(0.2, "O GOGO PISCOU O OLHÃO!", "verde")],
     "atores": {GO: a(1300, ("dance", 0.0, "cabeca"), **pisca(d[6]))}},
    R.dividida({"cenario": NATAL, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [GO],
                "atores": {GO: a(1300, ("laugh", 0.1), expr="joy", **pisca(d[7], 2.0))}},
               {"cenario": NATAL, "camera": {"x": 1300, "y": 520, "zoom": 1.1, "zoom_fim": 1.18},
                "objetos": arvore(d[7], x=1300, key="arv3")},
               linhas=1, layout="diagonal", callout=[call(0.2, "PISCA-PISQUINHO!", "rosa")]),
]


# ───────── refrão: natal de monstrinho! pisca, pisca, faz assim! rawr! plim, plim, plim! ─────────
REF = {
    1: dict(cen=NATAL, quem=(GO, MI), trio=("mon_xadrez_azul", (TE, GO, NH)), close=(BI, PARQUE), noel=False),
    2: dict(cen=FESTA, quem=(BI, ZU), trio=("mon_raios_verde", (MI, ZU, NH)), close=(ZU, ESCOLA), noel=True),
    3: dict(cen=NOITE, quem=(NH, TE), trio=("mon_brilho_vermelho", (TE, BI, MI)), close=(GO, JAN), noel=True),
}


def extra_de(q):
    return pisca(4.0) if q == GO else estrela() if q == BI else {}


def refrao(n):
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 2}] * (linhas // 2))
    out = []
    cfg = REF[n]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tr = em(t0, versos, "rawr", "plim", default=round(dd * 0.5, 2))
        if i % 4 == 0:                                     # dois dançam em volta da árvore acesa
            q1, q2 = cfg["quem"]
            ob = arvore(dd, x=1300, depth=0.9, key=f"arvr{n}")
            if cfg["noel"]:
                ob.update(noel(dd, x=2250, depth=0.75, key=f"pnr{n}", z=1))
                ob["cxr"] = obj("caixa_brinquedos", 1020, CHAO + 20, 0.5, dd, z=2, pts={"carrinho": [(round(dd * 0.5, 2), 1.0)]})
            out.append({"linhas": 2, "cenario": cfg["cen"], "camera": corpo(1300), "cantam": [q1], "fx": ["estrelas"],
                        "callout": [call(0.1, "NATAL DE MONSTRINHO!", "vermelho"), call(round(dd * 0.5, 2), "PISCA, PISCA, FAZ ASSIM!", "amarelo")],
                        "objetos": ob,
                        "atores": {q1: a(750, ("dance", 0.0, "bracos"), turn=0.3, **extra_de(q1) | (pisca(dd) if q1 == GO else {})),
                                   q2: a(1850, ("dance", 0.1, "festa"), turn=-0.3, segura="sininho", **extra_de(q2))}})
        elif i % 4 == 1:                                   # "Rawr! Plim, plim, plim!" — RAWR com o sininho × o pisca-pisca do Gogo
            q, _ = cfg["close"]
            out.append(R.dividida(
                {"cenario": cfg["cen"] if cfg["cen"] == NATAL else NATAL, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                 "cantam": [q], "atores": {q: a(1300, ("dance", 0.0, "festa"), ("rawr", round(tr, 2)), turn=0.3, segura="sininho",
                                              **(pisca(dd) if q == GO else extra_de(q)))}},
                {"cenario": NATAL, "camera": {"x": 1300, "y": 520, "zoom": 1.25, "zoom_fim": 1.32},
                 "objetos": arvore(dd, x=1300, key=f"arvd{n}")},
                linhas=2, layout="diagonal",
                callout=[call(0.1, "NATAL DE MONSTRINHO!", "vermelho"), call(round(tr, 2), "RAWR! PLIM, PLIM, PLIM!", "verde")]))
        elif i % 4 == 2:                                   # a turma toda no fundo colorido
            cen, trio = cfg["trio"]
            out.append({"linhas": 2, "cenario": cen, "camera": GCAM, "flash": n == 1, "fx": ["estrelas"], "cantam": [trio[1]],
                        "callout": [call(0.1, "PISCA, PISCA, FAZ ASSIM!", "amarelo")],
                        "atores": dancam(trio, dd, style=("festa", "bracos", "cabeca")[n - 1])})
        else:                                              # RAWR + plim de pertinho (Zuzu em BUSTO)
            q, cen = cfg["close"]
            ob = {}
            if cen == JAN:
                ob = {"mesa": obj("mesa", 1750, CHAO, 0.7, dd, z=1, fixo={"tom": 1.0}),
                      "bdj": obj("bandeja_brigadeiro", 1750, CHAO - 240 * 0.7 * 1.45 + 4, 0.45, dd, z=2, lin={"treme": (0.0, 3.0)})}
            out.append({"linhas": 2, "cenario": cen, "camera": busto(1300), "cantam": [q], "fx": ["estrelas"], "objetos": ob,
                        "callout": [call(round(tr, 2), "RAWR! PLIM, PLIM, PLIM!", "roxo")],
                        "atores": {q: a(1300, ("dance", 0.0, "festa"), ("rawr", round(tr, 2)), segura="sininho",
                                        **(pisca(dd) if q == GO else extra_de(q)))}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"seg": 2.6}, {"seg": 4.2}, {"seg": 4.4}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"seg": 2.6, "cenario": NATAL, "camera": corpo(1300), "cantam": [ZU], "callout": [call(0.1, "FOFOLUCOS! RAWR!", "laranja")],
     "atores": {ZU: a(800, ("rawr", 0.1), turn=0.3), GO: a(1850, ("rawr", 0.3), turn=-0.3, **pisca(d[0]))}},
    {**banda(PALCO, max(0.6, d[1]), obj_extra=arvore(d[1], x=300, depth=0.8, key="arv4")), "seg": 4.2, "titulo": "a banda de Natal no palco"},
    {"seg": 4.4, "cenario": COZ, "camera": corpo(1800), "titulo": "os biscoitos do Papai Noel", "cantam": [NH],
     "callout": [call(0.4, "OS BISCOITOS DO PAPAI NOEL…", "laranja"), call(round(d[2] * 0.6, 2), "NHOQUE!", "vermelho")],
     "atores": {NH: a(1600, ("eat", 0.3), ("fofinho", round(d[2] * 0.6, 2)), turn=0.35, segura="biscoito_mordido")}},
    {"seg": 0.0, "cenario": NOITE, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "uma estrela cadente no céu da Vila",
     "cantam": [GO], "callout": [call(0.5, "OLHA LÁ NO CÉU!", "azul")],
     "objetos": {"com": obj("cometa", 600, 280, 0.5, d[3], z=0, lin={"x": (500, 2100), "y": (250, 360)})},
     "atores": {TE: a(850, ("point", 0.3), turn=0.3), MI: a(1750, ("look_around", 0.2), turn=-0.3)}},
]


# ───────── ponte: os comandos de enfeitar ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4 + [{"linhas": 2}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}])
d = dur(T)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": NATAL, "camera": corpo(1250), "cantam": [GO], "callout": [call(0.1, "PENDURA A BOLINHA!", "vermelho")],
     "objetos": arvore(d[0], x=1600, key="arvp0", lin_bol=(0.3, 1.0)),
     "atores": {MI: a(1100, ("take", 0.1), turn=0.4)}},
    {"linhas": 1, "cenario": FESTA, "camera": {"x": 1000, "y": 520, "zoom": 1.15, "zoom_fim": 1.22}, "cantam": [GO],
     "callout": [call(0.1, "BALANÇA O FESTÃO!", "verde")],
     "atores": {TE: a(1000, ("dance", 0.0, "balanco"), turn=0.2)}},
    {"linhas": 1, "cenario": "mon_raios_laranja", "camera": GCAM, "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.1, "PISCA O PISCA-PISCA!", "amarelo")],
     "atores": {GO: g(960, ("dance", 0.0, "bracos")) | {"depth": 1.15} | pisca(d[2], 1.0)}},
    R.dividida({"cenario": NATAL, "camera": {"x": 1300, "y": 600, "zoom": 1.45, "zoom_fim": 1.52}, "cantam": [BI],
                "atores": {BI: a(1300, ("wave", 0.0), turn=0.3, **estrela())}},
               {"cenario": VILA, "camera": {"x": 1300, "y": 600, "zoom": 1.45, "zoom_fim": 1.52},
                "atores": {NH: a(1300, ("wave", 0.05), turn=-0.3)}},
               linhas=1, layout="vertical", callout=[call(0.1, "LEVANTA A MÃO, A MÃO!", "roxo")]),
    {"linhas": 2, "cenario": NATAL, "camera": corpo(1300), "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.1, "E MAIS!", "verde"), call(round(d[4] * 0.45, 2), "ABRE O PRESENTE!", "vermelho")],
     "objetos": arvore(d[4], x=300, depth=0.8, key="arvp4"),
     "atores": {ZU: a(950, ("cheguei", 0.0), ("receber", round(d[4] * 0.45, 2)), turn=0.35, segura="presente"),
                NH: a(1750, ("jump", round(d[4] * 0.5, 2), 120), turn=-0.35, expr="joy")}},
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.1, "GIRA COM A FITA!", "rosa")],
     "atores": {MI: a(1000, ("dance", 0.0, "roda"), turn=0.3), NH: a(1800, ("slip", 0.4), turn=-0.3)}},
    {"linhas": 1, "cenario": NATAL, "camera": busto(1300), "cantam": [GO], "fx": ["coracoes"],
     "callout": [call(0.1, "UM ABRAÇO APERTADO…", "rosa")],
     "atores": {GO: a(1080, ("abraco", 0.1), turn=0.35, **pisca(d[6])), BI: a(1520, ("abraco", 0.15), turn=-0.35, **estrela())}},
    {"linhas": 1, "cenario": NOITE, "camera": corpo(1300), "cantam": [GO], "flash": True, "fx": ["estrelas"],
     "callout": [call(0.2, "QUE NOITE MAIS BONITA!", "azul")],
     "objetos": {"lant": obj("lanterna", 1300, CHAO - 10, 0.45, d[7], z=4, fixo={"liga": 1.0, "dir": -0.3}, lin={"dir": (-0.3, 0.3)})},
     "atores": {TE: a(850, ("look_around", 0.1), turn=0.3, expr="joy"), ZU: a(1750, ("fofinho", 0.2), turn=-0.3)}},
]


# ───────── 2º verso: a VIRADA — tum, tum, tum na chaminé… era o Papai Noel! ─────────
T = R.tempos("verso#2", [{"linhas": 2}] + [{"linhas": 1}] * 6)
d = [None] + dur(T)                                  # d[2..7] = os planos de 1 linha (mesmos índices de antes)
ttum = em(T[0][0], T[0][2], "tum", default=round(d[1] * 0.55, 2))
tho = em(T[5][0], T[5][2], "rawr", default=round(d[6] * 0.55, 2))
R.partes["verso#2"] = [
    R.dividida({"cenario": NATAL, "camera": {"x": XL, "y": 420, "zoom": 1.45, "zoom_fim": 1.6},
                "tremor": [round(ttum + k * 0.35, 2) for k in range(3)],
                "objetos": arvore(d[1], x=1650, depth=0.9, key="arvv0")},
               {"cenario": NATAL, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [GO],
                "atores": {TE: a(1300, ("espreguicar", 0.1), ("shock_reaction", round(ttum, 2)), turn=0.3)}},
               linhas=2, layout="vertical",
               callout=[call(0.1, "DE NOITE, NA CHAMINÉ…", "roxo"), call(round(ttum, 2), "TUM, TUM, TUM!", "vermelho")]),
    {"linhas": 1, "cenario": NATAL, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.2, "A TURMA, ESCONDIDINHA…", "azul")],
     "objetos": arvore(d[2], x=1300, depth=1.0, key="arvv2", z=3),
     "atores": {MI: anda(a(650, turn=0.4, expr="sly", z=2), 930, d[2], como="sneak"),
                GO: a(1500, ("look_around", 0.2), turn=-0.3, z=2, expr="sly", **pisca(d[2]))}},
    {"linhas": 1, "cenario": NATAL, "camera": corpo(1300), "cantam": [GO], "tremor": [0.2, 0.6, 1.0],
     "callout": [call(0.1, "RAWR! RAWR! RAWR!", "vermelho")],
     "atores": {BI: a(650, ("rawr", 0.05), turn=0.3, **estrela()), GO: a(1300, ("rawr", 0.45), **pisca(d[3])),
                MI: a(1950, ("rawr", 0.85), turn=-0.3)}},
    {"linhas": 1, "cenario": NATAL, "camera": corpo(1850), "cantam": [GO], "flash": True, "fx": ["estrelas"],
     "callout": [call(0.2, "ERA O PAPAI NOEL!", "vermelho")],
     "objetos": noel(d[4], x=XL, depth=0.75, key="pn0")},
    {"linhas": 1, "cenario": NATAL, "camera": corpo(1650), "cantam": [GO], "callout": [call(0.2, "COM O SACO DE PRESENTE!", "verde")],
     "objetos": noel(d[5], x=XL, depth=0.75, key="pn1"),
     "atores": {NH: a(1250, ("receber", 0.2), turn=0.4, segura="presente", expr="joy")}},
    {"linhas": 1, "cenario": NATAL, "camera": {"x": XL, "y": 470, "zoom": 1.25, "zoom_fim": 1.34}, "cantam": [GO],
     "tremor": [round(tho, 2)], "fx": ["estrelas"],
     "callout": [call(0.1, "HO, HO…", "vermelho"), call(round(tho, 2), "RAWR!", "laranja")],
     "objetos": noel(d[6], x=XL, depth=0.75, key="pn2", ho=(0.15, 0.6, round(tho, 2)))},
    {"linhas": 1, "cenario": NATAL, "camera": corpo(1500), "cantam": [GO], "fx": ["coracoes"],
     "callout": [call(0.2, "IGUALZINHO À GENTE!", "rosa")],
     "objetos": noel(d[7], x=XL, depth=0.75, key="pn3", ho=(0.3,)),
     "atores": {GO: a(950, ("laugh", 0.1), turn=0.35, **pisca(d[7])), BI: a(1450, ("laugh", 0.2), turn=0.35, **estrela())}},
]


# ───────── intervalo 2 (só instrumental): a festa com o Papai Noel ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
d1 = round(D2 * 0.36, 2)
d2 = round(D2 * 0.32, 2)
d3 = round(D2 - d1 - d2, 2)
R.partes["intervalo#2"] = [
    {"seg": d1, "cenario": NATAL, "camera": corpo(1450), "fx": ["estrelas"], "titulo": "a turma dança com o Papai Noel", "cantam": [GO],
     "objetos": {**noel(d1, x=XL, depth=0.75, key="pn4", ho=(1.0, 3.0)), **arvore(d1, x=300, depth=0.8, key="arv5")},
     "atores": {GO: a(1050, ("dance", 0.0, "festa"), turn=0.3, **pisca(d1)), MI: a(1600, ("cosquinha", 0.3), turn=0.3)}},
    {**banda(NATAL, d2, extra={NH: a(2300, ("dance", 0.0, "festa"), turn=-0.3, segura="sininho")},
             obj_extra=arvore(d2, x=300, depth=0.8, key="arv6")), "titulo": "a banda toca pro Papai Noel"},
    {"seg": d3, "cenario": NOITE, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "o Papai Noel vai embora pelo céu", "cantam": [GO],
     "objetos": {"com": obj("cometa", 500, 260, 0.55, d3, z=0, lin={"x": (400, 2200), "y": (220, 320)})},
     "atores": {TE: a(800, ("wave", 0.1), turn=0.3), ZU: a(1800, ("wave", 0.2), turn=-0.3)}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4 + [{"seg": 0.0}])
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": NATAL, "camera": cab(1300), "cantam": [GO], "callout": [call(0.2, "E VOCÊ? JÁ FEZ SEU PEDIDO?", "roxo")],
     "atores": {GO: a(1300, ("apontar_camera", 0.1), expr="joy", **pisca(d[0]))}},
    {"linhas": 1, "cenario": "mon_brilho_azul", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"], "cantam": [NH],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {NH: g(640, ("bacana", 0.2), turn=0.2) | {"depth": 1.0}}},
    {"linhas": 1, "cenario": VILA, "camera": busto(1300), "callout": [call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")], "cantam": [TE],
     "atores": {TE: a(850, ("point", 0.1), turn=0.3), ZU: a(1750, ("wave", 0.2), turn=-0.25)}},
    {"linhas": 1, "cenario": "mon_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [GO],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {GO: g(560, ("point", 0.2), ("rawr", max(0.6, round(d[3] - 1.4, 2))), turn=0.2) | {"depth": 1.0} | pisca(d[3])}},
    {"seg": max(0.6, d[4]), "cenario": NATAL, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "a turma em volta da árvore", "cantam": [GO],
     "objetos": arvore(max(0.6, d[4]), x=1300, depth=0.9, key="arvf"),
     "atores": {MI: a(700, ("dance", 0.0, "festa"), turn=0.3), BI: a(1900, ("dance", 0.1, "festa"), turn=-0.3, **estrela())}},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": 3.2, "cenario": CEU, "camera": corpo(1300), "fx": ["estrelas"], "cantam": [GO],
     "callout": [call(0.2, "FOFOLUCOS!", "roxo"), call(1.4, "FELIZ NATAL!", "vermelho")],
     "atores": {c: a(x, ("wave", 0.0 + 0.1 * k), turn=tn_, y=y, depth=dp, z=zz, **(estrela() if c == BI else pisca(3.2) if c == GO else {}))
                for k, (c, x, y, dp, zz, tn_) in
                enumerate(((TE, 400, 880, 0.62, 2, 0.3), (MI, 1000, 880, 0.62, 2, 0.15), (NH, 1600, 880, 0.62, 2, -0.15),
                           (ZU, 2200, 880, 0.62, 2, -0.3), (BI, 700, 975, 0.74, 3, 0.2), (GO, 1900, 975, 0.74, 3, -0.2)))}},
    {"seg": round(dfim - 3.2, 2), "cenario": NATAL, "camera": busto(1300), "flash": True, "fx": ["estrelas"],
     "callout": [call(0.2, "RAWR!", "vermelho")], "titulo": "o RAWR de Natal", "cantam": [GO],
     "atores": {BI: a(1050, ("rawr", 0.1), turn=0.3, expr="joy", **estrela()), GO: a(1600, ("rawr", 0.25), turn=-0.3, **pisca(dfim - 3.2))}},
]


# ── vida no cenário: a árvore pisca na sala; lua na noite; nuvens no céu; balões nos fundos gráficos ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    lado = (2250, 400)[j % 2]
    if cen in (VILA, CEU):
        for i, x0 in enumerate(((300, 1700, 900, 2100)[j % 4], (1500, 600, 2000, 1100)[j % 4])):
            ob.setdefault(f"nv{i}", obj("nuvem", x0, 230 + 50 * i, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 240)}))
    elif cen == NOITE:
        ob.setdefault("lua", obj("lua", (600, 2000)[j % 2], 300, 0.3, dd, z=0, pts={"lid": [(round(dd * 0.6, 2), 1.0)]}))
        if not any(k.startswith("arv") for k in ob):
            ob["arvn"] = obj("arvore_natal", lado, CHAO + 10, 0.55, dd, z=0, fixo={"luzes": 1.0, "bolinhas": 1.0, "estrela": 0.0},
                             lin={"pisca": (0.0, round(dd * 3, 1))})
    elif cen == NATAL and not sb.get("tela_dividida"):
        if not any(k.startswith(("arv", "pn", "bat")) for k in ob):        # a árvore piscando no canto da sala
            ob["arva"] = obj("arvore_natal", 300 if j % 2 else 2300, CHAO + 10, 0.7, dd, z=0,
                             fixo={"luzes": 1.0, "bolinhas": 1.0, "estrela": 0.0}, lin={"pisca": (0.0, round(dd * 3, 1))})
        if sum(1 for o in ob.values() if len(o.get("keys", [])) > 1 or o.get("acoes")) < 2:   # + um balão de festa
            x0 = 2300 if not any(abs(o.get("x", 0) - 2300) < 300 for o in ob.values()) else 300
            ob[f"bala_{x0}"] = obj("balao", x0, 480, 0.28, dd, z=0, fixo={"cor": float(j % 5), "enche": 1.0}, lin={"balanco": (0.0, round(dd, 1))})
    elif cen in (FESTA, QUARTO, ESCOLA, JAN, COZ, PALCO) and not sb.get("tela_dividida"):     # balões de festa nos cantos
        for i in range(2):
            x0 = (330, 2270)[(i + j) % 2]
            ob.setdefault(f"bal{i}_{x0}", obj("balao", x0, 470 + 40 * i, 0.28, dd, z=0, fixo={"cor": float((j + 2 * i) % 5), "enche": 1.0},
                                              lin={"balanco": (0.0, round(dd, 1))}))
    elif cen in (PARQUE, CAMPO):
        for i, x0 in enumerate(((300, 1700, 900, 2100)[j % 4], (1500, 600, 2000, 1100)[j % 4])):
            ob.setdefault(f"nv{i}", obj("nuvem", x0, 230 + 50 * i, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 240)}))
    elif cen.startswith(("mon_raios_", "mon_xadrez_", "mon_brilho_")):   # balões SUBINDO no fundo colorido
        for i in range(2):
            x0 = ((260, 1660, 700, 1240)[(j + i) % 4])
            ob.setdefault(f"bal{i}_{x0}", obj("balao", x0, 1150, 0.3, dd, z=0, fixo={"cor": float((j + i) % 5), "enche": 1.0},
                                              lin={"y": (1150, 380), "balanco": (0.0, round(dd, 1))}))
    if not ob:
        sb.pop("objetos", None)


for chave, planos in R.partes.items():
    k_info = chave if chave in R.info else f"{chave}#1"
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(k_info, planos))):
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), j)

R.salvar("Roteiro do canal Fofolucos — 12 'Natal de Monstrinho!' (take inteiro, 2:42, F5, nota 4,5): a sala de Natal (cenário "
         "novo `mon_natal`); a árvore (`arvore_natal`), a estrela no chifrinho do Bilu (pose `estrela`), o olhão do Gogo de "
         "pisca-pisca (pose `pisca`), sininho e presente (itens novos); ponte de enfeitar; a virada: tum-tum na chaminé, a turma "
         "faz RAWR… era o Papai Noel (`papai_noel`): 'Ho, ho… RAWR!'. Gerado por scripts/roteiros/fo12_natal_de_monstrinho.py.")

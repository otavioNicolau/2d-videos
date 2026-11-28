"""Roteiro verso a verso do canal FOFOLUCOS — 10 "Banho de Monstrinho!" (take inteiro, 2:39, 136 BPM, Dó maior, estilo F5,
nota 4,9; letra 5 a 8 anos) → canais/fofolucos/musicas/10_banho_de_monstrinho/roteiro.json.

A MIMI (a peludinha) brinca na LAMA do quintal (prop `poca` com `lama`) e volta toda pintadinha (canal de pose `lama`);
a turma tampa o nariz, o Gogo estica o olhão: hora do banho! Cenário novo `mon_banheiro` (azulejos lilás-clarinho,
toalhas, xampus, patinho) e a BANHEIRA de pezinho (prop `banheira`: espuma, bolhinhas, respingos, patinho). Refrão =
todo mundo ESFREGA junto (ação nova `esfregar`), "rawr! espuma pelo chão!" (a espuma voa). Ponte = comandos do banho
(orelhinha, atrás do chifrinho, barriguinha, dedinhos do pé, espuma na cabeça, fecha o olho, enxágua e SACODE — ação nova
`sacudir`). 2º verso = a VIRADA: a Mimi sacode para secar e o pelo ESTUFA (canal `estufa`): vira uma nuvem rosa
redondinha rolando pelo chão.
Bíblia: canais/fofolucos/BIBLIA_VISUAL.md — CABEÇA / BUSTO / CORPO, chifres/antenas no quadro, closes do Zuzu em BUSTO,
nunca monstrinho na frente da própria cor (a Mimi rosa fora dos fundos rosa), nunca "monstro".
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/fo10_banho_de_monstrinho.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, Roteiro, busto, cab, call, corpo  # noqa: E402

R = Roteiro("fofolucos/ep10-banho-de-monstrinho", "10_banho_de_monstrinho", "mimi")
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
BAN, VILA, PARQUE, QUARTO, PALCO, CEU, CAMPO = "mon_banheiro", "mon_vila", "mon_parque", "mon_quarto", "mon_palco", "mon_abertura", "mon_campinho"
CHAO = 935
NA_BANHEIRA = CHAO - 255                     # quem está dentro da banheira fica mais alto (aparece da barriga pra cima)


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
            if len(ac) > 3:
                d["dur"] = ac[3]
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


def lama(v0, v1=None, t1=None):
    """manchas de lama da Mimi: fixo em v0, ou indo de v0 a v1 até t1 (o banho tirando a lama)."""
    if v1 is None:
        return {"pose": {"lama": float(v0)}}
    return {"pose": {"lama": float(v0)}, "keys": [{"t": 0.0, "pose": {"lama": float(v0)}, "ease": "step"},
                                                 {"t": round(t1, 2), "pose": {"lama": float(v1)}, "ease": "inout"}]}


def banheira(d, x=1300, espuma=0.75, respingo=None, depth=0.7, key="bh", z=4, patinho=1.0):
    p = {"respingo": [(round(respingo, 2), 1.0)]} if respingo is not None else None
    return {key: obj("banheira", x, CHAO, depth, d, z=z, fixo={"espuma": espuma, "patinho": patinho, "respingo": 0.0},
                     lin={"bolhas": (0.0, round(max(0.6, d) * 1.2, 2))}, pts=p)}


def poca(d, x=1650, splash=None, key="pc", depth=0.55):
    p = {"splash": [(round(splash, 2), 1.0)]} if splash is not None else None
    return {key: obj("poca", x, CHAO + 30, depth, d, z=1, fixo={"lama": 1.0, "splash": 0.0}, pts=p)}


def sabonete(d, x, y, depth=0.6, key="sb", z=5, pulos=()):
    return {key: obj("sabonete", x, y, depth, d, z=z, fixo={"bolhas": 1.0, "pulo": 0.0},
                     pts={"pulo": [(round(t, 2), v) for tp in pulos for t, v in ((tp, 1.0), (tp + 0.3, 0.0))]} if pulos else None)}


def bolhas(d, n=3, j=0, y0=1000):
    return {f"bo{i}": obj("bolha", (350, 1950, 900, 2250, 1500)[(i + j) % 5], y0, 0.3 + 0.06 * (i % 2), d, z=1, fixo={"tam": 1.0},
                          lin={"y": (y0, 250), "balanco": (0.0, round(d, 1))}) for i in range(n)}


def banda(cen, d, extra=None):
    p = R.banda(cen, d, teclado=True, sax=ZU, bateria=BI, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04}, extra=extra)
    p["cantam"] = [ZU]
    return p


def em(t0, versos, *alvos, default=0.4):
    return R.tp(t0, versos, *alvos, default=default)


def mimi_na_banheira(*acoes, x=1300, turn=0.15, **kw):
    return a(x, *acoes, turn=turn, y=NA_BANHEIRA, z=2, **kw)


# ───────── intro ─────────
T = R.tempos("intro#1", [{"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 0.0}])
d = dur(T)
tr = em(T[1][0], T[1][2], "rawr", default=round(d[1] * 0.6, 2))
R.partes["intro#1"] = [
    {"linhas": 1, "cenario": BAN, "camera": corpo(1300), "titulo": "o banho da Mimi", "cantam": [MI],
     "callout": [call(0.3, "BANHO DE MONSTRINHO!", "azul")],
     "objetos": {**banheira(d[0]), **bolhas(d[0], 3)},
     "atores": {MI: mimi_na_banheira(("esfregar", 0.3, "cabeca"), expr="joy")}},
    {"linhas": 1, "cenario": BAN, "camera": busto(1300, 520), "cantam": [MI], "tremor": [round(tr, 2)],
     "callout": [call(0.2, "ESFREGA, ESFREGA…", "verde"), call(round(tr, 2), "RAWR!", "vermelho")],
     "objetos": {**banheira(d[1], respingo=tr), **bolhas(d[1], 3, 1), **sabonete(d[1], 1700, 560, depth=0.4, key="sbi", z=5, pulos=[round(tr, 2)])},
     "atores": {MI: mimi_na_banheira(("esfregar", 0.0, "orelha", round(max(0.4, tr - 0.1), 2)), ("rawr", round(tr, 2)))}},
    {"linhas": 1, "cenario": "mon_raios_laranja", "camera": GCAM, "flash": True, "fx": ["estrelas"], "cantam": [GO],
     "callout": [call(0.1, "FOFOLUCOS! RAWR!", "roxo")],
     "atores": {TE: g(210, ("rawr", 0.3), turn=0.2), GO: g(710, ("rawr", 0.38)), BI: g(1210, ("rawr", 0.46)),
                MI: g(1710, ("rawr", 0.54), turn=-0.2)}},
    {**banda(PALCO, max(0.6, d[3]), extra={MI: a(2300, ("dance", 0.0, "festa"), turn=-0.3)}), "titulo": "teclado, baixo e bateria"},
]


# ───────── 1º verso: a lama do quintal, o nariz tampado e o olhão do Gogo ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
tpula = round(min(d[1] * 0.45, 1.0), 2)
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": PARQUE, "camera": corpo(1300), "cantam": [MI], "callout": [call(0.3, "A MIMI BRINCOU NA LAMA…", "laranja")],
     "objetos": poca(d[0], 1650),
     "atores": {MI: a(900, ("dance", 0.0, "festa"), turn=0.35, expr="joy")}},
    {"linhas": 1, "cenario": PARQUE, "camera": corpo(1400), "cantam": [MI], "callout": [call(round(tpula + 0.5, 2), "PLOFT!", "laranja")],
     "objetos": poca(d[1], 1650, splash=tpula + 0.45),
     "atores": {MI: {**a(1150, turn=0.35, expr="joy", acoes=[]), "acoes": [{"t": tpula, "do": "jump", "to_x": 1650.0, "dur": 0.5}],
                     "keys": [{"t": 0.0, "pose": {"lama": 0.0}, "ease": "step"}, {"t": round(tpula + 0.5, 2), "pose": {"lama": 1.0}, "ease": "step"}]}}},
    {"linhas": 1, "cenario": PARQUE, "camera": busto(1300), "cantam": [MI], "fx": ["estrelas"],
     "callout": [call(0.2, "TODA PINTADINHA!", "laranja")],
     "atores": {MI: a(1300, ("fofinho", 0.1), expr="joy", **lama(1.0))}},
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1300), "cantam": [MI], "callout": [call(0.2, "UÉ? EU TÔ NORMAL!", "rosa")],
     "objetos": {"cm": obj("cama", 1450, CHAO, 0.7, d[3], z=2)},
     "atores": {MI: a(1250, ("sit", 0.1), ("pensar", round(min(1.0, d[3] * 0.5), 2)), turn=0.2, expr="surprised", z=4, **lama(1.0))}},
    {"linhas": 1, "cenario": VILA, "camera": corpo(1300), "cantam": [BI], "callout": [call(0.2, "A TURMA TAMPOU O NARIZ!", "verde")],
     "atores": {BI: a(750, ("tampar_nariz", 0.1), turn=0.3), TE: a(1300, ("tampar_nariz", 0.2)),
                NH: a(1850, ("tampar_nariz", 0.15), turn=-0.3)}},
    {"linhas": 1, "cenario": VILA, "camera": busto(1300, 520), "cantam": [GO], "callout": [call(0.2, "O GOGO ESTICOU O OLHÃO!", "azul")],
     "atores": {GO: a(1300, ("take", 0.2), expr="surprised")}},
    {"linhas": 1, "cenario": "mon_jantar", "camera": corpo(1300), "cantam": [GO], "callout": [call(0.2, "MIMI, TÁ NA HORA…", "roxo")],
     "objetos": {"mesa": {"id": "mesa", "x": 2150, "y": CHAO, "z": 1, "depth": 0.6, "keys": [{"t": 0.0, "pose": {"tom": 1.0}, "ease": "step"}]}},
     "atores": {GO: a(800, ("point", 0.1), turn=0.35), MI: a(1800, ("take", 0.4), turn=-0.35, expr="surprised", **lama(1.0))}},
    {"linhas": 1, "cenario": BAN, "camera": busto(1300, 600), "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.2, "DE UM BANHO DE SABÃO!", "azul")],
     "objetos": {**sabonete(d[7], 1300, 900, depth=0.9, pulos=[0.4, 1.2]), **bolhas(d[7], 4)}},
]


# ───────── refrão: banho de monstrinho! esfrega, esfrega, esfregão! rawr! espuma pelo chão! ─────────
REF = {
    1: dict(lama=(1.0, 0.0), ajuda=(GO, "cabeca"), trio=("mon_raios_azul", (TE, GO, NH)), close=(BI, BAN)),
    2: dict(lama=(0.0, 0.0), ajuda=(NH, "barriga"), trio=("mon_xadrez_verde", (BI, MI, ZU)), close=(ZU, BAN)),
    3: dict(lama=(0.0, 0.0), ajuda=(TE, "orelha"), trio=("mon_xadrez_azul", (NH, TE, MI)), close=(GO, BAN)),
}


def refrao(n):
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 2}] * (linhas // 2))
    out = []
    cfg = REF[n]
    l0, l1 = cfg["lama"]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tr = em(t0, versos, "rawr", default=round(dd * 0.5, 2))
        te = em(t0, versos, "esfrega", default=round(dd * 0.3, 2))
        lm = l0 + (l1 - l0) * i / max(1, len(T) - 1)
        lm2 = l0 + (l1 - l0) * (i + 1) / max(1, len(T) - 1)
        if i % 4 == 0:                                     # a Mimi esfregando na banheira + quem ajuda
            q, onde = cfg["ajuda"]
            out.append({"linhas": 2, "cenario": BAN, "camera": corpo(1300), "cantam": [MI], "fx": ["estrelas"],
                        "callout": [call(0.1, "BANHO DE MONSTRINHO!", "azul"), call(round(te, 2), "ESFREGA, ESFREGÃO!", "verde")],
                        "objetos": {**banheira(dd, x=1450), **bolhas(dd, 3, i)},
                        "atores": {MI: a(1450, ("esfregar", 0.0, "cabeca"), turn=-0.1, y=NA_BANHEIRA, z=2, **lama(lm, lm2, dd)),
                                   q: a(750, ("esfregar", 0.1, onde), turn=0.35)}})
        elif i % 4 == 1:                                   # "Rawr! Espuma pelo chão!" — a Mimi × a espuma voando
            out.append(R.dividida(
                {"cenario": BAN, "camera": {"x": 1300, "y": 520, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [MI],
                 "objetos": banheira(dd, respingo=tr, key="bh"),
                 "atores": {MI: a(1300, ("esfregar", 0.0, "orelha", round(max(0.4, tr - 0.05), 2)), ("rawr", round(tr, 2)),
                                  turn=0.2, y=NA_BANHEIRA, z=2, **lama(lm2))}},
                {"cenario": "mon_brilho_azul", "camera": GCAM,
                 "objetos": {**sabonete(dd, 960, 1000, depth=1.1, key="sb2", pulos=[round(tr, 2)]), **bolhas(dd, 5, i, y0=1100)}},
                linhas=2, layout="diagonal",
                callout=[call(0.1, "BANHO DE MONSTRINHO!", "azul"), call(round(tr, 2), "ESPUMA PELO CHÃO!", "roxo")]))
        elif i % 4 == 2:                                   # a dança do esfrega-esfrega no fundo colorido
            cen, trio = cfg["trio"]
            out.append({"linhas": 2, "cenario": cen, "camera": GCAM, "flash": n == 1, "fx": ["estrelas"], "cantam": [trio[1]],
                        "callout": [call(0.1, "ESFREGA, ESFREGA, ESFREGÃO!", "verde")],
                        "objetos": bolhas(dd, 3, i, y0=1100),
                        "atores": {c: g(x, ("esfregar", 0.05 * j, onde), turn=tv_) for j, (c, x, tv_, onde) in
                                   enumerate(zip(trio, (380, 960, 1540), (0.2, 0.0, -0.2), ("cabeca", "barriga", "orelha")))}})
        else:                                              # RAWR de pertinho no banheiro, espuma pelo chão (Zuzu em BUSTO)
            q, cen = cfg["close"]
            if n == 2:                                     # o Zuzu escorrega no sabonete… e levanta no RAWR
                out.append({"linhas": 2, "cenario": cen, "camera": corpo(1300), "cantam": [q], "fx": ["estrelas"],
                            "callout": [call(0.4, "OPA!", "laranja"), call(round(tr, 2), "RAWR! ESPUMA PELO CHÃO!", "roxo")],
                            "objetos": {**bolhas(dd, 4, i), **sabonete(dd, 1420, CHAO + 20, depth=0.45, key="sbz", z=2)},
                            "atores": {q: a(1200, ("slip", 0.2), ("rawr", round(max(1.3, tr), 2)), turn=0.3)}})
                continue
            out.append({"linhas": 2, "cenario": cen, "camera": busto(1300), "cantam": [q], "fx": ["estrelas"],
                        "callout": [call(round(tr, 2), "RAWR! ESPUMA PELO CHÃO!", "roxo")],
                        "objetos": bolhas(dd, 4, i),
                        "atores": {q: a(1300, ("esfregar", 0.0, "chifre" if q in (BI, ZU) else "cabeca", round(max(0.4, tr - 0.05), 2)),
                                        ("rawr", round(tr, 2)))}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 4.0}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": BAN, "camera": corpo(1300), "cantam": [ZU], "callout": [call(0.2, "FOFOLUCOS! RAWR!", "laranja")],
     "objetos": {**banheira(d[0], x=1750, depth=0.7), **bolhas(d[0], 3)},
     "atores": {ZU: a(700, ("cheguei", 0.0), ("rawr", 1.0), turn=0.3), MI: a(1750, ("rawr", 0.4), turn=-0.3, y=NA_BANHEIRA + 15, z=2)}},
    R.dividida({"cenario": "mon_brilho_laranja", "camera": GCAM, "cantam": [TE], "atores": {TE: g(960, ("rawr", 0.1)) | {"depth": 1.3}}},
               {"cenario": "mon_raios_azul", "camera": GCAM, "atores": {GO: g(960, ("rawr", 0.25)) | {"depth": 1.3}}},
               linhas=1, layout="diagonal", callout=[call(0.1, "FOFOLUCOS!", "roxo")]),
    {**banda(PALCO, max(0.6, d[2]), extra={MI: a(2300, ("dance", 0.0, "festa"), turn=-0.3)}), "titulo": "teclado, baixo e bateria"},
    {"seg": max(0.6, d[3]), "cenario": BAN, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "a turma dança no banheiro", "cantam": [MI],
     "objetos": bolhas(max(0.6, d[3]), 5),
     "atores": {TE: a(650, ("dance", 0.0, "festa"), turn=0.3), NH: a(1950, ("dance", 0.05, "cabeca"), turn=-0.3)}},
]


# ───────── ponte: os comandos do banho ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4 + [{"linhas": 2}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}])
d = dur(T)
ts = em(T[7][0], T[7][2], "sacode", default=round(d[7] * 0.4, 2))
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": BAN, "camera": busto(1300, 520), "cantam": [MI], "callout": [call(0.1, "ESFREGA A ORELHINHA!", "verde")],
     "objetos": {**banheira(d[0]), **bolhas(d[0], 2)},
     "atores": {MI: mimi_na_banheira(("esfregar", 0.05, "orelha"))}},
    {"linhas": 1, "cenario": BAN, "camera": busto(1300), "cantam": [BI], "callout": [call(0.1, "ATRÁS DO CHIFRINHO!", "azul")],
     "objetos": bolhas(d[1], 3, 1),
     "atores": {BI: a(1300, ("esfregar", 0.05, "chifre"))}},
    {"linhas": 1, "cenario": BAN, "camera": busto(1300), "cantam": [NH], "callout": [call(0.1, "LAVA A BARRIGUINHA!", "laranja")],
     "objetos": bolhas(d[2], 3, 2),
     "atores": {NH: a(1300, ("esfregar", 0.05, "barriga"), expr="joy")}},
    R.dividida({"cenario": BAN, "camera": {"x": 1300, "y": 640, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [TE],
                "atores": {TE: a(1300, ("esfregar", 0.1, "pe"), turn=0.3)}},
               {"cenario": BAN, "camera": {"x": 1300, "y": 640, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {ZU: a(1300, ("esfregar", 0.15, "pe"), turn=-0.3)}},
               linhas=1, layout="vertical", callout=[call(0.1, "E ENTRE OS DEDINHOS!", "roxo")]),
    {"linhas": 2, "cenario": BAN, "camera": busto(1300, 520), "cantam": [GO],
     "callout": [call(0.1, "E MAIS!", "verde"), call(round(d[4] * 0.4, 2), "ESPUMA NA CABEÇA!", "azul")],
     "objetos": {**banheira(d[4], espuma=1.0), **bolhas(d[4], 4)},
     "atores": {GO: a(1300, ("dance", 0.0, "cabeca"), ("esfregar", round(d[4] * 0.4, 2), "cabeca"), y=NA_BANHEIRA, z=2)}},
    {"linhas": 1, "cenario": "mon_raios_azul", "camera": GCAM, "cantam": [MI], "fx": ["estrelas"],
     "callout": [call(0.1, "FECHA O OLHO, BEM FECHADO!", "roxo")],
     "atores": {MI: g(960, ("estatua", 0.0), expr="joy") | {"depth": 1.1, "pose": {"lid": 1.0}}}},
    {"linhas": 1, "cenario": BAN, "camera": corpo(1300), "cantam": [MI], "callout": [call(0.1, "ENXÁGUA, ENXÁGUA TUDO…", "azul")],
     "objetos": {**banheira(d[6], espuma=0.3, respingo=round(d[6] * 0.5, 2)),
                 **{f"gt{i}": obj("gotinha", 1080 + 220 * i, 260, 0.28, d[6], z=5, lin={"y": (260, 760)}) for i in range(3)}},
     "atores": {MI: mimi_na_banheira(("esfregar", 0.0, "cabeca"), expr="joy")}},
    {"linhas": 1, "cenario": BAN, "camera": corpo(1300), "cantam": [MI], "fx": ["estrelas"],
     "callout": [call(round(ts, 2), "E SACODE PRO LADO!", "laranja")],
     "objetos": {"ag": obj("bolha", 1300, 700, 0.25, d[7], z=5, fixo={"tam": 1.0}, pts={"estoura": [(round(ts + 0.3, 2), 1.0)]})},
     "atores": {MI: a(1000, ("sacudir", round(max(0.05, ts - 0.1), 2)), turn=0.3), BI: a(1800, ("laugh", round(ts + 0.2, 2)), turn=-0.3)}},
]


# ───────── 2º verso: a VIRADA — o pelo da Mimi ESTUFA ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)


def estufa(v0, v1, t1):
    return {"keys": [{"t": 0.0, "pose": {"estufa": float(v0)}, "ease": "step"}, {"t": round(t1, 2), "pose": {"estufa": float(v1)}, "ease": "out"}]}


R.partes["verso#2"] = [
    {"linhas": 1, "cenario": BAN, "camera": corpo(1300), "cantam": [MI], "fx": ["estrelas"],
     "callout": [call(0.2, "SAIU DO BANHO CHEIROSA!", "rosa")],
     "objetos": {**banheira(d[0], x=1850, espuma=0.2, depth=0.65), **bolhas(d[0], 2)},
     "atores": {MI: anda(a(1650, turn=-0.4, expr="joy"), 1050, d[0], como="walk")}},
    {"linhas": 1, "cenario": BAN, "camera": busto(1300), "cantam": [MI], "callout": [call(0.2, "SACUDIU PRA SECAR!", "laranja")],
     "atores": {MI: a(1300, ("sacudir", 0.1), expr="joy")}},
    {"linhas": 1, "cenario": BAN, "camera": cab(1300), "cantam": [MI], "callout": [call(0.2, "MAS O PELO DA MIMI…", "roxo")],
     "objetos": bolhas(d[2], 2, 3),
     "atores": {MI: {**a(1300, ("take", 0.4), expr="surprised"), **estufa(0.0, 0.25, d[2])}}},
    {"linhas": 1, "cenario": BAN, "camera": corpo(1400), "cantam": [MI], "fx": ["estrelas"], "tremor": [round(d[3] * 0.5, 2)],
     "callout": [call(0.2, "COMEÇOU A ESTUFAR!", "rosa")],
     "atores": {MI: {**a(1100, ("shock_reaction", 0.1), expr="surprised"), **estufa(0.25, 0.7, d[3])},
                TE: a(1900, ("take", 0.3), turn=-0.35, expr="surprised")}},
    {"linhas": 1, "cenario": BAN, "camera": corpo(1300), "cantam": [MI], "callout": [call(0.2, "FOFA, FOFA, FOFA!", "rosa")],
     "atores": {MI: {**a(1300, ("fofinho", 0.1)), **estufa(0.7, 1.0, d[4])}, GO: a(2000, ("laugh", 0.3), turn=-0.35)}},
    {"linhas": 1, "cenario": "mon_raios_azul", "camera": GCAM, "cantam": [MI], "fx": ["estrelas"],
     "callout": [call(0.2, "REDONDINHA, UM BALÃO!", "amarelo")],
     "atores": {MI: g(960, ("bounce", 0.1)) | {"depth": 1.0, "pose": {"estufa": 1.0}}}},
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300, 1550), "cantam": [MI], "fx": ["estrelas"],
     "callout": [call(0.2, "UMA NUVEM ROSA!", "rosa")],
     "atores": {MI: {**anda(a(950, turn=0.4, expr="joy", pose={"estufa": 1.0}), 1750, d[6], como="walk")}}},
    R.dividida({"cenario": CAMPO, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [MI],
                "atores": {MI: a(1300, ("laugh", 0.1), expr="joy", pose={"estufa": 1.0})}},
               {"cenario": CAMPO, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {BI: a(1100, ("laugh", 0.2), turn=0.3), NH: a(1550, ("laugh", 0.3), turn=-0.3)}},
               linhas=1, layout="diagonal", callout=[call(0.2, "ROLANDO PELO CHÃO!", "verde")]),
]


# ───────── intervalo 2 (só instrumental): a festa da espuma ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
d1 = round(D2 / 2, 2)
R.partes["intervalo#2"] = [
    {**banda(PALCO, d1, extra={MI: a(2300, ("dance", 0.0, "festa"), turn=-0.3, pose={"estufa": 0.6})}), "titulo": "teclado, baixo e bateria"},
    {"seg": round(D2 - d1, 2), "cenario": BAN, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "a festa da espuma",
     "cantam": [MI],
     "objetos": {**banheira(D2 - d1, x=1300, depth=0.75, respingo=round((D2 - d1) * 0.5, 2)), **bolhas(D2 - d1, 5)},
     "atores": {BI: a(550, ("dance", 0.0, "festa"), turn=0.3), MI: a(1300, ("dance", 0.1, "cabeca"), expr="joy", y=NA_BANHEIRA, z=2,
                                                                    pose={"estufa": 0.35}),
                ZU: a(2050, ("dance", 0.05, "chute"), turn=-0.3)}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4 + [{"seg": 0.0}])
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": BAN, "camera": cab(1300), "cantam": [MI], "callout": [call(0.2, "E VOCÊ? GOSTA DE BANHO?", "roxo")],
     "atores": {MI: a(1300, ("apontar_camera", 0.1), expr="joy")}},
    {"linhas": 1, "cenario": "mon_brilho_verde", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"], "cantam": [NH],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {NH: g(640, ("bacana", 0.2), turn=0.2) | {"depth": 1.0}}},
    {"linhas": 1, "cenario": "mon_cozinha", "camera": busto(1300), "callout": [call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")], "cantam": [BI],
     "atores": {BI: a(850, ("point", 0.1), turn=0.3), MI: a(1750, ("wave", 0.2), turn=-0.25)}},
    {"linhas": 1, "cenario": "mon_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [GO],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {GO: g(560, ("point", 0.2), ("rawr", max(0.6, round(d[3] - 1.4, 2))), turn=0.2) | {"depth": 1.0}}},
    {"seg": max(0.6, d[4]), "cenario": BAN, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "a turma cheirosa", "cantam": [MI],
     "objetos": bolhas(max(0.6, d[4]), 4),
     "atores": {TE: a(650, ("sorriso", 0.1), turn=0.3), MI: a(1950, ("sorriso", 0.2), turn=-0.3)}},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": 3.0, "cenario": CEU, "camera": corpo(1300), "fx": ["estrelas"], "cantam": [MI],
     "callout": [call(0.2, "FOFOLUCOS!", "roxo"), call(1.4, "TCHAU!", "amarelo")],
     "atores": {c: a(x, ("wave", 0.0 + 0.1 * k), turn=tn_, y=y, depth=dp, z=zz) for k, (c, x, y, dp, zz, tn_) in
                enumerate(((TE, 400, 880, 0.62, 2, 0.3), (GO, 1000, 880, 0.62, 2, 0.15), (NH, 1600, 880, 0.62, 2, -0.15),
                           (ZU, 2200, 880, 0.62, 2, -0.3), (BI, 700, 975, 0.74, 3, 0.2), (MI, 1900, 975, 0.74, 3, -0.2)))}},
    {"seg": round(dfim - 3.0, 2), "cenario": BAN, "camera": busto(1300, 520), "flash": True, "fx": ["estrelas"],
     "callout": [call(0.2, "RAWR!", "vermelho")], "titulo": "o RAWR cheiroso da Mimi", "cantam": [MI],
     "objetos": banheira(round(dfim - 3.0, 2), respingo=0.3),
     "atores": {MI: mimi_na_banheira(("rawr", 0.1), expr="joy")}},
]


# ── vida no cenário: nuvens no céu, bolhas nos fundos gráficos ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    if cen in (VILA, CEU, PARQUE, CAMPO):
        x0 = (300, 1700, 900, 2100)[j % 4]
        ob.setdefault("nv", obj("nuvem", x0, 260, 0.32, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 280)}))
    elif cen.startswith(("mon_raios_", "mon_xadrez_", "mon_brilho_")):
        x0 = (300, 1650, 800, 1300)[j % 4]
        ob.setdefault("bo", obj("bolha", x0, 1000, 0.3, dd, z=0, fixo={"tam": 1.0}, lin={"y": (1000, 250), "balanco": (0.0, round(dd, 1))}))
    if not ob:
        sb.pop("objetos", None)


for chave, planos in R.partes.items():
    k_info = chave if chave in R.info else f"{chave}#1"
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(k_info, planos))):
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), j)

R.salvar("Roteiro do canal Fofolucos — 10 'Banho de Monstrinho!' (take inteiro, 2:39, F5, nota 4,9): a Mimi brinca na lama "
         "(poca com lama; pose `lama`), a turma tampa o nariz, banho no BANHEIRO novo (mon_banheiro) na BANHEIRA (prop "
         "`banheira`); refrão esfrega-esfrega (ação `esfregar`); ponte de comandos do banho (orelhinha, chifrinho, barriga, "
         "dedinhos, espuma, olho fechado, enxágua, `sacudir`); a virada: o pelo da Mimi ESTUFA (pose `estufa`) e ela vira uma "
         "nuvem rosa. Gerado por scripts/roteiros/fo10_banho_de_monstrinho.py.")

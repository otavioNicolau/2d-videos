"""Roteiro verso a verso do canal FOFOLUCOS — 11 "Dança da Múmia!" (take inteiro, 2:41, 136 BPM, Sol maior, estilo F5,
nota 4,6; 1ª música da série "DANÇA DO/DA ___") → canais/fofolucos/musicas/11_danca_da_mumia/roteiro.json.

FESTA À FANTASIA na Vila (mon_festa): o GOGO pega o ROLO DE PAPEL HIGIÊNICO (item novo `rolo_papel`) e se enrola todo —
canal novo `mumia` (faixas brancas de papel) — vira uma MÚMIA FOFA: "adivinha quem é?". Refrão = A DANÇA: estilo novo
`mumia` (braços esticados pra frente, perna dura, balança durinho) + RAWR; a turma dança junto. Ponte = comandos (estica os
bracinhos, anda devagar, perna dura; vira pra um lado, pro outro, treme… CONGELADO = estátua). 2º verso = a VIRADA: o papel
prende no chão, o Gogo dá um passo e RODA feito pião (dança `roda`), desenrola todinho (`mumia` 1→0) — nasce a "múmia de
rodar".
Bíblia: canais/fofolucos/BIBLIA_VISUAL.md — CABEÇA / BUSTO / CORPO, chifres/antenas no quadro, closes do Zuzu em BUSTO,
nunca monstrinho na frente da própria cor (Gogo verde fora do fundo verde), nunca "monstro".
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/fo11_danca_da_mumia.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, Roteiro, busto, cab, call, corpo  # noqa: E402

R = Roteiro("fofolucos/ep11-danca-da-mumia", "11_danca_da_mumia", "gogo")
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
FESTA, VILA, NOITE, QUARTO, PALCO, CEU, ESCOLA, JAN, BAN = "mon_festa", "mon_vila", "mon_noite", "mon_quarto", "mon_palco", "mon_abertura", "mon_escola", "mon_jantar", "mon_banheiro"
CHAO = 935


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




def mumia(v0, v1=None, t1=None):
    """a fantasia de papel: fixa em v0, ou indo de v0 a v1 até t1 (enrolando/desenrolando)."""
    if v1 is None:
        return {"pose": {"mumia": float(v0)}}
    return {"pose": {"mumia": float(v0)}, "keys": [{"t": 0.0, "pose": {"mumia": float(v0)}, "ease": "step"},
                                                   {"t": round(t1, 2), "pose": {"mumia": float(v1)}, "ease": "inout"}]}


def balao(i, x, d, y=520, depth=0.32):
    return {f"bal{i}_{int(x)}": obj("balao", x, y, depth, d, z=0, fixo={"cor": float(i % 5), "enche": 1.0}, lin={"balanco": (0.0, round(d, 1))})}


def dancam(quem, d, style="mumia", xs=(380, 960, 1540), turns=(0.2, 0.0, -0.2), **kw):
    return {c: g(x, ("dance", 0.05 * j, style), turn=tv) | kw for j, (c, x, tv) in enumerate(zip(quem, xs, turns))}


# ───────── intro ─────────
T = R.tempos("intro#1", [{"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 0.0}])
d = dur(T)
tr = em(T[1][0], T[1][2], "rawr", default=round(d[1] * 0.6, 2))
R.partes["intro#1"] = [
    {"linhas": 1, "cenario": NOITE, "camera": corpo(1300), "titulo": "a múmia fofa", "cantam": [GO],
     "callout": [call(0.3, "DANÇA DA MÚMIA!", "laranja")],
     "atores": {GO: a(1300, ("dance", 0.0, "mumia"), **mumia(1.0))}},
    {"linhas": 1, "cenario": NOITE, "camera": busto(1000), "cantam": [GO], "tremor": [round(tr, 2)],
     "callout": [call(0.2, "BRAÇO ESTICADO…", "amarelo"), call(round(tr, 2), "RAWR!", "vermelho")],
     "atores": {GO: a(1000, ("dance", 0.0, "mumia"), ("rawr", round(tr, 2)), **mumia(1.0))}},
    {"linhas": 1, "cenario": "mon_raios_laranja", "camera": GCAM, "flash": True, "fx": ["estrelas"], "cantam": [GO],
     "callout": [call(0.1, "FOFOLUCOS! RAWR!", "roxo")],
     "atores": {TE: g(210, ("rawr", 0.3), turn=0.2), GO: g(710, ("rawr", 0.38)), BI: g(1210, ("rawr", 0.46)),
                MI: g(1710, ("rawr", 0.54), turn=-0.2)}},
    {**banda(PALCO, max(0.6, d[3]), extra={GO: a(2300, ("dance", 0.0, "mumia"), turn=-0.3, **mumia(1.0))}), "titulo": "teclado, baixo e bateria"},
]


# ───────── 1º verso: a festa à fantasia e o rolo de papel ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [GO], "fx": ["confete"], "callout": [call(0.3, "FESTA À FANTASIA!", "rosa")],
     "objetos": {**balao(0, 700, d[0]), **balao(1, 1900, d[0])},
     "atores": {BI: a(800, ("dance", 0.0, "festa"), turn=0.3), MI: a(1800, ("dance", 0.1, "cabeca"), turn=-0.3)}},
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.2, "O GOGO QUIS BRINCAR!", "verde")],
     "objetos": {"esp": obj("espelho_reflexo", 1650, CHAO, 0.75, d[1], z=2, fixo={"quem": 2.0, "vira": -0.45, "brilho": 0.0},
                            pts={"brilho": [(0.5, 1.0)]})},
     "atores": {GO: a(1000, ("cheguei", 0.1), turn=0.4, expr="joy")}},
    {"linhas": 1, "cenario": BAN, "camera": busto(1150), "cantam": [GO], "callout": [call(0.2, "PAPEL HIGIÊNICO!", "azul")],
     "objetos": {"sb": obj("sabonete", 1500, CHAO - 380, 0.35, d[2], z=1, fixo={"bolhas": 1.0}, pts={"pulo": [(0.6, 1.0), (0.9, 0.0)]})},
     "atores": {GO: a(1150, ("take", 0.2), turn=0.2, expr="sly", segura="rolo_papel")}},
    {"linhas": 1, "cenario": BAN, "camera": corpo(1500), "cantam": [GO], "callout": [call(0.2, "COMEÇOU A ENROLAR!", "laranja")],
     "atores": {GO: a(1600, ("dance", 0.0, "roda"), segura="rolo_papel", **mumia(0.0, 0.4, d[3]))}},
    {"linhas": 1, "cenario": BAN, "camera": busto(1000), "cantam": [GO], "callout": [call(0.2, "BRAÇO E PERNA…", "roxo")],
     "atores": {GO: a(1000, ("dance", 0.0, "roda"), segura="rolo_papel", **mumia(0.4, 0.8, d[4]))}},
    {"linhas": 1, "cenario": BAN, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.2, "ATÉ O PÉ!", "amarelo")],
     "atores": {GO: a(1300, ("dance", 0.0, "roda"), **mumia(0.8, 1.0, d[5]))}},
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [GO], "fx": ["confete"], "callout": [call(0.2, "UMA MÚMIA FOFA!", "rosa")],
     "objetos": {"ab": obj("abobora", 2150, CHAO + 10, 0.5, d[6], z=2, fixo={"tom": 0.0})},
     "atores": {GO: anda(a(700, turn=0.4, **mumia(1.0)), 1300, d[6], como="walk"), NH: a(2000, ("jump", 0.5), turn=-0.35, expr="surprised")}},
    R.dividida({"cenario": FESTA, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [GO],
                "atores": {GO: a(1300, ("dance", 0.0, "mumia"), **mumia(1.0))}},
               {"cenario": FESTA, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {TE: a(1300, ("look_around", 0.1), turn=-0.3)}},
               linhas=1, layout="diagonal", callout=[call(0.2, "ADIVINHA QUEM É?", "verde")]),
]


# ───────── refrão: dança da múmia! braço esticado, pra frente! rawr! anda durinho, gente! ─────────
REF = {
    1: dict(cen=FESTA, quem=(GO, MI), trio=("mon_raios_azul", (TE, GO, NH)), close=(BI, FESTA)),
    2: dict(cen=NOITE, quem=(GO, BI), trio=("mon_xadrez_azul", (MI, ZU, NH)), close=(ZU, NOITE)),
    3: dict(cen=ESCOLA, quem=(NH, TE), trio=("mon_raios_vermelho", (GO, MI, BI)), close=(GO, ESCOLA)),
}


def refrao(n):
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 2}] * (linhas // 2))
    out = []
    cfg = REF[n]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tr = em(t0, versos, "rawr", default=round(dd * 0.5, 2))
        if i % 4 == 0:                                     # dois dançam a dança da múmia (um enrolado de papel)
            q1, q2 = cfg["quem"]
            out.append({"linhas": 2, "cenario": cfg["cen"], "camera": corpo(1300), "cantam": [q1], "fx": ["confete"],
                        "callout": [call(0.1, "DANÇA DA MÚMIA!", "laranja"), call(round(dd * 0.5, 2), "BRAÇO ESTICADO!", "amarelo")],
                        "atores": {q1: a(850, ("dance", 0.0, "mumia"), turn=0.3, **(mumia(1.0) if q1 == GO else {})),
                                   q2: a(1750, ("dance", 0.1, "mumia"), turn=-0.3)}})
        elif i % 4 == 1:                                   # "Rawr! Anda durinho, gente!" — anda durinho × close do RAWR
            q, _ = cfg["close"]
            out.append(R.dividida(
                {"cenario": cfg["cen"], "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [q],
                 "atores": {q: a(1300, ("dance", 0.0, "mumia"), ("rawr", round(tr, 2)), turn=0.3)}},
                {"cenario": cfg["cen"], "camera": {"x": 1300, "y": 600, "zoom": 1.3, "zoom_fim": 1.36},
                 "atores": {GO: anda(a(900, turn=0.4, **mumia(1.0)), 1700, dd, como="sneak")}},
                linhas=2, layout="diagonal",
                callout=[call(0.1, "DANÇA DA MÚMIA!", "laranja"), call(round(tr, 2), "ANDA DURINHO!", "verde")]))
        elif i % 4 == 2:                                   # a turma toda no fundo colorido
            cen, trio = cfg["trio"]
            out.append({"linhas": 2, "cenario": cen, "camera": GCAM, "flash": n == 1, "fx": ["estrelas"], "cantam": [trio[1]],
                        "callout": [call(0.1, "BRAÇO ESTICADO, PRA FRENTE!", "amarelo")],
                        "atores": dancam(trio, dd)})
        else:                                              # RAWR de pertinho (Zuzu em BUSTO)
            q, cen = cfg["close"]
            out.append({"linhas": 2, "cenario": cen, "camera": busto(1300), "cantam": [q], "fx": ["estrelas"],
                        "callout": [call(round(tr, 2), "RAWR! ANDA DURINHO!", "roxo")],
                        "atores": {q: a(1300, ("dance", 0.0, "mumia"), ("rawr", round(tr, 2)))}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 7.0}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [ZU], "callout": [call(0.2, "FOFOLUCOS! RAWR!", "laranja")],
     "atores": {ZU: a(700, ("cheguei", 0.0), ("rawr", 1.0), turn=0.3), GO: a(1900, ("rawr", 0.4), turn=-0.3, **mumia(1.0))}},
    R.dividida({"cenario": "mon_brilho_laranja", "camera": GCAM, "cantam": [TE], "atores": {TE: g(960, ("rawr", 0.1)) | {"depth": 1.3}}},
               {"cenario": "mon_raios_azul", "camera": GCAM, "atores": {NH: g(960, ("rawr", 0.25)) | {"depth": 1.3}}},
               linhas=1, layout="diagonal", callout=[call(0.1, "FOFOLUCOS!", "roxo")]),
    {**banda(PALCO, max(0.6, d[2]), extra={GO: a(2300, ("dance", 0.0, "mumia"), turn=-0.3, **mumia(1.0))}), "titulo": "teclado, baixo e bateria"},
    {"seg": max(0.6, d[3]), "cenario": JAN, "camera": corpo(1300), "fx": ["confete"], "titulo": "a mesa de doces da festa", "cantam": [GO],
     "objetos": {"mesa": obj("mesa", 1500, CHAO, 0.7, d[3], z=1, fixo={"tom": 2.0}),
                 "bdj": obj("bandeja_brigadeiro", 1500, CHAO - 240 * 0.7 * 1.45 + 4, 0.45, d[3], z=2, lin={"treme": (0.0, 3.0)})},
     "atores": {NH: a(900, ("eat", 0.3), ("fofinho", 1.6), turn=0.35, segura="brigadeiro")}},
]


# ───────── ponte: os comandos da dança da múmia ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4 + [{"linhas": 2}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}])
d = dur(T)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": busto(1300), "cantam": [GO], "callout": [call(0.1, "ESTICA OS DOIS BRACINHOS!", "amarelo")],
     "atores": {GO: a(1300, ("dance", 0.0, "mumia"), **mumia(1.0))}},
    {"linhas": 1, "cenario": VILA, "camera": corpo(1200, 1450), "cantam": [GO], "callout": [call(0.1, "ANDA BEM DEVAGAR!", "verde")],
     "atores": {MI: anda(a(800, turn=0.4), 1600, d[1], como="sneak")}},
    {"linhas": 1, "cenario": ESCOLA, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.1, "PERNA DURA, DURINHA!", "laranja")],
     "atores": {BI: a(900, ("espreguicar", 0.0), ("dance", 1.0, "mumia"), turn=0.3, **mumia(1.0)), NH: a(1750, ("dance", 0.1, "mumia"), turn=-0.3)}},
    R.dividida({"cenario": VILA, "camera": {"x": 1300, "y": 600, "zoom": 1.45, "zoom_fim": 1.52}, "cantam": [TE],
                "atores": {TE: a(1300, ("dance", 0.0, "mumia"), turn=0.3)}},
               {"cenario": QUARTO, "camera": {"x": 1300, "y": 600, "zoom": 1.45, "zoom_fim": 1.52},
                "atores": {ZU: a(1300, ("dance", 0.0, "mumia"), turn=-0.3)}},
               linhas=1, layout="vertical", callout=[call(0.1, "SEM O JOELHO DOBRAR!", "roxo")]),
    {"linhas": 2, "cenario": FESTA, "camera": corpo(1300), "cantam": [GO], "fx": ["confete"],
     "callout": [call(0.1, "E MAIS!", "verde"), call(round(d[4] * 0.45, 2), "VIRA PRA UM LADO!", "azul")],
     "atores": {GO: a(1000, ("dance", 0.0, "mumia"), ("dance", round(d[4] * 0.45, 2), "twist"), turn=0.4, **mumia(1.0)),
                MI: a(1700, ("dance", 0.0, "mumia"), ("dance", round(d[4] * 0.5, 2), "twist"), turn=-0.4)}},
    {"linhas": 1, "cenario": "mon_raios_roxo", "camera": GCAM, "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.1, "VIRA PRO OUTRO LADO!", "amarelo")],
     "atores": {GO: g(960, ("dance", 0.0, "twist")) | {"depth": 1.15, "pose": {"mumia": 1.0}}}},
    {"linhas": 1, "cenario": NOITE, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.1, "TREME, TREME, TREME…", "rosa")],
     "objetos": {"lant": obj("lanterna", 1300, CHAO - 10, 0.45, d[6], z=4, fixo={"liga": 1.0, "dir": -0.2})},
     "atores": {NH: a(900, ("shock_reaction", 0.1), turn=0.3), TE: a(1750, ("cosquinha", 0.15), turn=-0.3)}},
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [GO], "flash": True, "fx": ["estrelas"],
     "callout": [call(0.2, "CONGELADO!", "azul")],
     "atores": {GO: a(800, ("estatua", 0.1), turn=0.3, **mumia(1.0)), BI: a(1300, ("estatua", 0.15)), ZU: a(1850, ("estatua", 0.2), turn=-0.3)}},
]


# ───────── 2º verso: a VIRADA — o papel prende… e o Gogo RODA feito pião ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.2, "MAS O PAPEL DA MÚMIA…", "roxo")],
     "atores": {GO: a(1300, ("dance", 0.0, "mumia"), **mumia(1.0))}},
    {"linhas": 1, "cenario": FESTA, "camera": {"x": 1600, "y": 760, "zoom": 1.9, "zoom_fim": 2.0}, "cantam": [GO],
     "callout": [call(0.2, "FICOU PRESO NO CHÃO!", "laranja")],
     "atores": {GO: a(1600, ("take", 0.3), **mumia(1.0))}},
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.2, "DEU UM PASSO…", "amarelo")],
     "atores": {GO: anda(a(700, turn=0.4, **mumia(1.0)), 1000, d[2], como="sneak")}},
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [GO], "flash": True, "fx": ["estrelas"],
     "callout": [call(0.2, "RODOU FEITO PIÃO!", "verde")],
     "atores": {GO: a(1300, ("dance", 0.0, "roda"), **mumia(1.0, 0.7, d[3])), MI: a(2000, ("jump", 0.3), turn=-0.35, expr="surprised")}},
    {"linhas": 1, "cenario": FESTA, "camera": busto(1000), "cantam": [GO], "callout": [call(0.2, "DESENROLOU TODINHO!", "rosa")],
     "atores": {GO: a(1000, ("dance", 0.0, "roda"), **mumia(0.7, 0.2, d[4]))}},
    {"linhas": 1, "cenario": "mon_parque", "camera": corpo(1300), "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.2, "GIRANDO SEM PARAR!", "roxo")],
     "atores": {GO: a(1000, ("dance", 0.0, "roda"), turn=0.3, **mumia(0.2, 0.0, d[5])), ZU: a(1750, ("slip", 0.4), turn=-0.3)}},
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [GO], "fx": ["confete"], "callout": [call(0.2, "DANÇA NOVA!", "laranja")],
     "atores": {GO: a(800, ("dance", 0.0, "roda"), turn=0.3), MI: a(1800, ("dance", 0.1, "roda"), turn=-0.3)}},
    R.dividida({"cenario": FESTA, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [GO],
                "atores": {GO: a(1300, ("laugh", 0.1), expr="joy")}},
               {"cenario": VILA, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {BI: a(1100, ("dance", 0.0, "roda"), turn=0.3), NH: a(1550, ("dance", 0.1, "roda"), turn=-0.3)}},
               linhas=1, layout="diagonal", callout=[call(0.2, "A MÚMIA DE RODAR!", "verde")]),
]


# ───────── intervalo 2 (só instrumental): a festa das múmias ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
d1 = round(D2 / 2, 2)
R.partes["intervalo#2"] = [
    {**banda(PALCO, d1, extra={GO: a(2300, ("dance", 0.0, "roda"), turn=-0.3)}), "titulo": "teclado, baixo e bateria"},
    {"seg": round(D2 - d1, 2), "cenario": FESTA, "camera": corpo(1300), "fx": ["confete"], "titulo": "a festa das múmias", "cantam": [GO],
     "objetos": {**balao(2, 600, D2 - d1), **balao(3, 2000, D2 - d1)},
     "atores": {BI: a(600, ("dance", 0.0, "mumia"), turn=0.3, **mumia(1.0)), GO: a(1300, ("dance", 0.1, "roda")),
                ZU: a(2000, ("dance", 0.05, "mumia"), turn=-0.3)}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4 + [{"seg": 0.0}])
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": FESTA, "camera": cab(1300), "cantam": [GO], "callout": [call(0.2, "E VOCÊ? DANÇA DE MÚMIA?", "roxo")],
     "atores": {GO: a(1300, ("apontar_camera", 0.1), expr="joy")}},
    {"linhas": 1, "cenario": "mon_brilho_rosa", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"], "cantam": [NH],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {NH: g(640, ("bacana", 0.2), turn=0.2) | {"depth": 1.0}}},
    {"linhas": 1, "cenario": VILA, "camera": busto(1300), "callout": [call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")], "cantam": [BI],
     "atores": {BI: a(850, ("point", 0.1), turn=0.3), MI: a(1750, ("wave", 0.2), turn=-0.25)}},
    {"linhas": 1, "cenario": "mon_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [GO],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {GO: g(560, ("point", 0.2), ("rawr", max(0.6, round(d[3] - 1.4, 2))), turn=0.2) | {"depth": 1.0}}},
    {"seg": max(0.6, d[4]), "cenario": NOITE, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "a turma dança a dança da múmia", "cantam": [GO],
     "objetos": {"ab": obj("abobora", 1300, CHAO + 10, 0.45, d[4], z=2, fixo={"tom": 1.0})},
     "atores": {TE: a(650, ("dance", 0.0, "mumia"), turn=0.3), GO: a(1950, ("dance", 0.1, "mumia"), turn=-0.3, **mumia(1.0))}},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": 3.0, "cenario": CEU, "camera": corpo(1300), "fx": ["estrelas"], "cantam": [GO],
     "callout": [call(0.2, "FOFOLUCOS!", "roxo"), call(1.4, "TCHAU!", "amarelo")],
     "atores": {c: a(x, ("wave", 0.0 + 0.1 * k), turn=tn_, y=y, depth=dp, z=zz) for k, (c, x, y, dp, zz, tn_) in
                enumerate(((TE, 400, 880, 0.62, 2, 0.3), (MI, 1000, 880, 0.62, 2, 0.15), (NH, 1600, 880, 0.62, 2, -0.15),
                           (ZU, 2200, 880, 0.62, 2, -0.3), (BI, 700, 975, 0.74, 3, 0.2), (GO, 1900, 975, 0.74, 3, -0.2)))}},
    {"seg": round(dfim - 3.0, 2), "cenario": FESTA, "camera": busto(1300), "flash": True, "fx": ["estrelas"],
     "callout": [call(0.2, "RAWR!", "vermelho")], "titulo": "o RAWR da múmia", "cantam": [GO],
     "atores": {GO: a(1300, ("rawr", 0.1), expr="joy", **mumia(1.0))}},
]


# ── vida no cenário: nuvens no céu, bolhas nos fundos gráficos, balões na festa ──
def _ambiente(sb, dd, j):
    """vida no cenário: DOIS objetos que se mexem por plano (o placar pede objetos animados), sem cobrir ninguém."""
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    lado = (2150, 450)[j % 2]
    if cen in (VILA, CEU, "mon_parque"):
        for i, x0 in enumerate(((300, 1700, 900, 2100)[j % 4], (1500, 600, 2000, 1100)[j % 4])):
            ob.setdefault(f"nv{i}", obj("nuvem", x0, 230 + 50 * i, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 240)}))
    elif cen == NOITE:
        if "ab" not in ob and "lant" not in ob:
            ob["ab"] = obj("abobora", lado, CHAO + 10, 0.42, dd, z=1, fixo={"tom": float(j % 3)})
        ob.setdefault("lua", obj("lua", (600, 2000)[j % 2], 300, 0.3, dd, z=0, pts={"lid": [(round(dd * 0.6, 2), 1.0)]}))
    elif cen == FESTA and not sb.get("tela_dividida"):
        if not any(k.startswith("bal") for k in ob):
            ob.update(balao(j % 5, lado, dd))
        ob.update(balao((j + 2) % 5, 4300 - lado - 2000, dd, y=470, depth=0.28))
    elif cen == BAN and not sb.get("tela_dividida"):                # só no banheiro: bolhinhas de sabão
        for i in range(2):
            x0 = (400, 2200)[(i + j) % 2]
            ob.setdefault(f"bo{i}", obj("bolha", x0, 1000, 0.28, dd, z=0, fixo={"tam": 1.0}, lin={"y": (1000, 260), "balanco": (0.0, round(dd, 1))}))
    elif cen in (QUARTO, ESCOLA, JAN) and not sb.get("tela_dividida"):   # festa da múmia: balões nos cantos (28/11, sem bolha)
        for i in range(2):
            x0 = (330, 2270)[(i + j) % 2]
            ob.setdefault(f"bal{i}_{x0}", obj("balao", x0, 470 + 40 * i, 0.28, dd, z=0, fixo={"cor": float((j + 2 * i) % 5), "enche": 1.0},
                                              lin={"balanco": (0.0, round(dd, 1))}))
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

R.salvar("Roteiro do canal Fofolucos — 11 'Dança da Múmia!' (take inteiro, 2:41, F5, nota 4,6; 1ª da série Dança do/da): festa à "
         "fantasia (mon_festa); o Gogo se enrola de papel (item `rolo_papel`, pose `mumia`) e vira múmia fofa; refrão = a dança "
         "(estilo novo `mumia`: braço esticado, perna dura, RAWR); ponte de comandos e CONGELADO; a virada: o papel prende, ele roda "
         "feito pião (`roda`) e desenrola — a múmia de rodar. Gerado por scripts/roteiros/fo11_danca_da_mumia.py.")

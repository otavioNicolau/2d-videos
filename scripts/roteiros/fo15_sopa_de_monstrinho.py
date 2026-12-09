"""Roteiro verso a verso do canal FOFOLUCOS — 15 "Sopa de Monstrinho!" (take inteiro, 2:58, 136 BPM, batida nova de
suingueira, nota 4,8; COMIDA ENGRAÇADA — alterna com as "Dança do/da") → canais/fofolucos/musicas/15_sopa_de_monstrinho/roteiro.json.

O NHOQUE vira COZINHEIRO (canal novo `cozinheiro` do monstrinho: chapéu e avental) e faz a SOPA DE MONSTRINHO no CALDEIRÃO
(prop novo `caldeirao`: sopa verde borbulhando, fumacinha, minhoca de gelatina, olho de bala, colher de pau mexendo,
`cheio` que acaba) com MINHOCA DE GELATINA e OLHO DE BALA (itens novos `minhoca_gelatina`, `olho_bala`), tudo de
mentirinha. Refrão = o passo: estilo novo `mexe_caldeirao` (as mãos juntas rodando na frente da barriga) + "RAWR! uma
colher na mão!" (a colher pra cima). Ponte = comandos (mexe pra direita, pro outro lado, sopra que tá quente, prova um
bocado). 2º verso = a VIRADA: o ZUZU faz careta ("minhoca eu não vou comer!"), o Nhoque conta que é gelatina, o Zuzu
prova, gosta, pede mais e mais… e lambe até o fundo do caldeirão (`cheio` 0). O take: o Suno emendou bordão e ponte sem o
intervalo e cantou o "Fofolucos! Tchau! Rawr!" duas vezes (análise corrigida à mão nos tempos da voz, 07/12).
Bíblia: canais/fofolucos/BIBLIA_VISUAL.md — CABEÇA / BUSTO / CORPO, nunca monstrinho na frente da própria cor, nunca
"monstro". Objetos animados por plano: alvo fixo 1,8–3,0.
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/fo15_sopa_de_monstrinho.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, Roteiro, busto, cab, call, corpo  # noqa: E402

R = Roteiro("fofolucos/ep15-sopa-de-monstrinho", "15_sopa_de_monstrinho", "nhoque")
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
COZ, JAN, FESTA, VILA, ESCOLA, PARQUE, QUARTO, BAN, CAMPO, NOITE, PALCO, CEU, SOMB, GOL = (
    "mon_cozinha", "mon_jantar", "mon_festa", "mon_vila", "mon_escola", "mon_parque", "mon_quarto", "mon_banheiro",
    "mon_campinho", "mon_noite", "mon_palco", "mon_abertura", "mon_sombras", "mon_campinho_gol")
CHAO = 935
CHEF = {"pose": {"cozinheiro": 1.0}}
MAO = {"segura": "colher"}


def dur(T):
    return [round(t1 - t0, 2) for t0, t1, _ in T]


def a(x, *acoes, turn=0.0, **kw):
    out = []
    for ac in acoes:
        do, t = ac[0], (ac[1] if len(ac) > 1 else 0.0)
        d = {"t": t, "do": do, "dur": "resto"}
        if do == "dance":
            d["style"] = ac[2] if len(ac) > 2 else "festa"
        elif do == "derreter":
            d["parte"] = ac[2] if len(ac) > 2 else "bracinho"
        elif do == "tocar":
            d["parte"] = ac[2] if len(ac) > 2 else "joelho"
        elif do == "esfregar":
            d["onde"] = ac[2] if len(ac) > 2 else "barriga"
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



def banda(cen, d, extra=None, obj_extra=None):
    p = R.banda(cen, d, teclado=True, sax=ZU, bateria=BI, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04}, extra=extra)
    p["cantam"] = [ZU]
    if obj_extra:
        p["objetos"].update(obj_extra)
    return p


def dancam(quem, d, style="mexe_caldeirao", xs=(380, 960, 1540), turns=(0.2, 0.0, -0.2), **kw):
    return {c: g(x, ("dance", 0.05 * j, style), turn=tv) | kw for j, (c, x, tv) in enumerate(zip(quem, xs, turns))}





def caldeirao(d, x=1500, depth=0.62, mexe=True, cheio=1.0, ate=None, respinga=None, minhoca=1.0, olho=1.0, key="cd", z=2):
    """o CALDEIRÃO: borbulha e solta fumaça sempre; `mexe` = a colher rodando; `ate` = o nível da sopa vai a 0 até lá."""
    d = max(0.6, d)
    lin = {"borbulha": (0.0, round(d * 1.5, 2)), "fumaca": (0.0, round(d * 0.8, 2))}
    if mexe:
        lin["mexe"] = (0.05, round(d * 1.1, 2))
    pts = {}
    if ate is not None:
        pts["cheio"] = [(round(ate, 2), 0.0)]
    if respinga is not None:
        pts["respinga"] = [(round(respinga, 2), 1.0), (round(respinga + 0.5, 2), 0.0)]
    return {key: obj("caldeirao", x, CHAO + 10, depth, d, z=z, fixo={"cheio": cheio, "minhoca": minhoca, "olho": olho,
                                                                       "respinga": 0.0, "mexe": 0.0}, lin=lin, pts=pts or None)}


def chef(x, *acoes, **kw):
    """o NHOQUE cozinheiro (chapéu e avental), com a colher de pau."""
    return a(x, *acoes, **CHEF, segura=kw.pop("segura", "colher"), **kw)


def mexem(quem, d, xs=(380, 960, 1540), turns=(0.2, 0.0, -0.2)):
    return {c: g(x, ("dance", 0.05 * j, "mexe_caldeirao"), turn=tv, segura="colher") | (CHEF if c == NH else {})
            for j, (c, x, tv) in enumerate(zip(quem, xs, turns))}


# ───────── intro: que cheiro é esse? ─────────
T = R.tempos("intro#1", [{"seg": 4.8}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 3.0}, {"seg": 0.0}])
d0 = dur(T)[0]
d = dur(T)[1:]
R.partes["intro#1"] = [
    {"seg": 4.8, "cenario": COZ, "camera": {"x": 1300, "y": 600, "zoom": 1.0, "zoom_fim": 1.25}, "titulo": "a cozinha vazia: o caldeirão borbulha sozinho",
     "cantam": [NH], "objetos": caldeirao(d0, x=1300, key="cd0")},
    {"linhas": 1, "cenario": VILA, "camera": corpo(1300), "titulo": "que cheiro é esse", "cantam": [GO],
     "callout": [call(0.3, "QUE CHEIRO É ESSE?", "verde"), call(round(d[0] * 0.65, 2), "RAWR!", "vermelho")],
     "atores": {GO: a(900, ("look_around", 0.2), ("rawr", round(d[0] * 0.6, 2)), turn=0.3),
                MI: a(1750, ("tampar_nariz", 0.3), turn=-0.3)}},
    {"linhas": 1, "cenario": COZ, "camera": {"x": 1500, "y": 640, "zoom": 1.5, "zoom_fim": 1.62}, "cantam": [NH], "fx": ["estrelas"],
     "callout": [call(0.2, "SOPA DE MONSTRINHO!", "laranja")],
     "objetos": caldeirao(d[1], x=1500, depth=0.7)},
    {"linhas": 1, "cenario": "mon_xadrez_verde", "camera": GCAM, "flash": True, "fx": ["estrelas"], "cantam": [GO],
     "callout": [call(0.1, "FOFOLUCOS! RAWR!", "roxo")],
     "atores": {TE: g(210, ("rawr", 0.3), turn=0.2), NH: g(710, ("rawr", 0.38)) | CHEF, BI: g(1210, ("rawr", 0.46)),
                ZU: g(1710, ("rawr", 0.54), turn=-0.2)}},
    {**banda(PALCO, max(0.6, d[3])), "titulo": "a banda da cozinha"},
    {"seg": max(0.6, d[4]), "cenario": VILA, "camera": corpo(1300, 1450), "titulo": "a turma vai atrás do cheiro", "cantam": [GO],
     "atores": {TE: anda(a(700, turn=0.4, expr="joy"), 1200, d[4], como="walk"),
                ZU: anda(a(1300, turn=0.4, expr="joy"), 1850, d[4], como="walk", t0=0.2)}},
]


# ───────── 1º verso: o Nhoque cozinheiro ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": COZ, "camera": busto(1300), "cantam": [NH], "fx": ["estrelas"], "flash": True,
     "callout": [call(0.3, "O NHOQUE VIROU COZINHEIRO!", "laranja")],
     "atores": {NH: a(1300, ("cheguei", 0.2), **CHEF)}},
    R.dividida({"cenario": COZ, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [NH],
                "atores": {NH: a(1300, ("bacana", 0.2), **CHEF)}},
               {"cenario": QUARTO, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "atores": {BI: a(1300, ("pensar", 0.2), ("laugh", round(d[1] * 0.6, 2)), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.3, "COM CHAPÉU E AVENTAL!", "rosa")]),
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "cantam": [NH], "callout": [call(0.3, "O CALDEIRÃO GIGANTE!", "roxo")],
     "objetos": caldeirao(d[2], x=1650, mexe=False, cheio=0.0, minhoca=0.0, olho=0.0),
     "atores": {NH: anda(chef(700, turn=0.4), 1150, d[2], como="walk")}},
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "cantam": [NH], "callout": [call(0.3, "VOU FAZER SOPA ESPECIAL!", "verde")],
     "objetos": caldeirao(d[3], x=1650, minhoca=0.0, olho=0.0),
     "atores": {NH: chef(1050, ("dance", 0.0, "mexe_caldeirao"), turn=0.35)}},
    {"linhas": 1, "cenario": COZ, "camera": {"x": 1600, "y": 620, "zoom": 1.5, "zoom_fim": 1.6}, "cantam": [NH],
     "callout": [call(0.3, "MINHOCA DE GELATINA!", "verde")],
     "objetos": caldeirao(d[4], x=1400, mexe=False, olho=0.0, respinga=round(d[4] * 0.5, 2)),
     "atores": {NH: chef(1850, ("take", 0.3), turn=-0.35, segura="minhoca_gelatina")}},
    {"linhas": 1, "cenario": COZ, "camera": {"x": 1550, "y": 620, "zoom": 1.5, "zoom_fim": 1.6}, "cantam": [NH],
     "callout": [call(0.3, "OLHO DE BALA, DE MENTIRINHA!", "azul")],
     "objetos": caldeirao(d[5], x=1650, mexe=False, respinga=round(d[5] * 0.5, 2)),
     "atores": {NH: chef(1250, ("fofinho", 0.3), turn=0.35, segura="olho_bala")}},
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "cantam": [NH], "fx": ["estrelas"],
     "callout": [call(0.3, "MEXEU, MEXEU…", "laranja")],
     "objetos": caldeirao(d[6], x=1150),
     "atores": {NH: chef(600, ("dance", 0.0, "mexe_caldeirao"), turn=0.35), GO: a(1900, ("tampar_nariz", 0.3), turn=-0.35)}},
    R.dividida({"cenario": COZ, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [NH],
                "atores": {NH: a(1300, ("point", 0.2), **CHEF)}},
               {"cenario": ESCOLA, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {TE: a(1150, ("jump", 0.3, 100), turn=0.3), MI: a(1500, ("wave", 0.2), turn=-0.3)}},
               linhas=1, layout="diagonal", callout=[call(0.2, "QUEM QUER PROVAR?", "rosa")]),
]


# ───────── refrão: sopa de monstrinho! mexe, mexe o caldeirão! rawr! uma colher na mão! ─────────
REF = {
    1: dict(cens=(COZ, COZ, "mon_xadrez_laranja", COZ, JAN, BAN, FESTA, COZ), quem=(NH, TE), trio=(MI, GO, BI), close=NH),
    2: dict(cens=(JAN, PARQUE, "mon_raios_verde", JAN, CAMPO, ESCOLA, VILA, JAN), quem=(ZU, NH), trio=(TE, ZU, MI), close=ZU),
    3: dict(cens=(FESTA, NOITE, "mon_brilho_rosa", FESTA, GOL, SOMB, CEU, COZ), quem=(GO, MI), trio=(NH, BI, ZU), close=GO),
}
XS = ((800, 1800), (650, 1550), (1000, 2000), (700, 1700))


def refrao(n):
    """1 plano por frase: a dupla mexe o caldeirão · mexe de pertinho (tela dividida) · a turma · RAWR e a colher na mão."""
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 1}] * linhas)
    out = []
    cfg = REF[n]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        cen = cfg["cens"][i % len(cfg["cens"])]
        volta = i // 4
        tr = em(t0, versos, "rawr", "colher", default=0.2)
        quem = cfg["quem"] if volta == 0 else cfg["quem"][::-1]
        if i % 4 == 0:                                     # "Sopa de monstrinho!" — dois mexem o caldeirão
            x1, x2 = XS[(n + volta) % 4]
            out.append({"linhas": 1, "cenario": cen, "camera": corpo(1300), "cantam": [quem[0]], "fx": ["estrelas"],
                        "callout": [call(0.1, "SOPA DE MONSTRINHO!", "laranja")],
                        "objetos": caldeirao(dd, x=1300, depth=0.5, key=f"cr{n}{i}"),
                        "atores": {c: a(x, ("dance", 0.05 * j, "mexe_caldeirao"), turn=(0.3, -0.3)[j], segura="colher")
                                   | (CHEF if c == NH else {}) for j, (c, x) in enumerate(zip(quem, (x1, x2)))}})
        elif i % 4 == 1:                                   # "Mexe, mexe o caldeirão!"
            q = cfg["close"] if volta == 0 else quem[1]
            cal = [call(0.1, "MEXE, MEXE O CALDEIRÃO!", "verde")]
            if volta == 0:
                out.append(R.dividida(
                    {"cenario": cen, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [q],
                     "atores": {q: a(1300, ("dance", 0.0, "mexe_caldeirao"), turn=0.3, segura="colher") | (CHEF if q == NH else {})}},
                    {"cenario": COZ, "camera": {"x": 1300, "y": 640, "zoom": 1.45, "zoom_fim": 1.55},
                     "objetos": caldeirao(dd, x=1300, depth=0.75, key=f"cd{n}")},
                    linhas=1, layout="diagonal", callout=cal))
            else:
                out.append({"linhas": 1, "cenario": cen, "camera": busto(1300), "cantam": [q], "callout": cal,
                            "atores": {q: a(1300, ("dance", 0.0, "mexe_caldeirao"), segura="colher") | (CHEF if q == NH else {})}})
        elif i % 4 == 2:                                   # "Sopa de monstrinho!" — a turma
            trio = cfg["trio"] if volta == 0 else cfg["trio"][::-1]
            if cen.startswith(("mon_raios_", "mon_xadrez_", "mon_brilho_")):
                out.append({"linhas": 1, "cenario": cen, "camera": GCAM, "flash": n == 1, "fx": ["estrelas"], "cantam": [trio[1]],
                            "callout": [call(0.1, "SOPA DE MONSTRINHO!", "laranja")], "atores": mexem(trio, dd)})
            else:
                out.append({"linhas": 1, "cenario": cen, "camera": corpo(1300), "fx": ["estrelas"], "cantam": [trio[1]],
                            "callout": [call(0.1, "SOPA DE MONSTRINHO!", "laranja")],
                            "objetos": {**caldeirao(dd, x=1300, depth=0.45, key=f"ct{n}{i}", z=1),
                                        **({f"gm{n}{i}": obj("gosma", 1700, CHAO + 20, 0.5, dd, z=2, fixo={"sorri": 1.0, "lado": -1.0},
                                                               pts={"pulo": [(0.3, 1.0), (0.6, 0.0)]})} if n == 3 else {})},
                            "atores": {c: a(x, ("dance", 0.05 * j, "festa"), turn=tv, y=1000, depth=0.8)
                                       for j, (c, x, tv) in enumerate(zip(trio, (650, 1950, 1300), (0.3, -0.3, 0.0)))
                                       if j < 2}})
        else:                                              # "Rawr! Uma colher na mão!"
            q = quem[0] if volta == 0 else cfg["close"]
            out.append({"linhas": 1, "cenario": cen, "camera": busto(1300) if volta else corpo(1300), "cantam": [q], "fx": ["estrelas"],
                        "tremor": [round(tr, 2)], "callout": [call(round(tr, 2), "RAWR! UMA COLHER NA MÃO!", "roxo")],
                        "atores": {q: a(1300, ("rawr", round(tr, 2)), ("cheguei", round(tr + 0.8, 2)), segura="colher")
                                   | (CHEF if q == NH else {})}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão (o Suno emendou na ponte, sem o intervalo) ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": FESTA, "camera": busto(1300), "cantam": [ZU], "callout": [call(0.1, "FOFOLUCOS! RAWR!", "laranja")],
     "atores": {ZU: a(1050, ("rawr", 0.2), turn=0.3), NH: a(1750, ("dance", 0.0, "mexe_caldeirao"), turn=-0.3, segura="colher", **CHEF)}},
    R.dividida({"cenario": "mon_brilho_azul", "camera": GCAM, "cantam": [TE], "atores": {TE: g(960, ("rawr", 0.1)) | {"depth": 1.3}}},
               {"cenario": COZ, "camera": {"x": 1300, "y": 640, "zoom": 1.45, "zoom_fim": 1.55},
                "objetos": caldeirao(d[1], x=1300, depth=0.75, respinga=0.4, key="cdb")},
               linhas=1, layout="diagonal", callout=[call(0.1, "FOFOLUCOS!", "roxo")]),
]


# ───────── ponte: os comandos ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "cantam": [NH], "callout": [call(0.1, "MEXE PRA DIREITA!", "verde")],
     "objetos": caldeirao(d[0], x=1600, key="cp1"),
     "atores": {BI: a(1050, ("dance", 0.0, "mexe_caldeirao"), turn=0.35, segura="colher")}},
    {"linhas": 1, "cenario": PARQUE, "camera": corpo(1300), "cantam": [NH], "callout": [call(0.1, "MEXE PRO OUTRO LADO!", "rosa")],
     "atores": {MI: a(1300, ("bounce", 0.1), ("dance", round(d[1] * 0.5, 2), "balanco"), segura="colher")}},
    {"linhas": 1, "cenario": COZ, "camera": busto(1300), "cantam": [NH], "fx": ["estrelas"],
     "callout": [call(0.1, "SOPRA, QUE TÁ QUENTE…", "laranja")],
     "atores": {GO: a(1300, ("bafo", 0.2), segura="colher")}},
    {"linhas": 1, "cenario": JAN, "camera": corpo(1300), "cantam": [NH], "flash": True,
     "callout": [call(0.1, "E PROVA UM BOCADO!", "verde")],
     "atores": {TE: a(1300, ("eat", 0.1), ("laugh", round(d[3] * 0.6, 2)), segura="colher")}},
]


# ───────── 2º verso: a VIRADA — o Zuzu e a minhoca ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": JAN, "camera": busto(1300), "cantam": [ZU], "callout": [call(0.3, "MAS O ZUZU FEZ CARETA…", "laranja")],
     "atores": {ZU: a(1300, ("careta", 0.2))}},
    {"linhas": 1, "cenario": JAN, "camera": corpo(1300), "cantam": [ZU], "callout": [call(0.3, "MINHOCA EU NÃO VOU COMER!", "vermelho")],
     "objetos": {"mesa": obj("mesa", 1600, CHAO, 0.7, d[1], z=1, fixo={"tom": 2.0})},
     "atores": {ZU: anda(a(1300, turn=-0.4, expr="scared"), 800, d[1], como="sneak")}},
    R.dividida({"cenario": COZ, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [NH],
                "atores": {NH: a(1300, ("laugh", 0.2), **CHEF)}},
               {"cenario": JAN, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {ZU: a(1300, ("tampar_nariz", 0.2))}},
               linhas=1, layout="vertical", callout=[call(0.3, "O NHOQUE RIU E CONTOU…", "roxo")]),
    {"linhas": 1, "cenario": JAN, "camera": corpo(1300), "cantam": [NH], "fx": ["estrelas"],
     "callout": [call(0.3, "É DE GELATINA!", "verde")],
     "objetos": {"mesa": obj("mesa", 1650, CHAO, 0.7, d[3], z=1, fixo={"tom": 2.0}),
                 "gel": obj("gelatina", 1650, CHAO - 240 * 0.7 * 1.45 + 4, 0.45, d[3], z=2, lin={"treme": (0.0, round(d[3] * 2, 1))})},
     "atores": {NH: chef(1000, ("point", 0.2), turn=0.35, segura="minhoca_gelatina")}},
    {"linhas": 1, "cenario": JAN, "camera": busto(1300), "cantam": [ZU], "fx": ["coracoes"],
     "callout": [call(0.3, "O ZUZU PROVOU… GOSTOU!", "rosa")],
     "atores": {ZU: a(1300, ("eat", 0.1), ("fofinho", round(d[4] * 0.55, 2)), segura="minhoca_gelatina")}},
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "cantam": [ZU], "callout": [call(0.3, "MAIS E MAIS DE MONTÃO!", "laranja")],
     "objetos": caldeirao(d[5], x=1700, key="cv1"),
     "atores": {ZU: a(1150, ("cheguei", 0.2), turn=0.35, segura="colher"), NH: a(500, ("laugh", 0.3), turn=0.3, **CHEF)}},
    {"linhas": 1, "cenario": COZ, "camera": {"x": 1450, "y": 640, "zoom": 1.5, "zoom_fim": 1.62}, "cantam": [ZU],
     "callout": [call(0.3, "E NO FIM LAMBEU ATÉ…", "roxo")],
     "objetos": caldeirao(d[6], x=1500, mexe=False, ate=round(d[6] * 0.8, 2), key="cv2"),
     "atores": {ZU: a(1150, ("eat", 0.1), turn=0.3)}},
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "cantam": [ZU], "fx": ["estrelas"], "tremor": [0.4],
     "callout": [call(0.3, "O FUNDO DO CALDEIRÃO!", "verde")],
     "objetos": caldeirao(d[7], x=1650, mexe=False, cheio=0.0, minhoca=0.0, olho=0.0, key="cv3"),
     "atores": {ZU: a(1100, ("tocar", 0.2, "barriga"), turn=0.3, expr="joy"), NH: a(500, ("shock_reaction", 0.3), turn=0.3, **CHEF)}},
]


# ───────── intervalo 2 (instrumental): lavando o caldeirão ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
d1 = round(D2 * 0.5, 2)
R.partes["intervalo#2"] = [
    {"seg": d1, "cenario": BAN, "camera": corpo(1300), "fx": ["coracoes"], "titulo": "o Zuzu lava o caldeirão", "cantam": [ZU],
     "objetos": {**caldeirao(d1, x=1650, mexe=False, cheio=0.0, minhoca=0.0, olho=0.0, key="cbn"),
                 "sb": obj("sabonete", 1250, CHAO - 10, 0.4, d1, z=3, fixo={"bolhas": 1.0})},
     "atores": {ZU: a(1050, ("esfregar", 0.2, "barriga"), turn=0.35, expr="joy")}},
    {"seg": round(D2 - d1, 2), "cenario": "mon_natal", "camera": corpo(1300), "fx": ["estrelas"], "titulo": "a ceia da turma de colher na mão",
     "cantam": [GO], "objetos": {"arv": obj("arvore_natal", 2050, CHAO + 10, 0.75, round(D2 - d1, 2), z=1,
                                            fixo={"luzes": 1.0, "bolinhas": 1.0, "estrela": 0.0}, lin={"pisca": (0.0, 6.0)})},
     "atores": {GO: a(750, ("dance", 0.0, "mexe_caldeirao"), turn=0.3, segura="colher"),
                MI: a(1350, ("dance", 0.1, "mexe_caldeirao"), turn=-0.2, segura="colher")}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": COZ, "camera": cab(1300), "cantam": [NH], "callout": [call(0.2, "E VOCÊ? MEXE O CALDEIRÃO?", "roxo")],
     "atores": {NH: a(1300, ("apontar_camera", 0.1), expr="joy", **CHEF)}},
    {"linhas": 1, "cenario": "mon_brilho_azul", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"], "cantam": [NH],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {ZU: g(640, ("bacana", 0.2), turn=0.2) | {"depth": 1.0}}},
    R.dividida({"cenario": VILA, "camera": {"x": 1300, "y": 600, "zoom": 1.35, "zoom_fim": 1.42}, "cantam": [TE],
                "atores": {TE: a(1300, ("point", 0.1), turn=0.2)}},
               {"cenario": COZ, "camera": {"x": 1300, "y": 600, "zoom": 1.35, "zoom_fim": 1.42},
                "atores": {MI: a(1300, ("wave", 0.2), turn=-0.2)}},
               linhas=1, layout="vertical", callout=[call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")]),
    {"linhas": 1, "cenario": "mon_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [NH],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {NH: g(560, ("point", 0.2), ("rawr", max(0.6, round(d[3] - 1.4, 2))), turn=0.2, **CHEF) | {"depth": 1.0}}},
]
T = R.tempos("final#2", [{"linhas": 1}, {"seg": 4.6}, {"linhas": 1}])
d = dur(T)
R.partes["final#2"] = [
    {"linhas": 1, "cenario": CEU, "camera": corpo(1300), "fx": ["estrelas"], "cantam": [NH],
     "callout": [call(0.1, "FOFOLUCOS! TCHAU!", "roxo")],
     "atores": {c: a(x, ("wave", 0.0 + 0.1 * k), turn=tn_, y=y, depth=dp, z=zz, **(CHEF if c == NH else {})) for k, (c, x, y, dp, zz, tn_) in
                enumerate(((TE, 400, 880, 0.62, 2, 0.3), (MI, 1000, 880, 0.62, 2, 0.15), (GO, 1600, 880, 0.62, 2, -0.15),
                           (BI, 2200, 880, 0.62, 2, -0.3), (ZU, 700, 975, 0.74, 3, 0.2), (NH, 1900, 975, 0.74, 3, -0.2)))}},
    {"seg": 4.6, "cenario": COZ, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "o caldeirão vazio e a turma feliz", "cantam": [NH],
     "objetos": caldeirao(d[1], x=1300, depth=0.55, mexe=False, cheio=0.0, minhoca=0.0, olho=0.0, key="cf1"),
     "atores": {ZU: a(700, ("tocar", 0.2, "barriga"), turn=0.3, expr="joy"), NH: a(1900, ("abraco", 0.3), turn=-0.3, **CHEF)}},
    {"linhas": 1, "cenario": COZ, "camera": {"x": 1300, "y": 640, "zoom": 1.5, "zoom_fim": 1.62}, "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "FOFOLUCOS! TCHAU! RAWR!", "vermelho")], "titulo": "o rawr final do cozinheiro", "cantam": [NH],
     "atores": {NH: a(1300, ("rawr", 0.3), ("cheguei", 1.4), segura="colher", **CHEF)}},
]


# ── vida no cenário: até 2 objetos animados por plano (alvo fixo 1,8–3,0), sem cobrir ninguém ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    vivos = sum(1 for o in ob.values() if len(o.get("keys", [])) > 1 or o.get("acoes"))
    falta = max(0, 2 - vivos)
    lado = (2250, 400)[j % 2]
    if falta and cen in (VILA, CEU, PARQUE, CAMPO):
        for i, x0 in enumerate(((300, 1700, 900, 2100)[j % 4], (1500, 600, 2000, 1100)[j % 4])[:falta]):
            ob.setdefault(f"nv{i}", obj("nuvem", x0, 230 + 50 * i, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 240)}))
    elif falta and cen == NOITE:
        ob.setdefault("lua", obj("lua", (600, 2000)[j % 2], 300, 0.3, dd, z=0, pts={"lid": [(round(dd * 0.6, 2), 1.0)]}))
    elif falta and cen == BAN and not sb.get("tela_dividida"):
        for i in range(falta):
            x0 = (400, 2200)[(i + j) % 2]
            ob.setdefault(f"bo{i}", obj("bolha", x0, 1000, 0.28, dd, z=0, fixo={"tam": 1.0}, lin={"y": (1000, 260), "balanco": (0.0, round(dd, 1))}))
    elif falta and not sb.get("tela_dividida") and (cen in (FESTA, ESCOLA, COZ, JAN, QUARTO, PALCO, SOMB)
                                                     or cen.startswith(("mon_raios_", "mon_xadrez_", "mon_brilho_"))):
        grafico = cen.startswith(("mon_raios_", "mon_xadrez_", "mon_brilho_"))
        for i in range(falta):
            x0 = ((260, 1660, 700, 1240)[(j + i) % 4]) if grafico else (330, 2270)[(i + j) % 2]
            ob.setdefault(f"bal{i}_{x0}", obj("balao", x0, 1150 if grafico else 470 + 40 * i, 0.3 if grafico else 0.28, dd, z=0,
                                              fixo={"cor": float((j + i) % 5), "enche": 1.0},
                                              lin={"y": (1150, 380), "balanco": (0.0, round(dd, 1))} if grafico
                                              else {"balanco": (0.0, round(dd, 1))}))
    if not ob:
        sb.pop("objetos", None)


for chave, planos in R.partes.items():
    k_info = chave if chave in R.info else f"{chave}#1"
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(k_info, planos))):
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), j)

R.salvar("Roteiro do canal Fofolucos — 15 'Sopa de Monstrinho!' (take inteiro, 2:58, batida nova de suingueira, nota 4,8; "
         "comida engraçada): o Nhoque cozinheiro (canal novo `cozinheiro`) e o CALDEIRÃO (prop novo `caldeirao`) com minhoca "
         "de gelatina e olho de bala (itens novos); refrão = o passo novo `mexe_caldeirao` + a colher na mão; ponte de "
         "comandos; a virada: o Zuzu faz careta, prova, gosta e lambe o fundo do caldeirão. Gerado por "
         "scripts/roteiros/fo15_sopa_de_monstrinho.py.")

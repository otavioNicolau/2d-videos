"""Roteiro verso a verso do canal FOFOLUCOS — 16 "Dança do Fantasminha!" (take inteiro, 2:49, 136 BPM, Ré maior, batida
nova de suingueira, nota 4,8; série "Dança do/da", alternando com a Sopa) →
canais/fofolucos/musicas/16_danca_do_fantasminha/roteiro.json.

DIA DE LAVAR ROUPA no QUINTAL da Vila Monstrinha (cenário novo `mon_quintal`: casinha da Vila, cerca, árvore, cesto de
roupa) com o VARAL (prop novo `varal`: 4 lençóis balançando, `falta` = o lençol que o Teco puxou, `forte` = a rajada,
`vazio` = a turma levou todos). O TECO puxa um lençol, se cobre (canal novo `lencol` do monstrinho: o pano cobre tudo e
os TRÊS OLHINHOS ficam de fora; chifre/antena furam o pano; entre 0 e 1 o lençol está NO AR) e vira FANTASMINHA.
Refrão = os passos novos: `flutua` (braços molinhos em ondinha, o corpo boiando) e `some_aparece` (agacha e tapa os
olhinhos com as duas mãos — `maos_frente` —, e aparece de braços abertos). Ponte = comandos (flutua pra lá, pra cá,
esconde o rostinho… e aparece: achou!). 2º verso = a VIRADA: o VENTO leva o lençol do Teco pelo ar e ele cai em cima do
BILU, que nem para de dançar — fantasminha de CHIFRINHO com UM OLHÃO só de fora. Continuidade (07/12: a história anda,
nada de outros vídeos): refrão 1 = o Teco fantasminha · refrão 2 = o Bilu fantasminha · intervalo 2 = a turma leva os
outros lençóis do varal (`lencol_cor` branco/azul/rosa) · refrão 3 = todo mundo fantasminha, o varal VAZIO · fim = o
vento leva tudo de volta. Lugares: o quintal (a história) e a rua da Vila (a turma chegando); fundos gráficos só no
bordão e nos convites (chamada do canal).
Bíblia: canais/fofolucos/BIBLIA_VISUAL.md — CABEÇA / BUSTO / CORPO; o fantasminha branco nunca na frente de lençol
branco; nunca "monstro". Objetos animados por plano: alvo fixo 1,8–3,0.
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/fo16_danca_do_fantasminha.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, Roteiro, busto, cab, call, corpo  # noqa: E402

R = Roteiro("fofolucos/ep16-danca-do-fantasminha", "16_danca_do_fantasminha", "teco")
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
QUI, VILA = "mon_quintal", "mon_vila"
CHAO = 935
BRANCO, AZUL, ROSA = 0, 1, 2


def dur(T):
    return [round(t1 - t0, 2) for t0, t1, _ in T]


def a(x, *acoes, turn=0.0, **kw):
    out = []
    for ac in acoes:
        do, t = ac[0], (ac[1] if len(ac) > 1 else 0.0)
        d = {"t": t, "do": do, "dur": "resto"}
        if do == "dance":
            d["style"] = ac[2] if len(ac) > 2 else "festa"
        elif do == "tocar":
            d["parte"] = ac[2] if len(ac) > 2 else "cabeca"
        elif do == "jump":
            d = {"t": t, "do": "jump", "dur": 0.8, "height": ac[2] if len(ac) > 2 else 140}
        elif len(ac) > 2:
            d["dur"] = ac[2]
        out.append(d)
    return {"x": x, "turn": turn, "acoes": out, **kw}


def g(x, *acoes, turn=0.0, **kw):
    return a(x, *acoes, turn=turn, y=1010, depth=0.85, **kw)


def obj(id_, x, y, depth, d, z=1, fixo=None, lin=None, pts=None, degrau=None):
    """objeto com keys: `fixo` desde o começo; `lin` = canal que anda reto até o fim; `pts` = (t, valor) suaves;
    `degrau` = (t, canal, valor) que MUDA DE UMA VEZ (o lençol some do varal)."""
    d = max(0.6, d)
    ks = [{"t": 0.0, "pose": dict(fixo or {}), "ease": "step"}]
    for c, (v0, v1) in (lin or {}).items():
        ks[0]["pose"][c] = float(v0)
        ks.append({"t": round(d - 0.06, 2), "pose": {c: float(v1)}, "ease": "linear"})
    for c, vs in (pts or {}).items():
        ks += [{"t": round(t, 2), "pose": {c: float(v)}, "ease": "out"} for t, v in vs]
    for t, c, v in (degrau or ()):
        ks.append({"t": round(t, 2), "pose": {c: float(v)}, "ease": "step"})
    return {"id": id_, "x": x, "y": y, "z": z, "depth": depth, "keys": sorted(ks, key=lambda k: k["t"])}


def anda(at, x1, d, como="sneak", t0=0.0):
    at["acoes"] = [{"t": t0, "do": como, "to_x": float(x1), "dur": round(max(0.6, d) - t0 - 0.1, 2)}]
    return at


def em(t0, versos, *alvos, default=0.4):
    return R.tp(t0, versos, *alvos, default=default)


def fant(cor=BRANCO, *muda):
    """o monstrinho de FANTASMINHA (lençol vestido); `muda` = (t, canal, valor) — o lençol caindo/voando."""
    k = [{"t": 0.0, "pose": {"lencol": 1.0, "lencol_cor": float(cor)}, "ease": "step"}]
    k += [{"t": round(t, 2), "pose": {c: float(v)}, "ease": "linear"} for t, c, v in muda]
    return {"keys": k}


def lencol_anim(cor, *muda, ini=0.0, vento=0.0):
    """lençol que começa em `ini` (0 = sem lençol) e muda pelos pontos (t, canal, valor), em linha reta."""
    k = [{"t": 0.0, "pose": {"lencol": float(ini), "lencol_cor": float(cor), "lencol_vento": float(vento)}, "ease": "step"}]
    k += [{"t": round(t, 2), "pose": {c: float(v)}, "ease": "linear"} for t, c, v in muda]
    return {"keys": k}


def varal(d, x=1700, depth=0.55, falta=2, vazio=0.0, forte=0.0, rajada=None, some=None, esvazia=None, enche=None,
          key="vr", z=0):
    """o VARAL: os lençóis balançam sempre; `rajada` = (t0, t1) do vento forte; `some` = t em que o lençol 2 sai
    (o Teco puxou); `esvazia` = t em que a turma leva todos; `enche` = t em que voltam todos."""
    pts = {}
    if rajada:
        pts["forte"] = [(rajada[0], 1.0), (rajada[1], 0.0)]
    degrau = []
    if some is not None:
        degrau.append((some, "falta", 2.0))
    if esvazia is not None:
        degrau.append((esvazia, "vazio", 1.0))
    if enche is not None:
        degrau += [(enche, "vazio", 0.0), (enche, "falta", 0.0)]
    return {key: obj("varal", x, CHAO + 10, depth, d, z=z, fixo={"falta": float(falta if some is None else 0.0),
                                                                     "vazio": float(vazio), "forte": float(forte)},
                     lin={"vento": (0.0, round(max(0.6, d) * 0.9, 2))}, pts=pts or None, degrau=degrau or None)}


FLUTUA, SOME = "flutua", "some_aparece"


# ───────── intro: cadê o Teco? olha o fantasminha! ─────────
T = R.tempos("intro#1", [{"seg": 2.9}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 0.0}])
d = dur(T)
R.partes["intro#1"] = [
    {"seg": 2.9, "cenario": QUI, "camera": {"x": 1300, "y": 600, "zoom": 1.0, "zoom_fim": 1.18}, "cantam": [TE],
     "titulo": "o quintal da Vila: dia de lavar roupa, os lençóis no varal",
     "objetos": varal(d[0], x=1300, depth=0.6, falta=0)},
    {"linhas": 1, "cenario": QUI, "camera": busto(1150), "cantam": [MI],
     "callout": [call(0.3, "CADÊ O TECO?", "rosa"), call(round(d[1] * 0.62, 2), "RAWR!", "vermelho")],
     "objetos": varal(d[1], x=1900, depth=0.5, falta=0, key="vr1"),
     "atores": {MI: a(1150, ("pensar", 0.1), ("look_around", round(d[1] * 0.3, 2)), ("rawr", round(d[1] * 0.6, 2)), turn=0.3)}},
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [TE], "fx": ["estrelas"],
     "callout": [call(0.2, "OLHA O FANTASMINHA!", "roxo")],
     "objetos": varal(d[2], x=1950, depth=0.5),
     "atores": {TE: a(850, ("dance", 0.0, FLUTUA), turn=0.3, **fant()),
                GO: a(1750, ("shock_reaction", 0.4), ("laugh", round(d[2] * 0.65, 2)), turn=-0.3)}},
    {"linhas": 1, "cenario": "mon_xadrez_azul", "camera": GCAM, "flash": True, "fx": ["estrelas"], "cantam": [TE],
     "callout": [call(0.1, "FOFOLUCOS! RAWR!", "roxo")],
     "atores": {GO: g(210, ("rawr", 0.3), turn=0.2), TE: g(710, ("rawr", 0.38), **fant()), MI: g(1210, ("rawr", 0.46)),
                BI: g(1710, ("rawr", 0.54), turn=-0.2)}},
    {"seg": 0.0, "cenario": VILA, "camera": corpo(1300, 1450), "titulo": "a turma vem da rua ver o fantasminha", "cantam": [ZU],
     "atores": {ZU: anda(a(700, turn=0.4, expr="joy"), 1200, d[4], como="walk"),
                NH: anda(a(1300, turn=0.4, expr="joy"), 1850, d[4], como="run", t0=0.2)}},
]


# ───────── 1º verso: dia de lavar roupa — o Teco vira fantasminha ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
tpx = em(T[2][0], T[2][2], "puxou", default=round(d[2] * 0.5, 2))
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [MI], "callout": [call(0.3, "DIA DE LAVAR A ROUPA!", "azul")],
     "objetos": varal(d[0], x=1750, depth=0.55, falta=0),
     "atores": {MI: a(750, ("take", 0.2), ("sorriso", round(d[0] * 0.6, 2)), turn=0.35)}},
    {"linhas": 1, "cenario": QUI, "camera": {"x": 1300, "y": 460, "zoom": 1.25, "zoom_fim": 1.35}, "cantam": [MI],
     "titulo": "os lençóis brancos balançando no varal", "callout": [call(0.3, "LENÇOL BRANCO NO VARAL!", "verde")],
     "objetos": varal(d[1], x=1300, depth=0.7, falta=0, key="vr2")},
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [TE], "callout": [call(0.3, "O TECO PUXOU UM DELES…", "roxo")],
     "objetos": varal(d[2], x=1350, depth=0.6, some=round(tpx + 0.2, 2), key="vr3"),
     "atores": {TE: a(1050, ("look_around", 0.0), ("puxar", round(tpx, 2)), turn=0.35)}},
    {"linhas": 1, "cenario": QUI, "camera": busto(1400), "cantam": [TE], "fx": ["estrelas"],
     "callout": [call(0.3, "E SE COBRIU…", "laranja"), call(round(d[3] * 0.6, 2), "QUE LEGAL!", "verde")],
     "objetos": varal(d[3], x=2000, depth=0.5, key="vr4"),
     "atores": {TE: a(1400, ("cheguei", round(d[3] * 0.6, 2)), turn=0.25,
                      **lencol_anim(BRANCO, (0.1, "lencol", 0.3), (round(d[3] * 0.45, 2), "lencol", 0.97), (round(d[3] * 0.5, 2), "lencol", 1.0)))}},
    {"linhas": 1, "cenario": QUI, "camera": cab(1300), "cantam": [TE], "callout": [call(0.3, "TRÊS OLHINHOS DE FORA!", "roxo")],
     "atores": {TE: a(1300, ("look_around", 0.2), ("fofinho", round(d[4] * 0.6, 2)), **fant())}},
    {"linhas": 1, "cenario": QUI, "camera": corpo(900, 1600), "cantam": [TE], "callout": [call(0.3, "SAIU FLUTUANDO NO AR!", "azul")],
     "objetos": varal(d[5], x=2050, depth=0.5, key="vr6"),
     "atores": {TE: anda(a(700, turn=0.4, **fant()), 1500, d[5], como="sneak")}},
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [TE], "fx": ["estrelas"],
     "callout": [call(0.3, "EU SOU O FANTASMINHA!", "roxo")],
     "objetos": varal(d[6], x=1950, depth=0.5, key="vr7"),
     "atores": {TE: a(800, ("dance", 0.0, FLUTUA), turn=0.3, **fant()),
                GO: a(1800, ("shock_reaction", 0.3), ("laugh", round(d[6] * 0.6, 2)), turn=-0.35)}},
    R.dividida({"cenario": QUI, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [TE],
                "atores": {TE: a(1300, ("wave", 0.2), **fant())}},
               {"cenario": VILA, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "atores": {MI: a(1100, ("jump", 0.3, 100), turn=0.3), ZU: a(1550, ("wave", 0.2), turn=-0.3)}},
               linhas=1, layout="diagonal", callout=[call(0.2, "QUEM VAI QUERER DANÇAR?", "rosa")]),
]


# ───────── refrão: dança do fantasminha! flutua, flutua, levinho! rawr! some e aparece rapidinho! ─────────
# a história anda de um refrão pro outro: 1 = o Teco fantasminha · 2 = o Bilu fantasminha · 3 = TODO MUNDO de lençol
REF = {
    1: dict(fants={TE: BRANCO}, dupla=(TE, MI), close=TE, turma=(GO, ZU), festa="mon_raios_roxo", rawr=(TE, MI),
            varal=dict(falta=2)),
    2: dict(fants={BI: BRANCO}, dupla=(BI, TE), close=BI, turma=(MI, NH), festa="mon_xadrez_verde", rawr=(BI, GO),
            varal=dict(falta=2)),
    3: dict(fants={BI: BRANCO, TE: BRANCO, MI: ROSA, ZU: AZUL}, dupla=(MI, ZU), close=TE, turma=(BI, TE), festa=None,
            rawr=(ZU, BI), varal=dict(vazio=1.0)),
}
XS = ((800, 1800), (650, 1550), (1000, 2000), (700, 1700))
VAR_X = (1950, 650, 2000, 600)


def refrao(n):
    """1 plano por frase: a dupla dança no quintal · flutua de pertinho (tela dividida) · a turma · RAWR + some e aparece."""
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 1}] * linhas)
    out = []
    cfg = REF[n]

    def ves(c, **kw):                                   # quem está de fantasminha neste refrão
        return {**kw, **fant(cfg["fants"][c])} if c in cfg["fants"] else kw

    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        volta = i // 4
        vx = VAR_X[(i + n) % 4]
        vr = varal(dd, x=vx, depth=0.5, key=f"vr{n}{i}", **cfg["varal"])
        tr = em(t0, versos, "rawr", "some", default=0.15)
        if i % 4 == 0:                                     # "Dança do fantasminha!" — a dupla no quintal
            quem = cfg["dupla"] if volta == 0 else cfg["dupla"][::-1]
            x1, x2 = XS[(n + volta) % 4]
            out.append({"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [quem[0]], "fx": ["estrelas"],
                        "callout": [call(0.1, "DANÇA DO FANTASMINHA!", "roxo")], "objetos": vr,
                        "atores": {c: a(x, ("dance", 0.05 * j, FLUTUA), **ves(c, turn=(0.3, -0.3)[j]))
                                   for j, (c, x) in enumerate(zip(quem, (x1, x2)))}})
        elif i % 4 == 1:                                   # "Flutua, flutua, levinho!"
            q = cfg["close"] if volta == 0 else cfg["dupla"][1]
            cal = [call(0.1, "FLUTUA, FLUTUA, LEVINHO!", "azul")]
            if volta == 0:
                outro = cfg["turma"][0]
                out.append(R.dividida(
                    {"cenario": QUI, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [q],
                     "atores": {q: a(1300, ("dance", 0.0, FLUTUA), **ves(q, turn=0.3))}},
                    {"cenario": QUI, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                     "atores": {outro: a(1300, ("dance", 0.15, FLUTUA), **ves(outro, turn=-0.3))}},
                    linhas=1, layout="diagonal", callout=cal))
            else:
                out.append({"linhas": 1, "cenario": QUI, "camera": busto(1300), "cantam": [q], "callout": cal, "objetos": vr,
                            "atores": {q: a(1300, ("dance", 0.0, FLUTUA), **ves(q))}})
        elif i % 4 == 2:                                   # "Dança do fantasminha!" — a turma
            trio = cfg["turma"] if volta == 0 else cfg["turma"][::-1]
            if volta == 0 and cfg["festa"]:
                out.append({"linhas": 1, "cenario": cfg["festa"], "camera": GCAM, "flash": n == 1, "fx": ["estrelas"],
                            "cantam": [trio[0]], "callout": [call(0.1, "DANÇA DO FANTASMINHA!", "roxo")],
                            "atores": {c: g(x, ("dance", 0.05 * j, FLUTUA), **ves(c, turn=tv))
                                       for j, (c, x, tv) in enumerate(zip(trio, (560, 1360), (0.2, -0.2)))}})
            else:
                out.append({"linhas": 1, "cenario": QUI, "camera": corpo(1300), "fx": ["estrelas"], "cantam": [trio[0]],
                            "callout": [call(0.1, "DANÇA DO FANTASMINHA!", "roxo")], "objetos": vr,
                            "atores": {c: a(x, ("dance", 0.05 * j, FLUTUA), **ves(c, turn=tv, y=1000, depth=0.8))
                                       for j, (c, x, tv) in enumerate(zip(trio, (750, 1850), (0.3, -0.3)))}})
        else:                                              # "Rawr! Some e aparece rapidinho!"
            q = cfg["rawr"][volta]
            out.append({"linhas": 1, "cenario": QUI, "camera": busto(1300) if volta else corpo(1300), "cantam": [q],
                        "fx": ["estrelas"], "tremor": [round(tr, 2)],
                        "callout": [call(round(tr, 2), "RAWR! SOME E APARECE!", "vermelho")],
                        **({"objetos": vr} if not volta else {}),
                        "atores": {q: a(1300, ("rawr", round(tr, 2), 0.6), ("dance", round(tr + 0.6, 2), SOME), **ves(q))}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1: esconde-esconde no varal ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 3.6}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": "mon_raios_verde", "camera": GCAM, "flash": True, "cantam": [TE],
     "callout": [call(0.1, "FOFOLUCOS! RAWR!", "laranja")],
     "atores": {TE: g(560, ("rawr", 0.2), turn=0.2, **fant()), ZU: g(1360, ("rawr", 0.3), turn=-0.2)}},
    R.dividida({"cenario": QUI, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [TE],
                "atores": {TE: a(1300, ("dance", 0.0, FLUTUA), **fant())}},
               {"cenario": VILA, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "atores": {NH: a(1300, ("jump", 0.2, 110))}},
               linhas=1, layout="diagonal", callout=[call(0.1, "FOFOLUCOS!", "roxo")]),
    {"seg": 3.6, "cenario": QUI, "camera": {"x": 1400, "y": 540, "zoom": 1.2, "zoom_fim": 1.3}, "cantam": [GO],
     "titulo": "esconde-esconde no varal: o Gogo atrás do lençol… mas os olhinhos das antenas aparecem!",
     "objetos": varal(d[2], x=1400, depth=0.7, z=3, key="vri"),
     "atores": {GO: a(1580, ("look_around", 0.3), turn=-0.2, z=1)}},
    {"seg": 0.0, "cenario": QUI, "camera": corpo(1300), "cantam": [ZU], "titulo": "o Teco fantasminha chega de mansinho… e o Zuzu ri",
     "objetos": varal(d[3], x=2050, depth=0.45, key="vrj"),
     "atores": {TE: anda(a(600, turn=0.4, **fant()), 1050, d[3], como="sneak"),
                ZU: a(1650, ("shock_reaction", round(d[3] * 0.55, 2)), ("cosquinha", round(d[3] * 0.72, 2)), turn=-0.35)}},
]


# ───────── ponte: os comandos ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": QUI, "camera": corpo(1500, 1100), "cantam": [TE], "callout": [call(0.1, "FLUTUA PRA LÁ!", "azul")],
     "objetos": varal(d[0], x=2000, depth=0.5, key="vp1"),
     "atores": {TE: anda(a(1500, turn=-0.4, **fant()), 1000, d[0], como="sneak")}},
    {"linhas": 1, "cenario": QUI, "camera": corpo(1100, 1500), "cantam": [TE], "callout": [call(0.1, "FLUTUA PRA CÁ!", "rosa")],
     "objetos": varal(d[1], x=600, depth=0.5, key="vp2"),
     "atores": {MI: a(1250, ("dance", 0.0, FLUTUA), turn=0.3)}},
    {"linhas": 1, "cenario": QUI, "camera": busto(1300), "cantam": [TE], "callout": [call(0.1, "ESCONDE O ROSTINHO…", "roxo")],
     "atores": {TE: a(1300, ("dance", 0.0, SOME), **fant())}},
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [TE], "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "E APARECE: ACHOU!", "verde")],
     "objetos": varal(d[3], x=1950, depth=0.5, key="vp4"),
     "atores": {GO: a(800, ("dance", 0.0, SOME), turn=0.3), TE: a(1500, ("dance", 0.1, SOME), turn=-0.3, **fant())}},
]


# ───────── 2º verso: a VIRADA — o vento leva o lençol e ele cai no Bilu ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
tv = em(T[1][0], T[1][2], "lençol", "pelo", default=round(d[1] * 0.3, 2))
tc = em(T[2][0], T[2][2], "caiu", "cima", default=round(d[2] * 0.3, 2))
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": QUI, "camera": {"x": 1300, "y": 560, "zoom": 1.05, "zoom_fim": 1.15}, "cantam": [TE],
     "callout": [call(0.3, "MAS SOPROU UM VENTO FORTE…", "azul")],
     "objetos": varal(d[0], x=1500, depth=0.6, rajada=(0.3, round(d[0] * 0.95, 2)), key="vv1"),
     "atores": {TE: a(700, ("dance", 0.0, FLUTUA), turn=0.3, **fant())}},
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [TE], "callout": [call(0.3, "E O LENÇOL FOI PELO AR…", "roxo")],
     "objetos": varal(d[1], x=2050, depth=0.45, forte=1.0, key="vv2"),
     "atores": {TE: a(950, ("slip", round(tv + 0.3, 2), 1.2), turn=0.3,
                      **lencol_anim(BRANCO, (round(tv, 2), "lencol", 0.97), (round(min(d[1] - 0.1, tv + 0.8), 2), "lencol", 0.0),
                                    ini=1.0, vento=1.0))}},
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [BI], "callout": [call(0.3, "CAIU EM CIMA DO BILU!", "laranja")],
     "atores": {BI: a(1300, ("dance", 0.0, "festa"),
                      **lencol_anim(BRANCO, (round(tc, 2), "lencol", 0.0), (round(tc + 0.9, 2), "lencol", 0.97),
                                    (round(tc + 0.95, 2), "lencol", 1.0), ini=0.0, vento=-1.0))}},
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [BI], "fx": ["estrelas"],
     "callout": [call(0.3, "QUE NEM PAROU DE DANÇAR!", "verde")],
     "objetos": varal(d[3], x=650, depth=0.5, key="vv4"),
     "atores": {BI: a(1350, ("dance", 0.0, FLUTUA), **fant())}},
    {"linhas": 1, "cenario": QUI, "camera": cab(1300), "cantam": [BI], "callout": [call(0.3, "FANTASMINHA DE CHIFRINHO!", "laranja")],
     "atores": {BI: a(1300, ("fofinho", 0.3), **fant())}},
    {"linhas": 1, "cenario": QUI, "camera": {"x": 1550, "y": 470, "zoom": 2.0, "zoom_fim": 2.1}, "cantam": [BI],
     "callout": [call(0.3, "COM UM OLHÃO SÓ DE FORA!", "azul")],
     "atores": {BI: a(1550, ("look_around", 0.2), ("sorriso", round(d[5] * 0.6, 2)), turn=-0.2, **fant())}},
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [MI], "callout": [call(0.3, "A TURMA RIU E GRITOU…", "rosa")],
     "objetos": varal(d[6], x=1300, depth=0.42, key="vv7"),
     "atores": {MI: a(700, ("laugh", 0.2), turn=0.35), GO: a(1900, ("bounce", 0.3), ("laugh", round(d[6] * 0.55, 2)), turn=-0.35)}},
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "cantam": [TE], "fx": ["estrelas"],
     "callout": [call(0.3, "VEM DANÇAR COM A GENTE AGORA!", "verde")],
     "objetos": varal(d[7], x=2050, depth=0.45, key="vv8"),
     "atores": {TE: a(650, ("point", 0.2), ("dance", round(d[7] * 0.5, 2), "festa"), turn=0.35),
                BI: a(1450, ("dance", 0.0, FLUTUA), turn=-0.2, **fant())}},
]


# ───────── intervalo 2 (instrumental): a turma leva os outros lençóis — todo mundo de fantasminha ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
dd2 = [round(D2 * f_, 2) for f_ in (0.24, 0.26, 0.25)]
dd2.append(round(D2 - sum(dd2), 2))
R.partes["intervalo#2"] = [
    {"seg": dd2[0], "cenario": QUI, "camera": corpo(1300), "cantam": [MI], "titulo": "a Mimi e o Zuzu correm pro varal…",
     "objetos": varal(dd2[0], x=1300, depth=0.55, esvazia=round(dd2[0] * 0.6, 2), key="vx1"),
     "atores": {MI: a(1000, ("puxar", 0.4), turn=0.35), ZU: a(1620, ("grab", 0.6), turn=-0.35)}},
    {"seg": dd2[1], "cenario": QUI, "camera": corpo(1300), "cantam": [MI], "fx": ["estrelas"],
     "titulo": "…e todo mundo vira fantasminha: rosa, azul e branco!",
     "atores": {MI: a(500, ("dance", 0.0, FLUTUA), turn=0.3, **lencol_anim(ROSA, (0.3, "lencol", 0.97), (0.35, "lencol", 1.0), ini=0.4)),
                ZU: a(1100, ("dance", 0.1, FLUTUA), turn=0.1, **lencol_anim(AZUL, (0.5, "lencol", 0.97), (0.55, "lencol", 1.0), ini=0.4)),
                TE: a(1700, ("dance", 0.2, FLUTUA), turn=-0.1, **lencol_anim(BRANCO, (0.7, "lencol", 0.97), (0.75, "lencol", 1.0), ini=0.4)),
                BI: a(2250, ("dance", 0.3, FLUTUA), turn=-0.3, **fant())}},
    {"seg": dd2[2], "cenario": QUI, "camera": {"x": 1300, "y": 450, "zoom": 1.3, "zoom_fim": 1.4}, "cantam": [GO],
     "titulo": "o varal ficou vazio! o Gogo e o Nhoque não acreditam",
     "objetos": varal(dd2[2], x=1300, depth=0.7, vazio=1.0, key="vx3"),
     "atores": {GO: a(800, ("shock_reaction", 0.3), ("laugh", round(dd2[2] * 0.6, 2)), turn=0.3, z=4, depth=0.75),
                NH: a(1800, ("tocar", 0.3, "cabeca"), ("laugh", round(dd2[2] * 0.65, 2)), turn=-0.3, z=4, depth=0.75)}},
    {"seg": 0.0, "cenario": QUI, "camera": corpo(1000, 1600), "cantam": [GO], "titulo": "os fantasminhas brincam de some e aparece",
     "atores": {MI: a(700, ("dance", 0.0, SOME), turn=0.3, **fant(ROSA)), GO: a(1300, ("dance", 0.2, FLUTUA)),
                ZU: a(1900, ("dance", 0.4, SOME), turn=-0.3, **fant(AZUL))}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": QUI, "camera": cab(1300), "cantam": [TE], "callout": [call(0.2, "E VOCÊ? FLUTUA LEVINHO?", "roxo")],
     "atores": {TE: a(1300, ("apontar_camera", 0.1), expr="joy", **fant())}},
    {"linhas": 1, "cenario": "mon_brilho_rosa", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"],
     "cantam": [MI],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {MI: g(640, ("bacana", 0.2), turn=0.2, **fant(ROSA)) | {"depth": 1.0}}},
    R.dividida({"cenario": QUI, "camera": {"x": 1300, "y": 600, "zoom": 1.35, "zoom_fim": 1.42}, "cantam": [BI],
                "atores": {BI: a(1300, ("point", 0.1), turn=0.2, **fant())}},
               {"cenario": VILA, "camera": {"x": 1300, "y": 600, "zoom": 1.35, "zoom_fim": 1.42},
                "atores": {GO: a(1300, ("wave", 0.2), turn=-0.2)}},
               linhas=1, layout="vertical", callout=[call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")]),
    {"linhas": 1, "cenario": "mon_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [ZU],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {ZU: g(560, ("point", 0.2), ("rawr", max(0.6, round(d[3] - 1.4, 2))), turn=0.2, **fant(AZUL)) | {"depth": 1.0}}},
]
T = R.tempos("final#2", [{"linhas": 1}, {"seg": 0.0}])
d = dur(T)
R.partes["final#2"] = [
    {"linhas": 1, "cenario": QUI, "camera": corpo(1300), "fx": ["estrelas"], "cantam": [TE],
     "callout": [call(0.1, "FOFOLUCOS! TCHAU! RAWR!", "roxo")],
     "atores": {c: a(x, ("wave", 0.0 + 0.1 * k), turn=tn_, y=y, depth=dp, z=zz, **(fant(cor) if cor is not None else {}))
                for k, (c, x, y, dp, zz, tn_, cor) in
                enumerate(((MI, 400, 880, 0.62, 2, 0.3, ROSA), (TE, 1000, 880, 0.62, 2, 0.15, BRANCO), (GO, 1600, 880, 0.62, 2, -0.15, None),
                           (ZU, 2200, 880, 0.62, 2, -0.3, AZUL), (BI, 700, 975, 0.74, 3, 0.2, BRANCO), (NH, 1900, 975, 0.74, 3, -0.2, None)))}},
    {"seg": 0.0, "cenario": QUI, "camera": {"x": 1300, "y": 560, "zoom": 1.05, "zoom_fim": 1.15}, "cantam": [TE], "fx": ["estrelas"],
     "titulo": "o vento leva os lençóis de volta pro varal — e a turma ri",
     "objetos": varal(d[1], x=1300, depth=0.55, vazio=1.0, rajada=(0.2, round(d[1] * 0.9, 2)), enche=round(d[1] * 0.45, 2), key="vf"),
     "atores": {TE: a(650, ("sacudir", round(d[1] * 0.47, 2)), ("abraco", round(d[1] * 0.75, 2)), turn=0.35,
                      **lencol_anim(BRANCO, (0.35, "lencol", 0.97), (1.0, "lencol", 0.0), ini=1.0, vento=1.0)),
                BI: a(1950, ("laugh", round(d[1] * 0.5, 2)), ("abraco", round(d[1] * 0.75, 2)), turn=-0.35,
                      **lencol_anim(BRANCO, (0.45, "lencol", 0.97), (1.1, "lencol", 0.0), ini=1.0, vento=-1.0))}},
]


# ── vida no cenário: a nuvem no céu (o varal já é o objeto vivo da história) ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    vivos = sum(1 for o in ob.values() if len(o.get("keys", [])) > 1 or o.get("acoes"))
    if cen in (QUI, VILA) and not sb.get("tela_dividida"):
        for i, x0 in enumerate(((300, 1700, 900, 2100)[j % 4], (1500, 600, 2000, 1100)[j % 4])[:max(0, 2 - vivos)]):
            ob.setdefault(f"nv{i}", obj("nuvem", x0, 230 + 50 * i, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 240)}))
    if not ob:
        sb.pop("objetos", None)


for chave, planos in R.partes.items():
    k_info = chave if chave in R.info else f"{chave}#1"
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(k_info, planos))):
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), j)

R.salvar("Roteiro do canal Fofolucos — 16 'Dança do Fantasminha!' (take inteiro, 2:49, batida nova de suingueira, nota 4,8; "
         "série Dança do/da): dia de lavar roupa no QUINTAL (cenário novo `mon_quintal`) com o VARAL (prop novo `varal`); o "
         "Teco puxa um lençol e vira FANTASMINHA (canal novo `lencol`), passos novos `flutua` e `some_aparece`; a virada: o "
         "vento leva o lençol e ele cai no Bilu (chifrinho e um olhão de fora); a turma leva os outros lençóis e o varal fica "
         "vazio; no fim o vento devolve tudo. Gerado por scripts/roteiros/fo16_danca_do_fantasminha.py.")

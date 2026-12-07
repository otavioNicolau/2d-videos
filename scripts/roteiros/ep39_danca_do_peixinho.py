"""Roteiro verso a verso de 39 "Dança do Peixinho!" (take "teste batida", 2:28, 136 BPM, Sol maior, estilo de teste da batida
— teclado médio em loop e chimbal baixinho —, nota 4,8; série "DANÇA DO/DA ___"; letra na receita dos Fofolucos, 02/12)
→ canais/laurinha/musicas/39_blub_blub_peixinho/roteiro.json.

Na CASA DA VOVÓ, o PEIXINHO DOURADO (`peixinho`) sai do AQUÁRIO (prop novo `aquario`) numa BOLHA GIGANTE (`bolha`, que
carrega quem está dentro) e passeia pela casa — cozinha, corredor, sala — e pisca pra Laurinha: "vem dançar!". Refrão =
A DANÇA: estilo novo `peixinho` (mãozinhas juntas nadando de um lado pro outro) + "zum, zum! bochecha estufando!" (canal
novo `bochecha` da dupla: bochechas cheias de ar). Ponte = comandos (nada pra frente, pra trás, balança o rabinho). 2º
verso = a VIRADA com piada: o GATO da vovó (`gato`) quer dançar também, pula no aquário e sai pingando (`gotinha`,
`assusta`) — e o peixe ri: "gato não sabe nadar!". Os refrões passeiam: a casa, a lagoa, o fundo do mar (fantasia de
peixinho) e a praia.
Padrão da Laurinha: escala 1,7, no máximo 2 personagens grandes por plano, BU; movimento B (pés no chão, danças largas,
"zum!"); coadjuvantes só da turma de bichinhos.
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/ep39_danca_do_peixinho.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, LA, LU, Roteiro, cab, call, corpo  # noqa: E402

R = Roteiro("laurinha/ep39-danca-do-peixinho", "39_blub_blub_peixinho", "luisinho")
RUA, CASA, COZ, SALA, CAMPO, JARDIM, PARQUE, QR, LAGOA, MAR, PRAIA, BAN = (
    "plano_rua", "plano_casa_frente", "plano_cozinha", "plano_sala", "plano_campo", "plano_jardim", "plano_parque",
    "plano_quarto_rosa", "plano_lagoa", "plano_fundo_mar", "plano_praia", "plano_banheiro")
VC, VO, VZ, MA, FO, JO, FM = "vovo_cico", "vovo", "vovozinho", "mamae", "formiguinha", "joaninha", "formiga_mae"
CHAO = 930
AQ_X = 1700                      # onde fica o aquário da vovó (em cima do aparador, na sala)
AQ_Y = CHAO - 300                # a base do aquário (em cima do móvel)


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
            d["parte"] = ac[2] if len(ac) > 2 else "barriga"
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


def gato(d, x, lado=-1.0, key="gt", depth=0.45, z=2, miau=()):
    pts = {"miau": [p for t in miau for p in ((round(t, 2), 1.0), (round(t + 0.4, 2), 0.0))]} if miau else None
    return {key: obj("gato", x, CHAO + 10, depth, d, z=z, fixo={"lado": lado}, lin={"rabo": (0.0, round(max(0.6, d) * 1.5, 2))}, pts=pts)}


def banda(d, cen=SALA, extra=None, obj_extra=None):
    p = R.banda(cen, d, teclado=True, sax=LA, bateria=LU, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04},
                extra=extra or {})
    p["cantam"] = [LA]
    if obj_extra:
        p["objetos"].update(obj_extra)
    return p



def aquario(d, x=AQ_X, depth=0.62, peixe=1.0, nada=True, px=(0.0, 0.0), boca=(), pisca=None, respingo=None, key="aq", z=2):
    """o AQUÁRIO da vovó no aparador (origem no chão), com o PEIXINHO dentro (`peixe` 0 = fugiu): `px` vai de um lado ao
    outro, `boca` = blub/risada, `pisca`, `respingo` = a água espirra (o gato pulou)."""
    d = max(0.6, d)
    lin = {"bolhas": (0.0, round(d * 1.2, 2)), "px": px}
    if nada:
        lin["nada"] = (0.0, round(d * 3, 1))
    pts = {}
    if respingo is not None:
        pts["respingo"] = [(round(respingo, 2), 1.0), (round(respingo + 0.6, 2), 0.0)]
    if boca:
        pts["boca"] = [p for t in boca for p in ((round(t, 2), 1.0), (round(t + 0.35, 2), 0.0))]
    if pisca is not None:
        pts["lid"] = [(round(pisca, 2), 1.0), (round(pisca + 0.3, 2), 0.0)]
    return {key: obj("aquario", x, CHAO + 10, depth, d, z=z, fixo={"agua": 1.0, "respingo": 0.0, "peixe": peixe, "boca": 0.0, "lid": 0.0},
                     lin=lin, pts=pts or None)}


def peixe(d, x, y, depth=0.5, lado=1.0, x1=None, y1=None, boca=(), pisca=None, key="px", z=3):
    """o PEIXINHO DOURADO (nada o rabinho; `boca` = blub/risada; `pisca` = piscadinha)."""
    lin = {"nada": (0.0, round(max(0.6, d) * 3, 1))}
    if x1 is not None:
        lin["x"] = (x, x1)
    if y1 is not None:
        lin["y"] = (y, y1)
    pts = {}
    if boca:
        pts["boca"] = [p for t in boca for p in ((round(t, 2), 1.0), (round(t + 0.35, 2), 0.0))]
    if pisca is not None:
        pts["lid"] = [(round(pisca, 2), 1.0), (round(pisca + 0.3, 2), 0.0)]
    return {key: obj("peixinho", x, y, depth, d, z=z, fixo={"lado": lado, "boca": 0.0, "lid": 0.0}, lin=lin, pts=pts or None)}


def peixe_na_bolha(d, x, y, x1=None, y1=None, depth=0.7, cresce=None, lado=1.0, pisca=None, boca=(), key="pb", z=4):
    """a BOLHA GIGANTE com o peixinho desenhado DENTRO (origem no fundo da bolha)."""
    d = max(0.6, d)
    lin = {"balanco": (0.0, round(d * 0.8, 2)), "nada": (0.0, round(d * 3, 1))}
    if x1 is not None:
        lin["x"] = (x, x1)
    if y1 is not None:
        lin["y"] = (y, y1)
    pts = {}
    if cresce is not None:
        pts["tam"] = [(0.0, 0.25), (round(cresce, 2), 1.0)]
    if boca:
        pts["boca"] = [p for t in boca for p in ((round(t, 2), 1.0), (round(t + 0.35, 2), 0.0))]
    if pisca is not None:
        pts["lid"] = [(round(pisca, 2), 1.0), (round(pisca + 0.3, 2), 0.0)]
    return {key: obj("bolha", x, y, depth, d, z=z, fixo={"tam": 1.0 if cresce is None else 0.25, "estoura": 0.0, "peixe": 1.0,
                                                         "lado": lado, "boca": 0.0, "lid": 0.0}, lin=lin, pts=pts or None)}


def gotas(d, x, y, n=3, key="gt_", depth=0.13):
    return {f"{key}{i}": obj("gotinha", x + (i - 1) * 150, y, depth, d, z=6, fixo={},
                             lin={"y": (y, y + 260 + 40 * i)}) for i in range(n)}


def bochecha(t0, t1=None):
    """a bochecha cheia de ar (canal `bochecha` da dupla) — no "zum, zum! bochecha estufando!"."""
    ks = [{"t": 0.0, "pose": {"bochecha": 0.0}, "ease": "step"}, {"t": round(t0, 2), "pose": {"bochecha": 1.0}, "ease": "out"}]
    if t1 is not None:
        ks.append({"t": round(t1, 2), "pose": {"bochecha": 0.0}, "ease": "in"})
    return {"keys": ks}


# ───────── intro: o peixinho fugiu do aquário ─────────
T = R.tempos("intro#1", [{"seg": 2.0}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 0.0}])
d = dur(T)[1:]
d0 = dur(T)[0]
tz = em(T[1][0], T[1][2], "zum", default=round(d[0] * 0.6, 2))
R.partes["intro#1"] = [
    {"seg": 2.0, "cenario": SALA, "camera": {"x": AQ_X, "y": 330, "zoom": 1.7, "zoom_fim": 1.82}, "titulo": "o aquário da vovó",
     "objetos": {**aquario(d0, depth=0.75, px=(-1.0, 1.0), boca=(0.6,))}},
    {"linhas": 1, "cenario": SALA, "camera": corpo(1300), "titulo": "fugiu do aquário", "cantam": [LA],
     "callout": [call(0.2, "FUGIU DO AQUÁRIO!", "azul"), call(round(tz, 2), "ZUM, ZUM!", "amarelo")],
     "objetos": {**aquario(d[0], peixe=0.0, respingo=0.2), **peixe_na_bolha(d[0], AQ_X, AQ_Y - 60, x1=AQ_X - 350, y1=AQ_Y - 260, depth=0.5)},
     "atores": {LA: a(800, ("shock_reaction", 0.3), ("zum", round(tz, 2)), turn=0.35)}},
    {"linhas": 1, "cenario": SALA, "camera": {"x": 1300, "y": 500, "zoom": 1.45, "zoom_fim": 1.55}, "cantam": [LA], "fx": ["estrelas"],
     "callout": [call(0.1, "DANÇA DO PEIXINHO!", "laranja")],
     "objetos": peixe_na_bolha(d[1], 1300, 900, x1=1340, y1=880, depth=0.6, boca=(0.4,))},
    {"linhas": 1, "cenario": "danca_bolinhas_azul", "camera": GCAM, "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "LAURINHA E LUISINHO!", "roxo")],
     "atores": {LA: g(560, ("zum", 0.1), turn=0.2), LU: g(1360, ("fofinho", 0.1), turn=-0.2)}},
    {"seg": 0.0, "cenario": JARDIM, "camera": corpo(1300, 1450), "titulo": "a bolha passa pelo jardim", "cantam": [LU],
     "objetos": peixe_na_bolha(d[3], 700, 640, x1=1900, y1=560, depth=0.55),
     "atores": {LU: a(1700, ("look_around", 0.1), turn=-0.3)}},
]


# ───────── 1º verso: a bolha passeia pela casa da vovó ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": CASA, "camera": corpo(1300), "callout": [call(0.3, "NA CASA DA VOVÓ…", "rosa")],
     "atores": {VO: a(1650, ("wave", 0.2), ("abraco", round(d[0] * 0.55, 2)), turn=-0.35, expr="joy"), LA: anda(a(500, turn=0.4), 1050, d[0])}},
    {"linhas": 1, "cenario": SALA, "camera": {"x": AQ_X, "y": 330, "zoom": 1.7, "zoom_fim": 1.82},
     "callout": [call(0.3, "O PEIXINHO DOURADO!", "laranja")],
     "objetos": {**aquario(d[1], depth=0.75, px=(-1.0, 1.0))}},
    {"linhas": 1, "cenario": SALA, "camera": {"x": AQ_X - 100, "y": 360, "zoom": 1.5, "zoom_fim": 1.62},
     "callout": [call(0.3, "FEZ UMA BOLHA GIGANTE!", "azul")],
     "objetos": {**aquario(d[2], depth=0.7, peixe=0.0), **peixe_na_bolha(d[2], AQ_X, AQ_Y - 60, depth=0.55, cresce=round(d[2] * 0.7, 2), boca=(0.2,))}},
    {"linhas": 1, "cenario": SALA, "camera": corpo(1300), "fx": ["estrelas"], "callout": [call(0.3, "E SAIU VOANDO, ANIMADO!", "verde")],
     "objetos": {**aquario(d[3], peixe=0.0), **peixe_na_bolha(d[3], AQ_X, AQ_Y - 60, x1=900, y1=AQ_Y - 300, depth=0.55)},
     "atores": {LU: a(700, ("shock_reaction", 0.4), turn=0.35, expr="surprised")}},
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "callout": [call(0.3, "PASSOU PELA COZINHA!", "laranja")],
     "objetos": peixe_na_bolha(d[4], 2300, 560, x1=900, y1=520, depth=0.5, lado=-1.0),
     "atores": {VZ: a(1500, ("eat", 0.1), ("take", round(d[4] * 0.55, 2)), turn=-0.3, segura="biscoito")}},
    {"linhas": 1, "cenario": QR, "camera": corpo(1300), "callout": [call(0.3, "RODOU NO CORREDOR!", "roxo")],
     "objetos": peixe_na_bolha(d[5], 600, 600, x1=1700, y1=480, depth=0.55),
     "atores": {FO: a(1900, ("cosquinha", 0.1), turn=-0.35)}},
    {"linhas": 1, "cenario": SALA, "camera": cab(1050), "fx": ["coracoes"], "callout": [call(0.3, "PISCOU PRA LAURINHA!", "rosa")],
     "objetos": peixe_na_bolha(d[6], 1720, 700, depth=0.42, lado=-1.0, pisca=round(d[6] * 0.5, 2)),
     "atores": {LA: a(1050, ("sorriso", 0.3), turn=0.35)}},
    R.dividida({"cenario": SALA, "camera": {"x": 1300, "y": 520, "zoom": 1.5, "zoom_fim": 1.6},
                "objetos": peixe_na_bolha(d[7], 1300, 900, depth=0.55, boca=(0.3, 1.0))},
               {"cenario": JARDIM, "camera": {"x": 1300, "y": 560, "zoom": 1.45, "zoom_fim": 1.52},
                "atores": {LA: a(1300, ("cheguei", 0.2))}},
               linhas=1, layout="diagonal", callout=[call(0.2, "VEM DANÇAR, POR FAVOR!", "verde")]),
]


# ───────── refrão: dança do peixinho! mãozinha nadando, nadando! zum, zum! bochecha estufando! ─────────
REF = {
    1: dict(cens=(SALA, SALA, SALA, "danca_xadrez_azul", JARDIM, LAGOA), dupla=(LA, LU), close=LU, trio=(LA, FO, LU), coad=VO),
    2: dict(cens=(LAGOA, MAR, MAR, "danca_raios_azul", PRAIA, MAR), dupla=(LU, LA), close=LA, trio=(LU, JO, LA), coad=JO),
    3: dict(cens=(PRAIA, BAN, PARQUE, "danca_bolinhas_amarelo", CASA, RUA), dupla=(LA, LU), close=LU, trio=(LA, VO, LU), coad=MA),
}
XS = ((800, 1800), (650, 1550), (1000, 2000), (700, 1700))
GRUPOS = [1, 1, 2, 1, 1, 2]                 # as frases "Dança do peixinho!" (1,3 s) andam junto com a seguinte


def refrao(n):
    """6 planos: a dupla e a bolha · mãozinha nadando (tela dividida) · ZUM + bochecha · a turma · mãozinha de pertinho ·
    um da dupla + coadjuvante num lugar de verdade, ZUM + bochecha."""
    T = R.tempos(f"refrao#{n}", [{"linhas": k} for k in GRUPOS])
    out = []
    cfg = REF[n]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        cen = cfg["cens"][i]
        tz = em(t0, versos, "zum", "bochecha", default=round(dd * 0.5, 2))
        cal_zum = [call(0.1, "DANÇA DO PEIXINHO!", "laranja"), call(round(tz, 2), "ZUM, ZUM! BOCHECHA ESTUFANDO!", "rosa")]
        if i == 0:
            q1, q2 = cfg["dupla"]
            x1, x2 = XS[n % 4]
            ob = peixe(dd, 1300, 420, depth=0.5, x1=1500) if cen == MAR else peixe_na_bolha(dd, 1300, 360, x1=1360, y1=330, depth=0.36)
            out.append({"linhas": 1, "cenario": cen, "camera": corpo(1300), "fx": ["notas"], "objetos": ob,
                        "callout": [call(0.1, "DANÇA DO PEIXINHO!", "laranja")],
                        "atores": {q1: a(x1, ("dance", 0.0, "peixinho"), turn=0.3), q2: a(x2, ("dance", 0.1, "peixinho"), turn=-0.3)}})
        elif i == 1:
            q = cfg["close"]
            out.append(R.dividida({"cenario": cen, "camera": {"x": 1300, "y": 560, "zoom": 1.45, "zoom_fim": 1.52},
                                   "atores": {q: a(1300, ("dance", 0.0, "peixinho"), turn=0.3)}},
                                  {"cenario": LAGOA if cen == MAR else MAR, "camera": {"x": 1300, "y": 540, "zoom": 1.3, "zoom_fim": 1.4},
                                   "objetos": peixe(dd, 1000, 620, depth=0.75, x1=1600)},
                                  linhas=1, layout="diagonal", callout=[call(0.1, "MÃOZINHA NADANDO, NADANDO!", "azul")]))
        elif i == 2:
            q = cfg["dupla"][0]
            out.append({"linhas": 2, "cenario": cen, "camera": cab(1300), "fx": ["estrelas"], "callout": cal_zum,
                        "atores": {q: a(1300, ("dance", 0.0, "peixinho"), ("zum", round(max(0.05, tz - 0.1), 2)),
                                        **bochecha(round(tz + 0.6, 2)))}})
        elif i == 3:
            trio = cfg["trio"]
            out.append({"linhas": 1, "cenario": cen, "camera": GCAM, "flash": n == 1, "fx": ["estrelas"],
                        "callout": [call(0.1, "DANÇA DO PEIXINHO!", "laranja")],
                        "atores": {c: g(x, ("dance", 0.05 * j, "peixinho"), turn=tv_) | ({"expr": "joy"} if c in (VO, VZ) else {})
                                   for j, (c, x, tv_) in enumerate(zip(trio, (380, 960, 1540), (0.2, 0.0, -0.2)))}})
        elif i == 4:
            q = cfg["dupla"][1]
            out.append({"linhas": 1, "cenario": cen, "camera": cab(1300), "callout": [call(0.1, "MÃOZINHA NADANDO, NADANDO!", "azul")],
                        "atores": {q: a(1300, ("dance", 0.0, "peixinho"))}})
        else:
            q, c2 = cfg["close"], cfg["coad"]
            ob = peixe(dd, 1300, 380, depth=0.4, x1=1450) if cen == MAR else peixe_na_bolha(dd, 1300, 360, x1=1250, y1=330, depth=0.36)
            out.append({"linhas": 2, "cenario": cen, "camera": corpo(1300), "fx": ["notas"], "callout": cal_zum, "objetos": ob,
                        "atores": {q: a(750, ("dance", 0.0, "peixinho"), ("zum", round(max(0.05, tz - 0.1), 2)), turn=0.3,
                                        **bochecha(round(tz + 0.6, 2))),
                                   c2: fundo(a(1850, ("dance", 0.1, "peixinho"), turn=-0.3, **({"expr": "joy"} if c2 in (VO, VZ) else {})), 0.85)}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 4.4}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": BU(1300), "callout": [call(0.2, "ZUM-ZUM, QUE MASSA!", "laranja")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("cheguei", 0.3), turn=-0.35)}},
    R.dividida({"cenario": "danca_bolinhas_rosa", "camera": GCAM, "atores": {LA: g(960, ("wave", 0.1)) | {"depth": 1.3}}},
               {"cenario": "danca_raios_azul", "camera": GCAM, "atores": {LU: g(960, ("wave", 0.2)) | {"depth": 1.3}}},
               linhas=1, layout="diagonal", callout=[call(0.1, "LAURINHA E LUISINHO!", "roxo")]),
    {**banda(max(0.6, d[2]), obj_extra=peixe_na_bolha(d[2], 2350, 520, depth=0.4, key="pbb")), "titulo": "a banda com o peixinho"},
    {"seg": 0.0, "cenario": LAGOA, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "o peixinho visita a lagoa",
     "objetos": peixe_na_bolha(d[3], 700, 620, x1=1700, y1=600, depth=0.5),
     "atores": {VC: a(1900, ("wave", 0.3), ("laugh", 1.6), turn=-0.35, expr="joy")}},
]


# ───────── ponte: os comandos ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": LAGOA, "camera": corpo(1300), "callout": [call(0.1, "NADA PRA FRENTE!", "azul")],
     "atores": {LA: a(800, ("dance", 0.0, "peixinho"), turn=0.4), FM: fundo(a(1900, ("dance", 0.1, "peixinho"), turn=-0.35), 0.8)}},
    {"linhas": 1, "cenario": MAR, "camera": BU(1300), "callout": [call(0.1, "NADA PRA TRÁS!", "verde")],
     "objetos": peixe(d[1], 1700, 560, depth=0.5, x1=1900, lado=-1.0),
     "atores": {LU: anda(a(1300, turn=0.3), 900, d[1], como="sneak")}},
    {"linhas": 1, "cenario": PRAIA, "camera": corpo(1300), "fx": ["estrelas"], "callout": [call(0.1, "BALANÇA O RABINHO…", "rosa")],
     "atores": {LA: a(1300, ("dance", 0.0, "cintura"))}},
    {"linhas": 1, "cenario": SALA, "camera": cab(1300), "callout": [call(0.1, "QUEM CONSEGUE? FAZ MAIS!", "laranja")],
     "atores": {LU: a(1300, ("lingua", 0.1), ("apontar_camera", round(d[3] * 0.4, 2)))}},
]


# ───────── 2º verso: a VIRADA — o gato pula no aquário ─────────
T = R.tempos("verso#2", [{"linhas": k} for k in (2, 1, 1, 1, 2, 1)])
d = dur(T)
tpl = round(d[2] * 0.3, 2)
R.partes["verso#2"] = [
    {"linhas": 2, "cenario": SALA, "camera": corpo(1500), "callout": [call(0.2, "MAS O GATO DA VOVÓ…", "laranja"),
                                                                     call(round(d[0] * 0.45, 2), "FICOU DE OLHO NO PEIXINHO!", "verde")],
     "objetos": {**aquario(d[0], px=(-1.0, 1.0)),
                 **gato(d[0], 1150, lado=1.0, key="gtv", depth=0.5)},
     "atores": {VO: fundo(a(500, ("wave", 0.2), ("pensar", round(d[0] * 0.5, 2)), turn=0.3, expr="joy"), 0.85)}},
    {"linhas": 1, "cenario": SALA, "camera": {"x": 1300, "y": 600, "zoom": 1.5, "zoom_fim": 1.6},
     "callout": [call(0.2, "EU QUERO DANÇAR TAMBÉM!", "rosa")],
     "objetos": {"gtv3": obj("gato", 1300, CHAO + 10, 0.65, d[1], z=3, fixo={"lado": 1.0}, lin={"rabo": (0.0, round(d[1] * 2, 2))},
                             pts={"aceno": [(0.3, 1.0), (1.0, 0.0), (1.4, 1.0)], "miau": [(0.2, 1.0), (0.6, 0.0)]})}},
    {"linhas": 1, "cenario": SALA, "camera": corpo(1500), "tremor": [round(tpl + 0.35, 2)], "flash": True,
     "callout": [call(0.1, "E PULOU NO AQUÁRIO!", "azul")],
     "objetos": {**aquario(d[2], respingo=round(tpl + 0.3, 2), px=(0.0, 0.8)),
                 "gtv4": obj("gato", 1250, CHAO + 10, 0.55, d[2], z=3, fixo={"lado": 1.0},
                             pts={"y": [(round(tpl, 2), CHAO - 420), (round(tpl + 0.3, 2), AQ_Y - 40)], "x": [(round(tpl + 0.3, 2), AQ_X)],
                                  "assusta": [(round(tpl + 0.35, 2), 1.0)]})},
     "atores": {LU: a(650, ("shock_reaction", round(tpl + 0.3, 2)), turn=0.35)}},
    R.dividida({"cenario": SALA, "camera": {"x": 1300, "y": 600, "zoom": 1.5, "zoom_fim": 1.6},
                "objetos": {"gtv5": obj("gato", 1300, CHAO + 10, 0.7, d[3], z=3, fixo={"lado": 1.0, "assusta": 1.0}, lin={"rabo": (0.0, 2.0)}),
                            **gotas(d[3], 1300, CHAO - 280)}},
               {"cenario": SALA, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LU: a(1300, ("tampar_nariz", 0.1), ("careta", round(d[3] * 0.55, 2)))}},
               linhas=1, layout="diagonal", callout=[call(0.2, "SAIU TODO MOLHADO!", "azul")]),
    R.dividida({"cenario": SALA, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "objetos": {"gtv6": obj("gato", 1100, CHAO + 10, 0.6, d[4], z=3, fixo={"lado": 1.0, "assusta": 1.0},
                                        lin={"x": (1100, 1500), "rabo": (0.0, 2.0)}),
                            **gotas(d[4], 1200, CHAO - 220, key="gt2_")}},
               {"cenario": SALA, "camera": {"x": AQ_X, "y": 340, "zoom": 1.6, "zoom_fim": 1.7},
                "objetos": {**aquario(d[4], depth=0.72, boca=(0.4, 1.0, 1.6))}},
               linhas=2, layout="vertical", callout=[call(0.2, "PINGANDO SEM PARAR…", "verde"),
                                                     call(round(d[4] * 0.5, 2), "E O PEIXE DEU RISADA!", "laranja")]),
    {"linhas": 1, "cenario": SALA, "camera": corpo(1400), "fx": ["estrelas"], "callout": [call(0.2, "GATO NÃO SABE NADAR!", "rosa")],
     "objetos": {**aquario(d[5], boca=(0.3, 0.9)),
                 "gtv7": obj("gato", 1150, CHAO + 10, 0.55, d[5], z=3, fixo={"lado": 1.0, "assusta": 1.0}, pts={"miau": [(0.6, 1.0), (1.1, 0.0)]})},
     "atores": {LA: a(650, ("laugh", 0.2), turn=0.35)}},
]


# ───────── intervalo 2 (instrumental): a vovó seca o gato; a banda; o peixinho volta ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
d1 = round(D2 * 0.26, 2)
d2 = round(D2 * 0.26, 2)
d4 = round(D2 * 0.22, 2)
d3 = round(D2 - d1 - d2 - d4, 2)
R.partes["intervalo#2"] = [
    {"seg": d1, "cenario": BAN, "camera": corpo(1300), "fx": ["coracoes"], "titulo": "a vovó seca o gato molhado",
     "objetos": {"gtb": obj("gato", 1550, CHAO + 10, 0.6, d1, z=3, fixo={"lado": -1.0, "assusta": 0.6}, pts={"assusta": [(round(d1 * 0.7, 2), 0.0)]}),
                 **gotas(d1, 1550, CHAO - 260, n=2, key="pgb")},
     "atores": {VO: a(950, ("esfregar", 0.2), turn=0.35, expr="joy")}},
    {**banda(d2, extra={VZ: a(2350, ("dance", 0.0, "balanco"), turn=-0.3, expr="joy")}), "titulo": "a banda com o vovô"},
    {"seg": d3, "cenario": SALA, "camera": corpo(1400), "fx": ["estrelas"], "titulo": "o peixinho volta pro aquário",
     "objetos": {**aquario(d3, peixe=0.0), **peixe_na_bolha(d3, 1150, 420, x1=AQ_X, y1=AQ_Y - 40, depth=0.4, key="pbv")},
     "atores": {LA: a(850, ("wave", 0.2), turn=0.35), LU: fundo(a(420, ("espreguicar", 0.0), ("dance", 1.8, "peixinho"), turn=0.3), 0.85)}},
    {"seg": d4, "cenario": MAR, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "o peixinho sonha com o fundo do mar",
     "objetos": {**peixe(d4, 700, 360, depth=0.55, x1=1500), **peixe(d4, 2000, 420, depth=0.4, x1=1600, lado=-1.0, key="px2")},
     "atores": {FM: fundo(a(1300, ("dance", 0.0, "peixinho"), turn=0.2), 0.8)}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4 + [{"seg": 0.0}])
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": SALA, "camera": cab(1300), "callout": [call(0.2, "E VOCÊ? DANÇA DE PEIXINHO?", "laranja")],
     "atores": {LU: a(1300, ("apontar_camera", 0.1))}},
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
    {"seg": 0.0, "cenario": SALA, "camera": corpo(1500), "fx": ["coracoes"], "titulo": "o gato sequinho faz as pazes com o peixinho",
     "objetos": {**aquario(d[4], boca=(0.5,)),
                 "gtf": obj("gato", 1250, CHAO + 10, 0.55, d[4], z=3, fixo={"lado": 1.0}, pts={"aceno": [(0.4, 1.0)], "miau": [(0.9, 1.0), (1.3, 0.0)]})}},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": round(min(2.6, dfim - 0.8), 2), "cenario": JARDIM, "camera": corpo(1300), "fx": ["notas"],
     "callout": [call(0.2, "DANÇA DO PEIXINHO!", "laranja"), call(1.4, "TCHAU!", "amarelo")],
     "objetos": peixe_na_bolha(2.6, 1300, 380, x1=1350, y1=340, depth=0.36, key="pbf"),
     "atores": {LA: a(700, ("wave", 0.0), turn=0.35), LU: a(1900, ("beijo", 0.1), ("wave", 1.3), turn=-0.35)}},
    {"seg": 0.0, "cenario": SALA, "camera": cab(1300), "flash": True, "fx": ["estrelas"],
     "callout": [call(0.2, "ZUM, ZUM!", "amarelo")], "titulo": "o último zum com a bochecha cheia",
     "atores": {LA: a(1300, ("zum", 0.1), **bochecha(0.9))}},
]


# ── vida no cenário: nuvens no céu, o gato em casa, o semáforo e o poste na rua ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    if cen in (RUA, CASA, CAMPO, JARDIM, PARQUE, LAGOA, PRAIA) and not any(k.startswith("nv") for k in ob):
        for i, x0 in enumerate(((300, 1700, 900, 2100)[j % 4], (1500, 600, 2000, 1100)[j % 4])):
            ob[f"nv{i}"] = obj("nuvem", x0, 240 + 50 * i, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 260)})
    if cen == CAMPO and not sb.get("tela_dividida"):
        for i, x0 in enumerate((350, 2250)):
            ob.setdefault(f"mt{i}", obj("moita", x0, CHAO + 30, 0.45, dd, z=1, lin={"onda": (0.0, round(dd, 1))}))
    if cen == RUA and not sb.get("tela_dividida") and not any(k.startswith("sem") for k in ob):   # o semáforo da esquina
        ob["sem"] = obj("semaforo", (2450, 150)[j % 2], CHAO + 20, 0.5, dd, z=1, fixo={"luz": float(j % 3)},
                        pts={"luz": [(round(dd * 0.5, 2), float((j + 1) % 3))]})
    if cen == MAR and not sb.get("tela_dividida"):                           # bolhinhas subindo no fundo do mar
        for i, x0 in enumerate((420, 2180)):
            ob.setdefault(f"bo{i}", obj("bolha", x0, 1000, 0.22, dd, z=0, fixo={"tam": 1.0}, lin={"y": (1000, 260), "balanco": (0.0, round(dd, 1))}))
    if cen in (SALA, QR, COZ) and not sb.get("tela_dividida") and not any(k.startswith(("gt", "bat", "pan", "aq")) for k in ob) \
            and len(sb.get("atores") or {}) <= 2:
        xg = (450, 2250)[j % 2]
        ob["gtf"] = obj("gato", xg, CHAO + 10, 0.42, dd, z=1, fixo={"lado": 1.0 if xg < 1300 else -1.0},
                        lin={"rabo": (0.0, round(dd * 1.5, 2))})
    if not ob:
        sb.pop("objetos", None)


for chave, planos in R.partes.items():
    k_info = chave if chave in R.info else f"{chave}#1"
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(k_info, planos))):
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), j)

R.salvar("Roteiro de 39 'Dança do Peixinho!' (take 'teste batida', 2:28, nota 4,8; série Dança do/da, letra na receita dos "
         "Fofolucos): o peixinho dourado da vovó sai do AQUÁRIO (prop novo `aquario`) numa bolha gigante e passeia pela casa; "
         "refrão = a dança (estilo novo `peixinho`: mãozinha nadando) + 'zum, zum! bochecha estufando!' (canal novo `bochecha`); "
         "ponte de comandos; a virada: o gato pula no aquário e sai pingando — 'gato não sabe nadar!'. Gerado por "
         "scripts/roteiros/ep39_danca_do_peixinho.py.")

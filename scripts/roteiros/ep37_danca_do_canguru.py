"""Roteiro verso a verso de 37 "Dança do Canguru" (take 'Dança do Canguru.wav', 2:26, 136 BPM, Ré# maior, estilo E18,
nota 4,5; série "DANÇA DO/DA ___"; trocou a Quadrilha em 29/11) → canais/laurinha/musicas/37_danca_do_canguru/roteiro.json.

A DONA CANGURU (prop novo `canguru`: pezões, rabo de mola, laço rosa e o FILHOTE na bolsa — canal `filhote`) vem lá da
Austrália (a praia) visitar a turminha e ensina a DANÇA DE PULINHO: estilo novo `canguru` (patinhas na frente do peito,
pulinho baixo — movimento B). Refrão = os passos (patinha na frente: tum, tum! pula com o bebê: tum, tum!). Ponte =
comandos (patinha, agacha, pula pra frente, pra trás devagarinho; rabo de mola BOING, soquinho no ar — canal `boxe` —,
pula bem alto, ESTÁTUA). 2º verso = a VIRADA: a Laurinha põe a MOCHILA NA FRENTE (canal novo `mochila_frente` da
personagem) pra imitar a bolsa… a mochila mexe (`mochila_mexe`) e lá de dentro sai o BEBÊ CANGURU (prop novo
`filhote_canguru`), pulando junto com ela.
Padrão da Laurinha: escala 1,7, no máximo 2 personagens grandes por plano (+ a dona Canguru), BU; movimento B.
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/ep37_danca_do_canguru.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, LA, LU, Roteiro, cab, call, corpo  # noqa: E402

R = Roteiro("laurinha/ep37-danca-do-canguru", "37_danca_do_canguru", "laurinha")
CAMPO, JARDIM, PARQUE, PRAIA, SALA, QR, CASA, SALAO = ("plano_campo", "plano_jardim", "plano_parque", "plano_praia", "plano_sala",
                                                      "plano_quarto_rosa", "plano_casa_frente", "plano_salao")
VO, VZ, MA, FO, JO, BIA, DAVI = "vovo", "vovozinho", "mamae", "formiguinha", "joaninha", "bia", "davi"
CHAO = 930
TAM_CAN = 0.62                      # a dona Canguru um pouco mais alta que a dupla (escala 1,7), cabeça no quadro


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


def canguru(d, x, depth=1.0, lado=-1.0, pula=True, alto=150, cada=0.88, x1=None, filhote=1.0, aceno=False, boxe=(),
            key="can", z=2, y=CHAO + 30, rabo=1.5, t_filhote=None):
    """a DONA CANGURU: pulinhos no ritmo (sobe e desce o y; `pulo` estica no alto), anda pulando se `x1`, acena, soquinho."""
    d = max(0.6, d)
    pts = {}
    if pula:
        ts = [round(t, 2) for t in [0.1 + cada * i for i in range(int((d - 0.3) / cada) + 1)] if t < d - 0.35]
        pts["y"] = [p for t in ts for p in ((t, y - alto * TAM_CAN * 1.3), (round(t + cada * 0.45, 2), y))]
        pts["pulo"] = [p for t in ts for p in ((t, 1.0), (round(t + cada * 0.45, 2), 0.0))]
    if boxe:
        pts["boxe"] = [p for t in boxe for p in ((round(t, 2), 1.0), (round(t + 0.3, 2), 0.0))]
    if t_filhote is not None:
        pts["filhote"] = [(round(t_filhote, 2), 1.0)]
    lin = {"rabo": (0.0, round(d * rabo, 2))}
    if aceno:
        lin["aceno"] = (0.0, round(d * 1.2, 2))
    if x1 is not None:
        lin["x"] = (x, x1)
    return {key: obj("canguru", x, y, round(depth * TAM_CAN, 3), d, z=z, fixo={"lado": lado, "filhote": 0.0 if t_filhote is not None else filhote,
                                                           "pulo": 0.0, "boxe": 0.0, "y": y}, lin=lin, pts=pts or None)}


def filhote(d, x, y, depth=0.9, lado=-1.0, pulo=1.0, sobe=None, pulos=(), aceno=False, key="fil", z=5):
    """o BEBÊ CANGURU sozinho (saindo da mochila): `sobe` = quando ele aparece; `pulos` = pulinhos."""
    pts = {}
    if sobe is not None:
        pts["pulo"] = [(round(sobe, 2), 1.0)]
    if pulos:
        pts["y"] = [p for t in pulos for p in ((round(t, 2), y - 110), (round(t + 0.35, 2), y))]
    lin = {"aceno": (0.0, round(max(0.6, d) * 1.2, 2))} if aceno else None
    return {key: obj("filhote_canguru", x, y, depth, d, z=z, fixo={"lado": lado, "pulo": 0.0 if sobe is not None else pulo, "y": y},
                     lin=lin, pts=pts or None)}


def banda(d, cen=SALA, extra=None, obj_extra=None):
    p = R.banda(cen, d, teclado=True, sax=LA, bateria=LU, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04},
                extra=extra or {})
    p["cantam"] = [LA]
    if obj_extra:
        p["objetos"].update(obj_extra)
    return p


# ───────── intro ─────────
T = R.tempos("intro#1", [{"linhas": 1}, {"linhas": 1}, {"linhas": 1}])
d = dur(T)
R.partes["intro#1"] = [
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300, 1450), "titulo": "a dança do canguru", "fx": ["estrelas"],
     "callout": [call(0.4, "DANÇA DO CANGURU!", "laranja"), call(round(d[0] * 0.6, 2), "ZUM, ZUM!", "amarelo")],
     "objetos": canguru(d[0], 2300, x1=1700, depth=0.95),
     "atores": {LA: a(800, ("wave", 0.2), turn=0.35, expr="joy")}},
    {"linhas": 1, "cenario": "danca_raios_laranja", "camera": GCAM, "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "DANÇA DO CANGURU!", "rosa")],
     "atores": {LA: g(640, ("dance", 0.0, "canguru"), turn=0.25) | {"depth": 1.05}, LU: g(1280, ("dance", 0.1, "canguru"), turn=-0.25) | {"depth": 1.05}}},
    {"linhas": 1, "cenario": JARDIM, "camera": BU(1300), "callout": [call(0.1, "LAURINHA E LUISINHO!", "roxo")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("cheguei", 0.2), turn=-0.35)}},
]


# ───────── 1º verso: a visita da Austrália ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": PRAIA, "camera": corpo(1300, 1500), "callout": [call(0.2, "LÁ DA AUSTRÁLIA…", "azul")],
     "objetos": canguru(d[0], 700, x1=1900, lado=1.0, depth=0.95),
     "atores": {LU: fundo(a(2250, ("espreguicar", 0.2), turn=-0.3), 0.75)}},
    {"linhas": 1, "cenario": CASA, "camera": corpo(1300), "callout": [call(0.2, "UMA AMIGA, DE VISITA!", "verde")],
     "objetos": canguru(d[1], 1800, depth=0.95, aceno=True, pula=False),
     "atores": {LA: a(850, ("wave", 0.1), turn=0.35, expr="joy")}},
    {"linhas": 1, "cenario": CASA, "camera": {"x": 1600, "y": 470, "zoom": 1.35, "zoom_fim": 1.42}, "fx": ["coracoes"],
     "callout": [call(0.2, "A DONA CANGURU!", "rosa")],
     "objetos": canguru(d[2], 1600, depth=0.95, aceno=True, pula=False, key="can2")},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300, 1450), "callout": [call(0.2, "PULANDO TODA BONITA!", "laranja")],
     "objetos": canguru(d[3], 700, x1=1500, lado=1.0, depth=0.9, alto=190),
     "atores": {LU: a(2050, ("look_around", 0.1), turn=-0.35, expr="surprised")}},
    {"linhas": 1, "cenario": JARDIM, "camera": {"x": 1300, "y": 640, "zoom": 2.0, "zoom_fim": 2.15}, "callout": [call(0.2, "NA BOLSINHA DA BARRIGA…", "roxo")],
     "objetos": canguru(d[4], 1300, depth=0.95, pula=False, t_filhote=round(d[4] * 0.55, 2), key="can3")},
    R.dividida({"cenario": JARDIM, "camera": {"x": 1300, "y": 640, "zoom": 2.1, "zoom_fim": 2.2},
                "objetos": canguru(d[5], 1300, depth=0.95, pula=False, key="can4")},
               {"cenario": JARDIM, "camera": {"x": 1300, "y": 520, "zoom": 1.6, "zoom_fim": 1.68},
                "atores": {LA: a(1300, ("fofinho", 0.1), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.2, "UM FILHOTE MIUDINHO!", "amarelo")]),
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300), "callout": [call(0.2, "E ENSINOU PRA TURMINHA…", "verde")],
     "objetos": canguru(d[6], 1750, depth=0.95, key="can5"),
     "atores": {FO: fundo(a(450, ("look_around", 0.1), turn=0.35)), JO: fundo(a(1150, ("bacana", 0.2), turn=0.35))}},
    {"linhas": 1, "cenario": SALAO, "camera": corpo(1300), "fx": ["estrelas"], "callout": [call(0.2, "UMA DANÇA DE PULINHO!", "laranja")],
     "objetos": canguru(d[7], 1750, depth=0.9, key="can6"),
     "atores": {LA: a(850, ("dance", 0.0, "canguru"), turn=0.35)}},
]


# ───────── refrão: dança do canguru! patinha na frente: tum, tum! pula com o bebê: tum, tum! ─────────
REF = {
    1: dict(casa=CAMPO, trio=("danca_xadrez_laranja", (LA, FO, LU)), close=(LA, JARDIM), divide=(LU, PARQUE)),
    2: dict(casa=PARQUE, trio=("danca_bolinhas_rosa", (LU, JO, LA)), close=(LU, SALA), divide=(LA, QR)),
    3: dict(casa=PRAIA, trio=("danca_raios_azul", (LA, VO, LU)), close=(LA, CASA), divide=(LU, JARDIM)),
}


def refrao(n):
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 2}] * (linhas // 2))
    out = []
    cfg = REF[n]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tp = em(t0, versos, "pula", default=round(dd * 0.55, 2))
        cal = [call(0.1, "DANÇA DO CANGURU!", "laranja"),
               call(round(tp, 2), "PATINHA NA FRENTE: TUM, TUM!" if i % 2 == 0 else "PULA COM O BEBÊ: TUM, TUM!", "rosa")]
        if i % 4 == 0:                                     # a dupla dança com a dona Canguru no meio, atrás
            out.append({"linhas": 2, "cenario": cfg["casa"], "camera": corpo(1300), "fx": ["notas"], "callout": cal,
                        "objetos": canguru(dd, 1300, depth=0.78, key=f"canr{n}", z=1),
                        "atores": {LA: a(700, ("dance", 0.0, "canguru"), turn=0.3), LU: a(1900, ("dance", 0.05, "canguru"), turn=-0.3)}})
        elif i % 4 == 1:                                   # o trio no fundo colorido
            cen, trio = cfg["trio"]
            out.append({"linhas": 2, "cenario": cen, "camera": GCAM, "fx": ["estrelas"], "flash": n == 1, "callout": cal,
                        "atores": {c: g(x, ("dance", 0.05 * j, "canguru" if c in (LA, LU) else "pulinho"), turn=tv_)
                                   | ({"expr": "joy"} if c in (VO, VZ) else {})
                                   for j, (c, x, tv_) in enumerate(zip(trio, (380, 960, 1540), (0.2, 0.0, -0.2)))}})
        elif i % 4 == 2:                                   # a patinha de pertinho × a dona Canguru pulando
            q, cen = cfg["divide"]
            out.append(R.dividida({"cenario": cen, "camera": {"x": 1300, "y": 560, "zoom": 1.45, "zoom_fim": 1.52},
                                   "atores": {q: a(1300, ("dance", 0.0, "canguru"))}},
                                  {"cenario": cen, "camera": {"x": 1300, "y": 520, "zoom": 1.25, "zoom_fim": 1.32},
                                   "objetos": canguru(dd, 1300, depth=0.9, key=f"cand{n}")},
                                  linhas=2, layout="vertical", callout=cal))
        else:                                              # "pula com o bebê!" falando com a criança
            q, cen = cfg["close"]
            out.append({"linhas": 2, "cenario": cen, "camera": cab(1300), "fx": ["estrelas"],
                        "callout": [call(round(tp, 2), "PULA COM O BEBÊ: TUM, TUM!", "rosa")],
                        "atores": {q: a(1300, ("dance", 0.0, "canguru"), ("apontar_camera", round(max(0.3, tp - 0.1), 2)))}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 4.6}, {"seg": 4.2}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": BU(1300), "callout": [call(0.2, "BORA, TURMINHA!", "laranja")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("cheguei", 0.3), turn=-0.35)}},
    {"linhas": 1, "cenario": "danca_bolinhas_amarelo", "camera": GCAM, "fx": ["estrelas"], "callout": [call(0.1, "LAURINHA E LUISINHO!", "roxo")],
     "atores": {LA: g(640, ("wave", 0.1), turn=0.25) | {"depth": 1.05}, LU: g(1280, ("wave", 0.2), turn=-0.25) | {"depth": 1.05}}},
    {**banda(max(0.6, d[2]), obj_extra=canguru(d[2], 2380, depth=0.72, key="canb2", z=1)), "titulo": "a banda com a dona Canguru"},
    {"seg": max(0.6, d[3]), "cenario": PARQUE, "camera": corpo(1300), "fx": ["notas"], "titulo": "a dona Canguru ensina o soquinho",
     "objetos": canguru(d[3], 1750, depth=0.95, pula=False, boxe=(0.4, 1.2, 2.0, 2.8), key="can7"),
     "atores": {LU: a(850, ("shake_fist", 0.5), turn=0.35, expr="joy")}},
    {"seg": max(0.6, d[4]), "cenario": SALAO, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "o salão pulando",
     "objetos": canguru(d[4], 1300, depth=0.85, key="can8", z=1),
     "atores": {BIA: fundo(a(650, ("dance", 0.0, "pulinho"), ("lingua", 2.2), turn=0.3)),
                DAVI: fundo(a(1950, ("dance", 0.1, "pulinho"), ("sorriso", 2.0), turn=-0.3))}},
]


# ───────── ponte: os comandos da dança ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4 + [{"linhas": 2}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}])
d = dur(T)
tal = em(T[6][0], T[6][2], "alto", default=round(d[6] * 0.4, 2))
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": cab(1300), "callout": [call(0.1, "PATINHA NA FRENTE!", "rosa")],
     "atores": {LA: a(1300, ("dance", 0.0, "canguru"))}},
    {"linhas": 1, "cenario": PARQUE, "camera": corpo(1300), "callout": [call(0.1, "AGACHA BEM BAIXINHO!", "verde")],
     "atores": {LU: a(950, ("dance", 0.0, "agacha"), turn=0.3), JO: fundo(a(1800, ("dance", 0.1, "agacha"), turn=-0.3))}},
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300, 1500), "callout": [call(0.1, "PULA PRA FRENTE…", "laranja")],
     "objetos": canguru(d[2], 1000, x1=1600, lado=1.0, depth=0.9, key="canp2")},
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300, 1150), "callout": [call(0.1, "E PRA TRÁS, DEVAGARINHO!", "azul")],
     "atores": {LA: anda(a(1500, turn=0.35), 1100, d[3], como="sneak"), JO: fundo(a(2050, ("slip", 0.4), turn=-0.3))}},
    R.dividida({"cenario": SALA, "camera": {"x": 1300, "y": 560, "zoom": 1.45, "zoom_fim": 1.52},
                "atores": {LU: a(1300, ("cheguei", 0.0), ("dance", round(d[4] * 0.4, 2), "pulinho"))}},
               {"cenario": JARDIM, "camera": {"x": 1300, "y": 600, "zoom": 1.15, "zoom_fim": 1.22},
                "objetos": canguru(d[4], 1300, depth=0.9, rabo=6.0, cada=0.5, alto=120, key="canp4")},
               linhas=2, layout="diagonal", callout=[call(0.1, "E MAIS!", "verde"), call(round(d[4] * 0.4, 2), "RABO DE MOLA: BOING!", "amarelo")]),
    {"linhas": 1, "cenario": PARQUE, "camera": BU(1350), "fx": ["estrelas"], "callout": [call(0.1, "SOQUINHO NO AR!", "vermelho")],
     "objetos": canguru(d[5], 1750, depth=0.9, pula=False, boxe=(0.15, 0.7, 1.25), key="canp5"),
     "atores": {LA: a(950, ("shake_fist", 0.1), turn=0.35)}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300), "fx": ["estrelas"], "callout": [call(round(tal, 2), "PULA BEM ALTO…", "laranja")],
     "objetos": canguru(d[6], 1750, depth=0.9, alto=260, cada=1.0, key="canp6"),
     "atores": {LU: a(850, ("jump", round(tal, 2), 200), turn=0.35)}},
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300), "flash": True, "fx": ["estrelas"], "callout": [call(0.3, "ESTÁTUA, SEM PISCAR!", "roxo")],
     "objetos": canguru(d[7], 1300, depth=0.85, pula=False, boxe=(0.2,), key="canp7", z=1),
     "atores": {LA: a(700, ("estatua", 0.2), turn=0.3, expr="sly"), LU: a(1900, ("estatua", 0.25), turn=-0.3, expr="sly")}},
]


# ───────── 2º verso: a VIRADA — a mochila na frente… e o bebê canguru lá dentro ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
tbb = em(T[6][0], T[6][2], "canguru", default=round(d[6] * 0.3, 2))
MF = {"pose": {"mochila_frente": 1.0}}


def mexe(dd):
    return {"pose": {"mochila_frente": 1.0, "mochila_mexe": 0.0},
            "keys": [{"t": 0.0, "pose": {"mochila_mexe": 0.0}, "ease": "step"},
                     {"t": round(max(0.6, dd) - 0.05, 2), "pose": {"mochila_mexe": round(dd * 1.4, 2)}, "ease": "linear"}]}


R.partes["verso#2"] = [
    {"linhas": 1, "cenario": QR, "camera": corpo(1300), "callout": [call(0.2, "PEGUEI MINHA MOCHILA…", "roxo")],
     "objetos": {"moc": obj("mochila", 1700, CHAO + 20, 0.55, d[0], z=3, fixo={"cai": 1.0, "cor": 1.0})},
     "atores": {LA: a(1250, ("pensar", 0.0), ("take", round(d[0] * 0.55, 2)), turn=0.35)}},
    {"linhas": 1, "cenario": QR, "camera": BU(1300), "callout": [call(0.2, "PUS NA FRENTE, PRA BRINCAR!", "rosa")],
     "atores": {LA: a(1300, ("por_mochila", 0.1), **MF)}},
    R.dividida({"cenario": QR, "camera": {"x": 1300, "y": 560, "zoom": 1.45, "zoom_fim": 1.52},
                "atores": {LA: a(1300, ("dance", 0.0, "canguru"), **MF)}},
               {"cenario": CAMPO, "camera": {"x": 1300, "y": 520, "zoom": 1.25, "zoom_fim": 1.32},
                "objetos": canguru(d[2], 1300, depth=0.9, key="canv2")},
               linhas=1, layout="diagonal", callout=[call(0.2, "IGUAL À DONA CANGURU!", "laranja")]),
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300), "fx": ["notas"], "callout": [call(0.2, "E COMECEI A PULAR!", "verde")],
     "atores": {LA: a(1300, ("dance", 0.0, "pulinho"), **MF)}},
    {"linhas": 1, "cenario": CAMPO, "camera": cab(950), "tremor": [0.3, 0.8], "callout": [call(0.3, "MAS A MOCHILA MEXEU…", "roxo")],
     "atores": {LA: a(950, ("look_around", 0.1), expr="surprised", **mexe(d[4]))}},
    {"linhas": 1, "cenario": CAMPO, "camera": {"x": 1300, "y": 640, "zoom": 1.45, "zoom_fim": 1.55},
     "callout": [call(0.2, "TINHA ALGUÉM LÁ DENTRO!", "azul")],
     "objetos": filhote(d[5], 1330, 820, depth=0.42, sobe=round(d[5] * 0.6, 2), key="fil1", z=5),
     "atores": {LA: a(1300, ("shock_reaction", 0.2), **mexe(d[5]))}},
    {"linhas": 1, "cenario": CAMPO, "camera": BU(1650), "flash": True, "fx": ["coracoes"], "tremor": [round(tbb, 2)],
     "callout": [call(round(tbb, 2), "O BEBÊ CANGURU!", "rosa")],
     "objetos": filhote(d[6], 1680, 820, depth=0.42, aceno=True, key="fil2", z=5),
     "atores": {LA: a(1650, ("laugh", 0.2), **MF)}},
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300), "fx": ["estrelas"], "callout": [call(0.2, "PULANDO JUNTO DE MIM!", "laranja")],
     "objetos": filhote(d[7], 1700, CHAO + 30, depth=0.9, pulos=(0.1, 0.7, 1.3), key="fil3", z=4),
     "atores": {LA: a(1050, ("dance", 0.0, "pulinho"), turn=0.35, **MF)}},
]


# ───────── intervalo 2 (instrumental): o bebê volta pra bolsa e todo mundo dança ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
d1 = round(D2 * 0.36, 2)
d2 = round(D2 * 0.32, 2)
d3 = round(D2 - d1 - d2, 2)
R.partes["intervalo#2"] = [
    {"seg": d1, "cenario": CAMPO, "camera": corpo(1300), "fx": ["coracoes"], "titulo": "o bebê volta pra bolsa da mamãe",
     "objetos": canguru(d1, 1750, depth=0.95, pula=False, aceno=True, t_filhote=round(d1 * 0.5, 2), key="can9"),
     "atores": {LA: a(900, ("laugh", 0.3), turn=0.35, **MF)}},
    {**banda(d2, obj_extra=canguru(d2, 2380, depth=0.72, key="canb3", z=1)), "titulo": "a banda com a dona Canguru"},
    {"seg": d3, "cenario": PRAIA, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "a dança do canguru na praia",
     "objetos": canguru(d3, 1300, depth=0.85, key="can10", z=1),
     "atores": {LA: a(650, ("dance", 0.0, "canguru"), turn=0.3), LU: a(1950, ("beber", 0.2), ("dance", 2.0, "canguru"), turn=-0.3, segura="suco")}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": cab(1300), "callout": [call(0.2, "E VOCÊ? PULA IGUAL CANGURU?", "laranja")],
     "atores": {LA: a(1300, ("apontar_camera", 0.1))}},
    {"linhas": 1, "cenario": "danca_raios_verde", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {BIA: g(640, ("bacana", 0.2), turn=0.2) | {"depth": 1.0}}},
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
    {"linhas": 1, "seg": 3.0, "cenario": CAMPO, "camera": BU(1300), "fx": ["coracoes"], "titulo": "o abraço com a dona Canguru",
     "objetos": canguru(3.0, 1300, depth=0.8, pula=False, aceno=True, key="can11", z=1),
     "atores": {LA: a(800, ("abraco", 0.1), turn=0.35), LU: a(1800, ("abraco", 0.15), turn=-0.35)}},
    {"seg": 2.6, "cenario": CAMPO, "camera": corpo(1300), "fx": ["notas"],
     "callout": [call(0.2, "DANÇA DO CANGURU!", "laranja"), call(1.3, "TCHAU!", "amarelo")],
     "objetos": canguru(2.6, 1300, depth=0.8, key="can12", z=1, aceno=True),
     "atores": {LA: fundo(a(560, ("wave", 0.0), turn=0.3)), LU: fundo(a(2040, ("wave", 0.1), turn=-0.3))}},
    {"seg": round(dfim - 5.6, 2), "cenario": CAMPO, "camera": {"x": 1300, "y": 520, "zoom": 1.35, "zoom_fim": 1.5}, "flash": True,
     "callout": [call(0.2, "TUM, TUM!", "vermelho")], "titulo": "o tchau da dona Canguru e do filhote",
     "objetos": canguru(dfim - 5.6, 1300, depth=0.9, aceno=True, key="can13")},
]


# ── vida no cenário: nuvens no céu, o gato em casa, borboletas no jardim ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    if cen in (CAMPO, JARDIM, PARQUE, PRAIA, CASA) and not any(k.startswith("nv") for k in ob):
        for i, x0 in enumerate(((300, 1700, 900, 2100)[j % 4], (1500, 600, 2000, 1100)[j % 4])):
            ob[f"nv{i}"] = obj("nuvem", x0, 240 + 50 * i, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 260)})
    if cen in (SALA, QR, SALAO) and not sb.get("tela_dividida") and not any(k.startswith("gt") for k in ob) \
            and len(sb.get("atores") or {}) <= 2 and "bat" not in ob:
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

R.salvar("Roteiro de 37 'Dança do Canguru' (take inteiro, 2:26, E18, nota 4,5; série Dança do/da): a dona Canguru (prop novo "
         "`canguru`, com o filhote na bolsa) vem da Austrália e ensina a dança de pulinho (estilo novo `canguru`); ponte de "
         "comandos (rabo de mola, soquinho — `boxe` —, estátua); a virada: a Laurinha põe a mochila na frente (`mochila_frente`), "
         "a mochila mexe e sai o bebê canguru (`filhote_canguru`). Gerado por scripts/roteiros/ep37_danca_do_canguru.py.")

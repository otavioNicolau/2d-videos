"""Roteiro verso a verso de 35 "Banda da Turminha" (take 'Banda da Turminha.wav', 2:47, 136 BPM, Fá maior, estilo E18, nota 4,9;
letra 5 a 8 anos na RECEITA das letras do Fofolucos, rimas reescritas 27/11) → canais/laurinha/musicas/35_banda_da_turminha/roteiro.json.

Dia de CHUVA (gotinhas na janela, o Luisinho volta da rua de sombrinha): ninguém brinca lá fora… o Luisinho tem uma ideia,
pega PANELA e COLHER (itens novos `colher`; a panela é o `panelao` sem fogo, pequenininho), a Laurinha o PENTE e a
GARRAFINHA, e chamam a turma: nasce a BANDA DA TURMINHA, que MARCHA pela casa (sala, cozinha, quarto). Refrão = marcha e
"toca você também!" (a panela-tambor × quem toca, tela dividida). Ponte = música com o corpo (`tocar` barriga, palmas,
pezinho, dedinho, joelho, rapidinho… e ESTÁTUA!). 2º verso = a VIRADA: a vovó traz o BALDE, o vovô a PENEIRA (item novo),
a banda cresce pela casa inteira… e o GATO, sem querer, pisa no TECLADO — plim! — "gatinho, toca pra mim!".
Padrão da Laurinha desde a 33: escala 1,7, no máximo 2 personagens grandes por plano, trio um passo atrás, BU; movimento B
(26/11): pés no chão, danças largas, menos pulos, "zum!".
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/ep35_banda_da_turminha.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, LA, LU, Roteiro, cab, call, corpo  # noqa: E402

R = Roteiro("laurinha/ep35-banda-da-turminha", "35_banda_da_turminha", "luisinho")
SALA, COZ, QUARTO, RUA, CASA, CAMPO = "plano_sala", "plano_cozinha", "plano_quarto_azul", "plano_rua", "plano_casa_frente", "plano_campo"
VO, VZ, MA, FO, JO = "vovo", "vovozinho", "mamae", "formiguinha", "joaninha"
CHAO = 930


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


def panela(d, x=1300, y=CHAO + 20, depth=0.3, treme=True, key="pan", z=4):
    """a PANELA-TAMBOR (o panelão sem fogo, pequenininho): treme a cada batida."""
    return {key: obj("panelao", x, y, depth, d, z=z, fixo={"tampa": 0.0, "cheio": 0.0, "fogo": 0.0, "ploc": 0.0, "chama": 0.0},
                     lin={"treme": (0.0, round(max(0.6, d) * 2.2, 2))} if treme else None)}


def chuva(d, n=2, j=0, x0=900):
    """NUVENS DE CHUVA (cinza, chovendo) passando no céu — o dia de chuva."""
    return {f"nc{i}": obj("nuvem", x0 + 600 * i + 120 * (j % 2), 360 + 40 * (i % 2), 0.6, d, z=1,
                          fixo={"cara": 1.0, "cinza": 1.0, "chove": 1.0},
                          lin={"queda": (0.0, round(max(0.6, d) * 2.0, 2)), "x": (x0 + 600 * i, x0 + 600 * i + 160)})
            for i in range(n)}


def teclado(d, x=1500, tocando=True, key="tec"):
    return {key: obj("teclado_inst", x, 940, 0.55, d, z=3, lin={"tecla": (0.0, round(max(0.6, d) * 2, 1))} if tocando else None)}


def gato(d, x, y=CHAO + 30, depth=0.7, z=4, lado=-1.0, miau=(), aceno=(), key="gato", pulos=()):
    pts = {"miau": [p for t in miau for p in ((round(t, 2), 1.0), (round(t + 0.4, 2), 0.0))]} if miau else {}
    if aceno:
        pts["aceno"] = [(round(t, 2), 1.0) for t in aceno]
    if pulos:
        pts["y"] = [p for t in pulos for p in ((round(t, 2), y - 140), (round(t + 0.3, 2), y))]
    return {key: obj("gato", x, y, depth, d, z=z, fixo={"lado": lado, "y": y}, lin={"rabo": (0.0, round(max(0.6, d) * 1.5, 2))},
                     pts=pts or None)}


def banda(d, cen=SALA, extra=None):
    """a banda da turminha toca EM CASA, na sala (dia de chuva): Laurinha no teclado, Luisinho na bateria."""
    p = R.banda(cen, d, teclado=True, sax=LA, bateria=LU, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04},
                extra=extra or {VO: fundo(a(2400, ("dance", 0.0, "balanco"), turn=-0.3, expr="joy"))})
    p["cantam"] = [LU]
    return p


def em(t0, versos, *alvos, default=0.4):
    return R.tp(t0, versos, *alvos, default=default)


CAM_PANELA = {"x": 1300, "y": 700, "zoom": 1.9, "zoom_fim": 2.05}


# ───────── intro ─────────
T = R.tempos("intro#1", [{"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 0.0}])
d = dur(T)
R.partes["intro#1"] = [
    {"linhas": 1, "cenario": SALA, "camera": corpo(1300), "titulo": "a banda da turminha", "fx": ["notas"],
     "callout": [call(0.4, "BANDA DA TURMINHA!", "laranja"), call(round(d[0] * 0.6, 2), "ZUM, ZUM!", "amarelo")],
     "objetos": panela(d[0], x=1300),
     "atores": {LA: a(700, ("dance", 0.0, "marcha"), turn=0.3, segura="pente"), LU: a(1900, ("dance", 0.1, "marcha"), turn=-0.3, segura="colher")}},
    {"linhas": 1, "cenario": SALA, "camera": BU(1300), "fx": ["notas"], "callout": [call(0.2, "TUM, TUM!", "vermelho")],
     "objetos": panela(d[1], x=1500, depth=0.36),
     "atores": {LU: a(1100, ("dance", 0.0, "bracos"), turn=0.35, segura="colher")}},
    {"linhas": 1, "cenario": "danca_raios_amarelo", "camera": GCAM, "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "LAURINHA E LUISINHO!", "roxo")],
     "atores": {LA: g(640, ("wave", 0.1), turn=0.25) | {"depth": 1.05}, LU: g(1280, ("wave", 0.2), turn=-0.25) | {"depth": 1.05}}},
    {**banda(max(0.6, d[3])), "titulo": "a banda na sala"},
]


# ───────── 1º verso: a chuva, a ideia e a banda de coisas de casa ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
tid = em(T[2][0], T[2][2], "ideia", default=round(d[2] * 0.6, 2))
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": CASA, "camera": corpo(1300), "callout": [call(0.3, "CHOVEU A TARDE INTEIRA…", "azul")],
     "objetos": {**chuva(d[0], 2, 0, x0=800), "pc": obj("poca", 1650, CHAO + 30, 0.45, d[0], z=1, pts={"splash": [(round(d[0] * 0.5, 2), 1.0)]})}},
    {"linhas": 1, "cenario": RUA, "camera": corpo(1300, 1500), "callout": [call(0.2, "NINGUÉM BRINCOU LÁ FORA!", "roxo")],
     "objetos": {**chuva(d[1], 2, 1, x0=700), "pc": obj("poca", 1700, CHAO + 30, 0.45, d[1], z=1, pts={"splash": [(round(d[1] * 0.6, 2), 1.0)]})},
     "atores": {LU: anda(a(800, turn=0.4, expr="sad", segura="sombrinha"), 1500, d[1])}},
    {"linhas": 1, "cenario": SALA, "camera": cab(1300), "fx": ["estrelas"], "callout": [call(round(tid, 2), "UMA IDEIA!", "amarelo")],
     "atores": {LU: a(1300, ("pensar", 0.0), ("cheguei", round(max(0.4, tid), 2)), expr="sly")}},
    R.dividida({"cenario": SALA, "camera": {"x": 1300, "y": 520, "zoom": 1.6, "zoom_fim": 1.68},
                "atores": {LU: a(1300, ("apontar_camera", 0.1))}},
               {"cenario": SALA, "camera": {"x": 1300, "y": 520, "zoom": 1.6, "zoom_fim": 1.68},
                "atores": {LA: a(1300, ("zum", round(d[3] * 0.4, 2)), expr="joy")}},
               linhas=1, layout="diagonal", callout=[call(0.1, "VAMOS FAZER UMA BANDA AGORA!", "laranja")]),
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "callout": [call(0.2, "PEGOU PANELA E COLHER…", "vermelho")],
     "objetos": panela(d[4], x=1600, depth=0.34),
     "atores": {LU: a(1050, ("take", 0.2), ("dance", round(d[4] * 0.5, 2), "bracos"), turn=0.35, segura="colher")}},
    {"linhas": 1, "cenario": COZ, "camera": BU(1300), "callout": [call(0.2, "UM PENTE E UMA GARRAFINHA!", "rosa")],
     "atores": {LA: a(1300, ("dance", 0.0, "cintura"), expr="joy", segura="pente", segura_f="garrafinha")}},
    {"linhas": 1, "cenario": CASA, "camera": corpo(1300), "callout": [call(0.2, "E CHAMOU TODO MUNDO!", "verde")],
     "objetos": chuva(d[6], 2, 2, x0=1300),
     "atores": {LU: a(750, ("wave", 0.1), turn=0.35, segura="colher"),
                FO: fundo(anda(a(2400, turn=-0.4, expr="joy"), 1650, d[6], como="run")),
                JO: fundo(anda(a(2600, turn=-0.4, expr="joy"), 2050, d[6], como="run", t0=0.2))}},
    {"linhas": 1, "cenario": SALA, "camera": corpo(1300), "fx": ["notas"], "callout": [call(0.2, "VEM TOCAR, TURMINHA!", "laranja")],
     "objetos": panela(d[7], x=1300, depth=0.3),
     "atores": {LA: a(700, ("dance", 0.0, "marcha"), turn=0.3, segura="pente"), FO: fundo(a(1900, ("dance", 0.1, "festa"), turn=-0.3))}},
]


# ───────── refrão: banda da turminha! marcha, marcha, vem! toca você também! ─────────
REF = {
    1: dict(casa=SALA, trio=("danca_xadrez_laranja", (LA, FO, LU)), tocador=(LU, SALA), close=(LA, SALA)),
    2: dict(casa=COZ, trio=("danca_bolinhas_rosa", (LU, JO, LA)), tocador=(LA, COZ), close=(LU, QUARTO)),
    3: dict(casa=QUARTO, trio=("danca_raios_azul", (LA, VO, LU)), tocador=(VZ, SALA), close=(LA, CASA)),
}


def refrao(n):
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 2}] * (linhas // 2))
    out = []
    cfg = REF[n]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tv = em(t0, versos, "toca", default=round(dd * 0.55, 2))
        if i % 4 == 0:                                     # a banda MARCHA pela casa
            out.append({"linhas": 2, "cenario": cfg["casa"], "camera": corpo(1200, 1450), "fx": ["notas"],
                        "callout": [call(0.1, "BANDA DA TURMINHA!", "laranja"), call(round(tv, 2), "MARCHA, MARCHA, VEM!", "verde")],
                        "objetos": gato(dd, 450, depth=0.6, lado=1.0, key="gt0") if n == 3 else {},
                        "atores": {LA: anda(a(700, turn=0.4, segura="pente"), 1100, dd, como="walk"),
                                   LU: anda(a(1500, turn=0.4, segura="colher"), 1900, dd, como="walk")}})
        elif i % 4 == 1:                                   # a marcha no fundo colorido
            cen, trio = cfg["trio"]
            out.append({"linhas": 2, "cenario": cen, "camera": GCAM, "fx": ["notas"], "flash": n == 1,
                        "callout": [call(0.1, "BANDA DA TURMINHA!", "laranja"), call(round(tv, 2), "TOCA VOCÊ TAMBÉM!", "rosa")],
                        "atores": {c: g(x, ("dance", 0.05 * j, st), turn=tv_) | ({"expr": "joy"} if c in (VO, VZ) else {})
                                   for j, (c, x, tv_, st) in enumerate(zip(trio, (380, 960, 1540), (0.2, 0.0, -0.2), ("marcha", "festa", "marcha")))}})
        elif i % 4 == 2:                                   # a PANELA-TAMBOR × quem toca (tela dividida)
            q, cen = cfg["tocador"]
            out.append(R.dividida({"cenario": cen, "camera": {"x": 1300, "y": 560, "zoom": 1.45, "zoom_fim": 1.52},
                                   "atores": {q: a(1300, ("dance", 0.0, "bracos"), segura="colher", **({"expr": "joy"} if q == VZ else {}))}},
                                  {"cenario": cen, "camera": CAM_PANELA, "objetos": panela(dd, x=1300, depth=0.5, key="pan2")},
                                  linhas=2, layout="vertical",
                                  callout=[call(0.1, "TUM, TUM, TUM!", "vermelho"), call(round(tv, 2), "TOCA VOCÊ TAMBÉM!", "rosa")]))
        else:                                              # "toca você também!" de pertinho, falando com a criança
            q, cen = cfg["close"]
            out.append({"linhas": 2, "cenario": cen, "camera": cab(1300), "fx": ["estrelas"],
                        "callout": [call(round(tv, 2), "TOCA VOCÊ TAMBÉM!", "rosa")],
                        "atores": {q: a(1300, ("dance", 0.0, "marcha"), ("apontar_camera", round(max(0.3, tv - 0.1), 2)))}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 2}, {"seg": 4.5}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 2, "cenario": SALA, "camera": BU(1300), "callout": [call(0.2, "ZUM, ZUM, QUE MASSA!", "laranja")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("cheguei", 0.4), turn=-0.35)}},
    {**banda(max(0.6, d[1])), "titulo": "a banda na sala"},
    {"seg": max(0.6, d[2]), "cenario": SALA, "camera": BU(1300), "titulo": "o gato vem ver a banda",
     "objetos": {**gato(d[2], 1650, aceno=(0.6,), miau=(1.4,)), **panela(d[2], x=1150, depth=0.3, key="pan3")},
     "atores": {LU: a(900, ("dance", 0.0, "bracos"), turn=0.35, segura="colher")}},
]


# ───────── ponte: música com o corpo ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4 + [{"linhas": 2}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}])
d = dur(T)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": SALA, "camera": BU(1300), "callout": [call(0.1, "BATE NA BARRIGA: TUM, TUM!", "vermelho")],
     "atores": {LU: a(1300, ("tocar", 0.1, "barriga"))}},
    {"linhas": 1, "cenario": "danca_bolinhas_amarelo", "camera": GCAM, "fx": ["estrelas"], "callout": [call(0.1, "BATE PALMA: PLÁ, PLÁ!", "laranja")],
     "atores": {LA: g(960, ("dance", 0.0, "palmas")) | {"depth": 1.1}}},
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "callout": [call(0.1, "BATE O PÉ NO CHÃO: PÁ, PÁ!", "verde")],
     "atores": {LU: a(900, ("dance", 0.0, "pezinho"), turn=0.3), VO: fundo(a(1900, ("dance", 0.1, "pezinho"), turn=-0.3, expr="joy"))}},
    {"linhas": 1, "cenario": "danca_raios_laranja", "camera": GCAM, "fx": ["notas"], "callout": [call(0.1, "TODO MUNDO JUNTO… JÁ!", "roxo")],
     "atores": {LA: g(560, ("dance", 0.0, "festa"), turn=0.2), FO: g(960, ("dance", 0.05, "festa")), LU: g(1360, ("dance", 0.1, "festa"), turn=-0.2)}},
    {"linhas": 2, "cenario": SALA, "camera": BU(1300), "callout": [call(0.1, "E MAIS!", "verde"), call(round(d[4] * 0.4, 2), "ESTALA O DEDINHO: TIC, TIC!", "azul")],
     "atores": {LA: a(1300, ("cheguei", 0.1), ("bacana", round(d[4] * 0.45, 2)), expr="joy")}},
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1300), "callout": [call(0.1, "BATE NO JOELHO: TÁ, TÁ!", "laranja")],
     "atores": {LU: a(900, ("tocar", 0.05, "joelho"), turn=0.3), JO: fundo(a(1900, ("tocar", 0.1, "joelho"), turn=-0.3))}},
    R.dividida({"cenario": SALA, "camera": {"x": 1300, "y": 560, "zoom": 1.45, "zoom_fim": 1.52},
                "atores": {LA: a(1300, ("dance", 0.0, "twist"))}},
               {"cenario": COZ, "camera": {"x": 1300, "y": 560, "zoom": 1.45, "zoom_fim": 1.52},
                "atores": {LU: a(1300, ("dance", 0.0, "twist"))}},
               linhas=1, layout="vertical", callout=[call(0.1, "AGORA BEM RAPIDINHO…", "roxo")]),
    {"linhas": 1, "cenario": SALA, "camera": corpo(1300), "fx": ["estrelas"], "callout": [call(0.3, "E PARA! ESTÁTUA JÁ!", "vermelho")],
     "objetos": gato(d[7], 1300, depth=0.55, miau=(0.6,), key="gt9"),
     "atores": {LA: a(700, ("estatua", 0.2), turn=0.3, expr="sly"), LU: a(1900, ("estatua", 0.25), turn=-0.3, expr="sly")}},
]


# ───────── 2º verso: a VIRADA — o balde, a peneira e o gato tecladista ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
tpl = em(T[5][0], T[5][2], "plim", default=round(d[5] * 0.6, 2))
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300, 1450), "callout": [call(0.2, "A VOVÓ TROUXE UM BALDE!", "azul")],
     "objetos": {"bal": obj("baldinho", 1650, CHAO + 20, 0.6, d[0], z=4, fixo={"cheio": 0.0, "vira": 1.0})},
     "atores": {VO: anda(a(900, turn=0.4, expr="joy"), 1350, d[0])}},
    {"linhas": 1, "cenario": COZ, "camera": BU(1300), "callout": [call(0.2, "O VOVÔ, UMA PENEIRA!", "laranja")],
     "atores": {VZ: a(1300, ("dance", 0.0, "balanco"), expr="joy", segura="peneira")}},
    {"linhas": 1, "cenario": SALA, "camera": corpo(1200, 1500), "fx": ["notas"], "callout": [call(0.2, "E A BANDA FOI CRESCENDO…", "verde")],
     "objetos": {"bal": obj("baldinho", 2150, CHAO + 20, 0.5, d[2], z=4, fixo={"cheio": 0.0, "vira": 1.0}), **panela(d[2], x=1450, depth=0.28)},
     "atores": {LA: a(750, ("dance", 0.0, "marcha"), turn=0.3, segura="pente"), VZ: fundo(a(1850, ("dance", 0.1, "balanco"), turn=-0.3, expr="joy", segura="peneira"))}},
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1300, 1550), "fx": ["notas"], "callout": [call(0.2, "PELA CASA INTEIRA!", "laranja")],
     "atores": {LU: anda(a(700, turn=0.4, segura="colher"), 1250, d[3]), FO: fundo(anda(a(250, turn=0.4), 750, d[3])),
                JO: fundo(anda(a(1650, turn=0.4), 2050, d[3]))}},
    {"linhas": 1, "cenario": SALA, "camera": corpo(1300), "callout": [call(0.2, "MAS O GATO, SEM QUERER…", "roxo")],
     "objetos": {**teclado(d[4], 1600, tocando=False), **gato(d[4], 1250, lado=1.0, depth=0.55)},
     "atores": {LA: fundo(a(650, ("look_around", 0.1), turn=0.3), 0.8), LU: fundo(a(2200, ("espreguicar", 0.2), turn=-0.3), 0.8)}},
    {"linhas": 1, "cenario": SALA, "camera": {"x": 1550, "y": 700, "zoom": 1.8, "zoom_fim": 1.95}, "flash": True, "fx": ["notas"],
     "callout": [call(round(tpl, 2), "PLIM!", "azul")],
     "objetos": {**teclado(d[5], 1550, key="tec2"), **gato(d[5], 1550, y=830, depth=0.55, lado=1.0, pulos=(0.1,), miau=(round(tpl, 2),), z=5)}},
    {"linhas": 1, "cenario": SALA, "camera": cab(1300), "fx": ["coracoes"], "callout": [call(0.2, "HA, HA, HA!", "rosa")],
     "atores": {LA: a(1300, ("laugh", 0.1))}},
    R.dividida({"cenario": SALA, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LA: a(1300, ("apontar_camera", 0.1), expr="joy")}},
               {"cenario": SALA, "camera": {"x": 1550, "y": 700, "zoom": 1.7, "zoom_fim": 1.8},
                "objetos": {**teclado(d[7], 1550, key="tec3"), **gato(d[7], 1550, y=830, depth=0.55, lado=-1.0, miau=(0.4, 1.2), aceno=(0.8,), z=5, key="gt2")}},
               linhas=1, layout="diagonal", callout=[call(0.2, "GATINHO, TOCA PRA MIM!", "laranja")]),
]


# ───────── intervalo 2 (só instrumental): o gato tecladista na banda ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
d1 = round(D2 * 0.45, 2)
R.partes["intervalo#2"] = [
    {**banda(d1, extra={VZ: fundo(a(2400, ("dance", 0.0, "balanco"), turn=-0.3, expr="joy", segura="peneira"))}), "titulo": "a banda na sala"},
    {"seg": round(D2 - d1, 2), "cenario": SALA, "camera": corpo(1300), "fx": ["notas"], "titulo": "o gato tecladista",
     "objetos": {**teclado(D2 - d1, 1300, key="tec4"), **gato(D2 - d1, 1300, y=830, depth=0.5, lado=1.0, miau=(1.0, 3.0, 5.0), z=5, key="gt3")},
     "atores": {LA: fundo(a(560, ("dance", 0.0, "marcha"), turn=0.3, segura="pente")),
                LU: fundo(a(2040, ("dance", 0.05, "bracos"), turn=-0.3, segura="colher"))}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4 + [{"seg": 0.0}])
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": SALA, "camera": cab(1300), "callout": [call(0.2, "E VOCÊ? TOCA O QUÊ?", "laranja")],
     "atores": {LU: a(1300, ("apontar_camera", 0.1), segura="colher")}},
    {"linhas": 1, "cenario": "danca_raios_verde", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {VZ: g(640, ("bacana", 0.2), turn=0.2) | {"depth": 1.0, "expr": "joy"}}},
    {"linhas": 1, "cenario": CASA, "camera": BU(1300), "callout": [call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")],
     "atores": {LU: a(880, ("point", 0.1), turn=0.3), MA: a(1720, ("wave", 0.2), turn=-0.3)}},
    {"linhas": 1, "cenario": "danca_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {LA: g(560, ("point", 0.2), ("zum", max(0.6, round(d[3] - 1.4, 2))), turn=0.2) | {"depth": 1.0}}},
    {"seg": max(0.6, d[4]), "cenario": SALA, "camera": BU(1300), "fx": ["coracoes"], "titulo": "o abraço da banda",
     "objetos": gato(max(0.6, d[4]), 1300, depth=0.5, aceno=(0.5,), key="gt4", z=2),
     "atores": {LA: a(880, ("abraco", 0.1), turn=0.35), LU: a(1720, ("abraco", 0.15), turn=-0.35)}},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": 2.6, "cenario": SALA, "camera": corpo(1300), "fx": ["notas"],
     "callout": [call(0.2, "BANDA DA TURMINHA!", "laranja"), call(1.3, "TCHAU!", "amarelo")],
     "objetos": panela(2.6, x=1300, depth=0.28, key="pan5"),
     "atores": {LA: fundo(a(560, ("wave", 0.0), turn=0.3, segura="pente")), VZ: fundo(a(1300, ("wave", 0.1), expr="joy", segura="peneira")),
                LU: fundo(a(2040, ("wave", 0.1), turn=-0.3, segura="colher"))}},
    {"seg": round(dfim - 2.6, 2), "cenario": SALA, "camera": {"x": 1300, "y": 700, "zoom": 1.8, "zoom_fim": 1.95}, "flash": True,
     "callout": [call(0.2, "TÃ-RÃ!", "vermelho")], "titulo": "o gato fecha o show",
     "objetos": {**teclado(dfim - 2.6, 1300, key="tec5"), **gato(dfim - 2.6, 1300, y=830, depth=0.55, lado=1.0, miau=(0.2,), aceno=(0.3,), z=5, key="gt5")}},
]


# ── vida no cenário: chuva na janela da sala, nuvens lá fora ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    if cen in (CAMPO, CASA, RUA) and not any(k.startswith("nc") for k in ob):
        x0 = (300, 1700, 900, 2100)[j % 4]
        ob.setdefault("nv", obj("nuvem", x0, 260, 0.32, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 280)}))
    if cen == SALA and not sb.get("tela_dividida") and "bat" not in ob \
            and not any(k.startswith("tec") for k in ob):                       # a janela da sala com a chuva lá fora
        if not any(k.startswith("gt") for k in ob) and len(sb.get("atores") or {}) <= 2:   # o gato passeia pela sala
            xg = (1950, 640)[j % 2]
            ob["gtf"] = obj("gato", xg, CHAO + 10, 0.42, dd, z=1, fixo={"lado": -1.0 if xg > 1300 else 1.0},
                            lin={"rabo": (0.0, round(dd * 1.5, 2))})
    if not ob:
        sb.pop("objetos", None)


for chave, planos in R.partes.items():
    k_info = chave if chave in R.info else f"{chave}#1"
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(k_info, planos))):
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), j)

R.salvar("Roteiro de 35 'Banda da Turminha' (take inteiro, 2:47, E18, nota 4,9, letra na receita do Fofolucos): dia de chuva; "
         "o Luisinho monta a banda com panela e colher (itens `colher`/`peneira` novos), a Laurinha com pente e garrafinha; "
         "a banda marcha pela casa; ponte de música com o corpo (tocar barriga/joelho, palmas, pezinho, estátua); a virada: "
         "o balde da vovó, a peneira do vovô e o GATO que pisa no teclado — plim! Gerado por scripts/roteiros/ep35_banda_da_turminha.py.")

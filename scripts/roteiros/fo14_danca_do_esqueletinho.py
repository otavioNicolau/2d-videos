"""Roteiro verso a verso do canal FOFOLUCOS — 14 "Dança do Esqueletinho!" (take inteiro, 3:23 — o usuário pediu "deixa
assim" —, 136 BPM, Ré maior, estilo F5, nota 4,8; série "DANÇA DO/DA ___") → canais/fofolucos/musicas/14_danca_do_esqueletinho/roteiro.json.

FESTA DO PIJAMA na Vila Monstrinha (cenários novos `mon_pijama` — luz acesa: parede amarela de estrelinhas, varal de
luzinhas, cabaninha de lençol, colchonetes — e `mon_pijama_escuro` — a luz apagou: tudo azul-noite). O GOGO veste o
PIJAMA DE OSSINHOS (canal novo `ossinhos` do monstrinho: pijama azul-noite com coluninha, costelinhas e ossinhos nos braços
e pernas) e, no escuro, os ossinhos BRILHAM (canal `brilho_osso`). Refrão = A DANÇA: estilo novo `esqueleto` (2 tempos
balança os braços soltinhos + 2 tempos treme todo, tremidinho) + RAWR. Ponte = comandos (balança o bracinho, chacoalha o
joelhinho, desmonta — `derreter` tudo — e monta de novo num pulo). 2º verso = a VIRADA: o ZUZU, medrosinho, se esconde
atrás do SOFÁ achando que é um esqueleto de verdade; a MIMI acende a luz — era o Gogo de pijama! — e o Zuzu cai na dança.
O take: o Suno emendou o 2º e o 3º refrão sem o intervalo (análise corrigida à mão nos tempos da voz, 02/12).
Bíblia: canais/fofolucos/BIBLIA_VISUAL.md — CABEÇA / BUSTO / CORPO, nunca monstrinho na frente da própria cor (paredes
amarelo-claro e azul-noite não são cor de ninguém), nunca "monstro". Objetos animados por plano: alvo fixo 1,8–3,0.
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/fo14_danca_do_esqueletinho.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, Roteiro, busto, cab, call, corpo  # noqa: E402

R = Roteiro("fofolucos/ep14-danca-do-esqueletinho", "14_danca_do_esqueletinho", "gogo")
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
PIJ, ESC, VILA, PALCO, NOITE, CEU, FESTA, ESCOLA, COZ, JAN, QUARTO, PARQUE, CAMPO, BAN = (
    "mon_pijama", "mon_pijama_escuro", "mon_vila", "mon_palco", "mon_noite", "mon_abertura", "mon_festa", "mon_escola",
    "mon_cozinha", "mon_jantar", "mon_quarto", "mon_parque", "mon_campinho", "mon_banheiro")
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
        elif do == "derreter":
            d["parte"] = ac[2] if len(ac) > 2 else "bracinho"
        elif do == "tocar":
            d["parte"] = ac[2] if len(ac) > 2 else "joelho"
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


def dancam(quem, d, style="esqueleto", xs=(380, 960, 1540), turns=(0.2, 0.0, -0.2), **kw):
    return {c: g(x, ("dance", 0.05 * j, style), turn=tv) | kw for j, (c, x, tv) in enumerate(zip(quem, xs, turns))}




def pij(glow=False, veste=None):
    """o PIJAMA DE OSSINHOS: fixo, brilhando no escuro (`glow`), ou aparecendo em `veste` (s)."""
    pose = {"ossinhos": 1.0, "brilho_osso": 1.0 if glow else 0.0}
    if veste is None:
        return {"pose": pose}
    return {"pose": {**pose, "ossinhos": 0.0}, "keys": [{"t": 0.0, "pose": {"ossinhos": 0.0}, "ease": "step"},
                                                        {"t": round(veste, 2), "pose": {"ossinhos": 1.0}, "ease": "step"}]}


def sofa(d, x=1300, depth=0.6):
    return {"sofa": obj("sofa", x, CHAO, depth, d, z=4)}


def esq(x, *acoes, glow=False, **kw):
    """monstrinho de pijama de ossinhos."""
    return a(x, *acoes, **pij(glow), **kw)


def tremor_rawr(t):
    return [round(t, 2), round(t + 0.4, 2)]


# ───────── intro: a luz apaga e o esqueletinho aparece ─────────
T = R.tempos("intro#1", [{"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 3.2}, {"seg": 0.0}])
d = dur(T)
R.partes["intro#1"] = [
    {"linhas": 1, "cenario": PIJ, "camera": corpo(1300), "titulo": "apagou a luz", "cantam": [GO],
     "callout": [call(0.2, "APAGOU A LUZ!", "azul"), call(round(d[0] * 0.6, 2), "RAWR!", "vermelho")],
     "atores": {GO: esq(1050, ("look_around", 0.1), ("shock_reaction", round(d[0] * 0.55, 2)), turn=0.3),
                MI: a(1700, ("laugh", 0.3), turn=-0.3)}},
    {"linhas": 1, "cenario": ESC, "camera": busto(1300), "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.2, "OLHA O ESQUELETINHO!", "verde")],
     "atores": {GO: esq(1300, ("dance", 0.0, "esqueleto"), glow=True)}},
    {"linhas": 1, "cenario": "mon_xadrez_azul", "camera": GCAM, "flash": True, "fx": ["estrelas"], "cantam": [GO],
     "callout": [call(0.1, "FOFOLUCOS! RAWR!", "roxo")],
     "atores": {TE: g(210, ("rawr", 0.3), turn=0.2), GO: g(710, ("rawr", 0.38), **pij()), BI: g(1210, ("rawr", 0.46)),
                MI: g(1710, ("rawr", 0.54), turn=-0.2)}},
    {**banda(PALCO, max(0.6, d[3])), "titulo": "a banda da festa do pijama"},
    {"seg": max(0.6, d[4]), "cenario": NOITE, "camera": corpo(1300, 1450), "titulo": "a turma vai pra festa do pijama", "cantam": [GO],
     "atores": {TE: anda(a(700, turn=0.4, expr="joy"), 1200, d[4], como="walk"),
                NH: anda(a(1300, turn=0.4, expr="joy"), 1850, d[4], como="walk", t0=0.2)}},
]


GLOW = ("mon_pijama_escuro", "mon_noite", "mon_sombras")        # onde está escuro, os ossinhos brilham
SOMB = "mon_sombras"


def lanterna(d, x, liga=1.0, dir_=-0.08, key="lt", z=4, depth=0.5):
    return {key: obj("lanterna", x, CHAO + 10, depth, d, z=z, fixo={"liga": liga, "dir": dir_}, lin={"dir": (dir_, dir_ + 0.06)})}


def pipocas(d, xs=(1100, 1500), key="pp"):
    return {f"{key}{j}": obj("pipoca", x, CHAO - 380, 0.55, d, z=5, fixo={"cara": 1.0, "tam": 1.0},
                             lin={"gira": (0.0, 1.0)}, pts={"pulo": [(round(0.3 + 0.6 * j, 2), 1.0), (round(0.7 + 0.6 * j, 2), 0.0)]})
            for j, x in enumerate(xs)}


def mesa_bolo(d):
    my = CHAO - 240 * 0.7 * 1.45 + 4
    return {"mesa": obj("mesa", 1650, CHAO, 0.7, d, z=1, fixo={"tom": 2.0}),
            "bolo": obj("bolo_aniversario", 1650, my, 0.4, d, z=2, fixo={"vela": 1.0})}


def bolhas(d, key="bo"):
    return {f"{key}{j}": obj("bolha", x, 1000, 0.28, d, z=0, fixo={"tam": 1.0}, lin={"y": (1000, 260), "balanco": (0.0, round(d, 1))})
            for j, x in enumerate((420, 2180))}


# ───────── 1º verso: a festa do pijama e o pijama de ossinhos ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": VILA, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.3, "FESTA DO PIJAMA NA VILA!", "azul")],
     "atores": {TE: anda(a(600, turn=0.4, expr="joy"), 1050, d[0], como="walk"), NH: a(1800, ("wave", 0.2), turn=-0.35)}},
    R.dividida({"cenario": BAN, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [ZU],
                "objetos": bolhas(d[1]), "atores": {ZU: a(1300, ("escovar_dentes", 0.1), segura="escova")}},
               {"cenario": QUARTO, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "atores": {BI: a(1300, ("pentear", 0.1), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.3, "TODO MUNDO SE ARRUMOU!", "rosa")]),
    {"linhas": 1, "cenario": QUARTO, "camera": busto(1150), "cantam": [GO], "fx": ["estrelas"], "flash": True,
     "callout": [call(0.3, "O GOGO VESTIU UM PIJAMA…", "verde")],
     "objetos": {"cama": obj("cama", 1750, CHAO, 0.62, d[2], z=1)},
     "atores": {GO: a(1150, ("take", 0.1), ("cheguei", round(d[2] * 0.5, 2)), turn=0.2, **pij(veste=round(d[2] * 0.45, 2)))}},
    {"linhas": 1, "cenario": ESC, "camera": corpo(1300), "cantam": [GO], "flash": True, "tremor": [round(d[3] * 0.55, 2)],
     "callout": [call(0.2, "DE OSSINHOS…", "roxo"), call(round(d[3] * 0.55, 2), "E A LUZ APAGOU!", "azul")],
     "atores": {GO: esq(1100, ("shock_reaction", round(d[3] * 0.5, 2)), glow=True, turn=0.25)}},
    {"linhas": 1, "cenario": ESC, "camera": corpo(1450), "cantam": [GO], "callout": [call(0.3, "NO ESCURO, SÓ OS OSSINHOS…", "verde")],
     "atores": {GO: esq(1550, ("look_around", 0.1), glow=True, turn=-0.2)}},
    {"linhas": 1, "cenario": SOMB, "camera": corpo(1300), "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.3, "BRILHAVAM DE MONTÃO!", "amarelo")],
     "objetos": lanterna(d[5], 2050, dir_=0.5),
     "atores": {GO: esq(1150, ("dance", 0.0, "esqueleto"), glow=True, turn=0.2)}},
    {"linhas": 1, "cenario": ESC, "camera": corpo(1300, 1450), "cantam": [GO], "callout": [call(0.3, "BALANÇARAM, BALANÇARAM…", "verde")],
     "atores": {GO: esq(800, ("dance", 0.0, "pendulo"), glow=True, turn=0.3),
                NH: anda(a(2300, turn=-0.4, expr="surprised"), 1850, d[6], como="sneak")}},
    {"linhas": 1, "cenario": ESC, "camera": busto(1300), "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.3, "VEM DANÇAR NO SALÃO!", "roxo")],
     "atores": {GO: esq(1300, ("apontar_camera", 0.1), glow=True)}},
]


# ───────── refrão: dança do esqueletinho! balança, balança o ossinho! rawr! treme todo, tremidinho! ─────────
# cada refrão passeia: 8 frases em lugares diferentes (a festa vira passeio pela Vila de pijama)
REF = {
    1: dict(cens=(ESC, ESC, "mon_xadrez_roxo", ESC, NOITE, SOMB, NOITE, ESC), quem=(GO, BI), trio=(MI, TE, NH), close=BI, todos=False),
    2: dict(cens=(PIJ, BAN, "mon_raios_verde", PIJ, COZ, FESTA, PARQUE, PIJ), quem=(ZU, GO), trio=(TE, ZU, NH), close=ZU, todos=True),
    3: dict(cens=(ESC, JAN, "mon_raios_laranja", ESC, ESCOLA, CAMPO, VILA, ESC), quem=(MI, NH), trio=(GO, BI, ZU), close=BI, todos=True),
}
XS_DUPLA = ((800, 1800), (650, 1550), (1000, 2000), (700, 1700))


def refrao(n):
    """1 plano por frase (8): dupla dançando · balança o ossinho (tela dividida na 1ª volta) · a turma · RAWR e o treme."""
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 1}] * linhas)
    out = []
    cfg = REF[n]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        cen = cfg["cens"][i % len(cfg["cens"])]
        glow = cen in GLOW
        veste = lambda c, g_=glow: pij(g_) if (cfg["todos"] or c == GO) else {}          # noqa: E731
        volta = i // 4
        tr = em(t0, versos, "rawr", "treme", default=0.2)
        if i % 4 == 0:                                     # "Dança do esqueletinho!" — a dupla dança
            q1, q2 = cfg["quem"] if volta == 0 else cfg["quem"][::-1]
            x1, x2 = XS_DUPLA[(n + volta) % 4]
            extra = pipocas(dd) if cen == COZ else {}
            out.append({"linhas": 1, "cenario": cen, "camera": corpo(1300), "cantam": [q1], "fx": ["estrelas"],
                        "callout": [call(0.1, "DANÇA DO ESQUELETINHO!", "verde")], **({"objetos": extra} if extra else {}),
                        "atores": {q1: a(x1, ("dance", 0.0, "esqueleto"), turn=0.3, **veste(q1)),
                                   q2: a(x2, ("dance", 0.1, "esqueleto"), turn=-0.3, **veste(q2))}})
        elif i % 4 == 1:                                   # "Balança, balança o ossinho!"
            q = cfg["close"] if volta == 0 else cfg["quem"][1]
            cal = [call(0.1, "BALANÇA, BALANÇA O OSSINHO!", "rosa")]
            if volta == 0:                                 # 1ª volta: os braços soltinhos × o ossinho brilhando
                out.append(R.dividida(
                    {"cenario": cen, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [q],
                     "objetos": bolhas(dd) if cen == BAN else (mesa_bolo(dd) if cen == JAN else {}),
                     "atores": {q: a(1300, ("dance", 0.0, "pendulo"), turn=0.3, **veste(q))}},
                    {"cenario": ESC, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                     "atores": {GO: a(1300, ("dance", 0.0, "treme"), turn=-0.3, **pij(True))}},
                    linhas=1, layout="diagonal", callout=cal))
            else:
                out.append({"linhas": 1, "cenario": cen, "camera": busto(1300), "cantam": [q], "callout": cal,
                            **({"objetos": lanterna(dd, 2050, dir_=0.5)} if cen == SOMB else {}),
                            "atores": {q: a(1300, ("dance", 0.0, "pendulo"), **veste(q))}})
        elif i % 4 == 2:                                   # "Dança do esqueletinho!" — a turma
            trio = cfg["trio"] if volta == 0 else cfg["trio"][::-1]
            if cen.startswith("mon_"):
                grafico = cen.startswith(("mon_raios_", "mon_xadrez_", "mon_brilho_"))
                if grafico:
                    ats = {c: at | pij() for c, at in dancam(trio, dd).items()}
                    cam = GCAM
                else:
                    ats = {c: a(x, ("dance", 0.05 * j, "esqueleto"), turn=tv, y=1000, depth=0.8, **pij(glow))
                           for j, (c, x, tv) in enumerate(zip(trio, (700, 1300, 1900), (0.25, 0.0, -0.25)))}
                    cam = corpo(1300)
                    if cen == FESTA:
                        ats["_obj"] = None
                ats.pop("_obj", None)
                out.append({"linhas": 1, "cenario": cen, "camera": cam, "flash": n == 1 and volta == 0, "fx": ["estrelas"],
                            "cantam": [trio[1]], "callout": [call(0.1, "DANÇA DO ESQUELETINHO!", "verde")], "atores": ats,
                            **({"objetos": {"abo": obj("abobora", 2250, CHAO, 0.45, dd, z=1, lin={"x": (2250, 2260)})}} if cen == FESTA else {})})
        else:                                              # "Rawr! Treme todo, tremidinho!" — RAWR e o treme
            q = cfg["close"] if volta == 0 else cfg["quem"][0]
            out.append({"linhas": 1, "cenario": cen, "camera": busto(1300) if volta else corpo(1300), "cantam": [q], "fx": ["estrelas"],
                        "tremor": tremor_rawr(tr), "callout": [call(round(tr, 2), "RAWR! TREME TODO, TREMIDINHO!", "roxo")],
                        "atores": {q: a(1300, ("rawr", round(tr, 2)), ("dance", round(tr + 0.9, 2), "treme"), **veste(q))}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 4.6}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": PIJ, "camera": busto(1300), "cantam": [ZU], "callout": [call(0.1, "FOFOLUCOS! RAWR!", "laranja")],
     "atores": {ZU: a(1050, ("rawr", 0.2), turn=0.3), GO: a(1750, ("dance", 0.0, "esqueleto"), turn=-0.3, **pij())}},
    R.dividida({"cenario": "mon_brilho_azul", "camera": GCAM, "cantam": [TE], "atores": {TE: g(960, ("rawr", 0.1)) | {"depth": 1.3}}},
               {"cenario": ESC, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "atores": {GO: a(1300, ("rawr", 0.25), **pij(True))}},
               linhas=1, layout="diagonal", callout=[call(0.1, "FOFOLUCOS!", "roxo")]),
    {**banda(PALCO, max(0.6, d[2])), "titulo": "a banda da festa do pijama"},
    {"seg": 0.0, "cenario": COZ, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "a pipoca da festa", "cantam": [GO],
     "objetos": pipocas(d[3], xs=(1350, 1650)),
     "atores": {NH: a(900, ("eat", 0.1), ("laugh", round(d[3] * 0.6, 2)), turn=0.3, segura="biscoito", **pij())}},
]


# ───────── ponte: os comandos ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": PIJ, "camera": busto(1300), "cantam": [GO], "callout": [call(0.1, "BALANÇA O BRACINHO!", "verde")],
     "atores": {BI: esq(1300, ("dance", 0.0, "pendulo"))}},
    R.dividida({"cenario": PIJ, "camera": {"x": 1300, "y": 640, "zoom": 1.3, "zoom_fim": 1.38}, "cantam": [MI],
                "atores": {MI: esq(1300, ("dance", 0.0, "joelho"))}},
               {"cenario": FESTA, "camera": {"x": 1300, "y": 640, "zoom": 1.3, "zoom_fim": 1.38},
                "atores": {NH: esq(1300, ("dance", 0.1, "joelho"))}},
               linhas=1, layout="vertical", callout=[call(0.1, "CHACOALHA O JOELHINHO!", "rosa")]),
    {"linhas": 1, "cenario": ESC, "camera": corpo(1300), "cantam": [GO], "tremor": [round(d[2] * 0.6, 2)],
     "callout": [call(0.1, "DESMONTA, DESMONTA…", "roxo")],
     "atores": {TE: esq(1300, ("derreter", 0.1, "tudo"), glow=True)}},
    {"linhas": 1, "cenario": PIJ, "camera": corpo(1300), "cantam": [GO], "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "E MONTA DE NOVO, CERTINHO!", "laranja")],
     "atores": {TE: esq(1100, ("jump", 0.15, 150), ("cheguei", 1.0), turn=0.25), ZU: a(1900, ("estatua", 0.2), ("laugh", 1.2), turn=-0.3)}},
]


# ───────── 2º verso: a VIRADA — o Zuzu medrosinho atrás do sofá ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": ESC, "camera": busto(1300), "cantam": [GO], "callout": [call(0.3, "MAS O ZUZU, MEDROSINHO…", "laranja")],
     "atores": {ZU: a(1300, ("look_around", 0.1), ("pensar", round(d[0] * 0.55, 2)), expr="scared")}},
    {"linhas": 1, "cenario": ESC, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.3, "SE ESCONDEU ATRÁS DO SOFÁ!", "azul")],
     "objetos": sofa(d[1]),
     "atores": {ZU: anda(a(500, turn=0.4, y=CHAO, depth=0.9, z=2, expr="scared"), 1250, d[1], como="sneak")}},
    R.dividida({"cenario": ESC, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "atores": {GO: esq(1300, ("dance", 0.0, "esqueleto"), glow=True)}},
               {"cenario": ESC, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [ZU],
                "objetos": sofa(d[2], depth=0.62),
                "atores": {ZU: a(1300, ("shock_reaction", 0.2), y=CHAO, depth=0.9, z=2, expr="scared")}},
               linhas=1, layout="diagonal", callout=[call(0.2, "TEM UM ESQUELETO DANÇANDO!", "roxo")]),
    {"linhas": 1, "cenario": ESC, "camera": cab(1300), "cantam": [ZU], "callout": [call(0.3, "QUEM VAI ME SALVAR?", "vermelho")],
     "atores": {ZU: a(1300, ("shock_reaction", 0.1), ("look_around", 1.6), expr="scared")}},
    {"linhas": 1, "cenario": PIJ, "camera": corpo(1300), "cantam": [GO], "flash": True, "fx": ["estrelas"],
     "callout": [call(0.2, "A MIMI ACENDEU A LUZ!", "amarelo")],
     "atores": {MI: a(1000, ("point", 0.1), turn=0.3), ZU: a(1800, ("take", 0.3), turn=-0.35, expr="surprised")}},
    {"linhas": 1, "cenario": PIJ, "camera": busto(1300), "cantam": [GO], "fx": ["coracoes"],
     "callout": [call(0.3, "QUE SURPRESA!", "rosa")],
     "atores": {ZU: a(1300, ("shock_reaction", 0.1), ("laugh", round(d[5] * 0.5, 2)))}},
    {"linhas": 1, "cenario": PIJ, "camera": corpo(1300), "cantam": [GO], "fx": ["coracoes"],
     "callout": [call(0.3, "ERA O GOGO DE PIJAMA!", "verde")],
     "atores": {GO: esq(1150, ("cheguei", 0.1), ("abraco", round(d[6] * 0.45, 2)), turn=0.3),
                ZU: a(1600, ("abraco", round(d[6] * 0.45, 2)), turn=-0.35, expr="joy")}},
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [ZU], "fx": ["estrelas"],
     "callout": [call(0.3, "E O ZUZU CAIU NA DANÇA!", "laranja")],
     "atores": {ZU: a(900, ("slip", 0.1), ("dance", 1.4, "esqueleto"), turn=0.3, expr="joy", **pij()),
                GO: esq(1850, ("dance", 0.1, "esqueleto"), turn=-0.3)}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4 + [{"seg": 0.0}])
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": PIJ, "camera": cab(1300), "cantam": [GO], "callout": [call(0.2, "E VOCÊ? BALANÇA O OSSINHO?", "roxo")],
     "atores": {GO: esq(1300, ("apontar_camera", 0.1), expr="joy")}},
    {"linhas": 1, "cenario": "mon_brilho_azul", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"], "cantam": [NH],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {NH: g(640, ("bacana", 0.2), turn=0.2, **pij()) | {"depth": 1.0}}},
    R.dividida({"cenario": VILA, "camera": {"x": 1300, "y": 600, "zoom": 1.35, "zoom_fim": 1.42}, "cantam": [TE],
                "atores": {TE: a(1300, ("point", 0.1), turn=0.2)}},
               {"cenario": NOITE, "camera": {"x": 1300, "y": 600, "zoom": 1.35, "zoom_fim": 1.42},
                "atores": {MI: a(1300, ("wave", 0.2), turn=-0.2, **pij(True))}},
               linhas=1, layout="vertical", callout=[call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")]),
    {"linhas": 1, "cenario": "mon_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [GO],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {GO: g(560, ("point", 0.2), ("rawr", max(0.6, round(d[3] - 1.4, 2))), turn=0.2, **pij()) | {"depth": 1.0}}},
    {"seg": 0.0, "cenario": QUARTO, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "hora de dormir… ainda não!",
     "objetos": {"cama": obj("cama", 1700, CHAO, 0.62, d[4], z=1)},
     "cantam": [GO], "atores": {BI: esq(1000, ("espreguicar", 0.1), ("dance", round(d[4] * 0.5, 2), "esqueleto"), turn=0.3)}},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": 2.2, "cenario": CEU, "camera": corpo(1300), "fx": ["estrelas"], "cantam": [GO],
     "callout": [call(0.1, "FOFOLUCOS! TCHAU!", "roxo")],
     "atores": {c: a(x, ("wave", 0.0 + 0.1 * k), turn=tn_, y=y, depth=dp, z=zz, **pij()) for k, (c, x, y, dp, zz, tn_) in
                enumerate(((TE, 400, 880, 0.62, 2, 0.3), (MI, 1000, 880, 0.62, 2, 0.15), (NH, 1600, 880, 0.62, 2, -0.15),
                           (ZU, 2200, 880, 0.62, 2, -0.3), (BI, 700, 975, 0.74, 3, 0.2), (GO, 1900, 975, 0.74, 3, -0.2)))}},
    {"seg": round(dfim - 2.2, 2), "cenario": ESC, "camera": busto(1300), "flash": True, "fx": ["estrelas"],
     "callout": [call(0.2, "RAWR!", "vermelho")], "titulo": "o rawr final no escuro", "cantam": [GO],
     "atores": {GO: esq(1300, ("rawr", 0.2), ("dance", 1.4, "esqueleto"), glow=True)}},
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
    elif falta and not sb.get("tela_dividida") and (cen in (FESTA, ESCOLA, COZ, JAN, QUARTO, PALCO, PIJ, ESC, SOMB)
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

R.salvar("Roteiro do canal Fofolucos — 14 'Dança do Esqueletinho!' (take inteiro, 3:23, F5, nota 4,8; série Dança do/da): festa "
         "do pijama na Vila (cenários novos `mon_pijama` e `mon_pijama_escuro`), o Gogo de PIJAMA DE OSSINHOS (canais novos "
         "`ossinhos`/`brilho_osso`) que brilha no escuro; refrão = a dança (estilo novo `esqueleto`: balança o ossinho e treme "
         "todo); ponte de comandos; a virada: o Zuzu atrás do sofá e a Mimi acende a luz. Gerado por "
         "scripts/roteiros/fo14_danca_do_esqueletinho.py.")

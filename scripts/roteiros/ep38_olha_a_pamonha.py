"""Roteiro verso a verso de 38 "Olha a Pamonha!" (take 'Olha a Pamonha!.wav', 2:49, 136 BPM, Sol maior, estilo E18, nota 4,7)
→ canais/laurinha/musicas/38_pamonha/roteiro.json.

O CARRO DA PAMONHA (prop novo `carro_pamonha`: furgão amarelo-milho, espiga pintada, ALTO-FALANTE com ondinhas — canal
`buzina` — e pamonhas na caçamba) passa buzinando na rua: "bi-bi! olha a pamonha!". O pamonheiro é o VOVÔ CIÇO. Tem de
queijo, tem de doce; o milho veio da roça (o vovô com a espiga — item `milho`), a palha é o cobertor (a pamonha dorme na
palha… e a Laurinha no cobertor da cama); NHAC! (item `pamonha_aberta`). Refrão = o carro, a fila e "quem quer? eu quero
uma inteirinha!" (mão pra cima). Ponte = o jogo do "quero!": queijo, doce, chocolate ("ninguém nunca viu… mas eu quero!"),
goiaba, banana… e JILÓ (item `jilo`): "dessa eu não quero!" — a careta do Luisinho. 2º verso = no outro dia o carro volta
com a NOVIDADE: a PAMONHA DE CHOCOLATE (item `pamonha_chocolate`), marronzinha, que mistério — ninguém acreditou.
Padrão da Laurinha: escala 1,7, no máximo 2 personagens grandes por plano (+ coadjuvantes um passo atrás), BU; movimento B.
Coadjuvantes SÓ da turma de bichinhos (29/11: nada de turma chibi).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/ep38_olha_a_pamonha.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, LA, LU, Roteiro, cab, call, corpo  # noqa: E402

R = Roteiro("laurinha/ep38-olha-a-pamonha", "38_pamonha", "laurinha")
RUA, CASA, COZ, SALA, CAMPO, JARDIM, PARQUE, QR = ("plano_rua", "plano_casa_frente", "plano_cozinha", "plano_sala", "plano_campo",
                                                  "plano_jardim", "plano_parque", "plano_quarto_rosa")
VC, VO, VZ, MA, FO, JO, FM = "vovo_cico", "vovo", "vovozinho", "mamae", "formiguinha", "joaninha", "formiga_mae"
CHAO = 930
CARRO_D = 0.62                    # tamanho do carro da pamonha (o furgão um pouco mais alto que a dupla)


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


def carro(d, x, x1=None, buzina=(), key="car", z=1, depth=CARRO_D):
    """o CARRO DA PAMONHA: anda de x até x1 (rodas girando) e buzina ("bi-bi!") nos tempos de `buzina`."""
    d = max(0.6, d)
    lin = {"roda": (0.0, round(d * 2.5, 2))} if x1 is not None else {}
    if x1 is not None:
        lin["x"] = (x, x1)
    pts = {"buzina": [p for t in buzina for p in ((round(t, 2), 1.0), (round(t + 0.45, 2), 0.0))]} if buzina else None
    return {key: obj("carro_pamonha", x, CHAO + 40, depth, d, z=z, fixo={"buzina": 0.0, "roda": 0.0}, lin=lin or None, pts=pts)}


def buzinas(d, cada=1.1, t0=0.2):
    return tuple(round(t0 + cada * i, 2) for i in range(int(max(0.0, d - t0 - 0.3) / cada) + 1))


def gato(d, x, lado=-1.0, key="gt", depth=0.45, z=2, miau=()):
    pts = {"miau": [p for t in miau for p in ((round(t, 2), 1.0), (round(t + 0.4, 2), 0.0))]} if miau else None
    return {key: obj("gato", x, CHAO + 10, depth, d, z=z, fixo={"lado": lado}, lin={"rabo": (0.0, round(max(0.6, d) * 1.5, 2))}, pts=pts)}


def panela(d, x, key="pan", depth=0.42):
    return {key: obj("panelao", x, CHAO + 20, depth, d, z=3, fixo={"tampa": 0.0, "cheio": 1.0, "fogo": 1.0},
                     lin={"treme": (0.0, round(max(0.6, d) * 1.5, 2)), "chama": (0.0, round(max(0.6, d) * 3, 1))})}


def banda(d, cen=SALA, extra=None, obj_extra=None):
    p = R.banda(cen, d, teclado=True, sax=LA, bateria=LU, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04},
                extra=extra or {})
    p["cantam"] = [LA]
    if obj_extra:
        p["objetos"].update(obj_extra)
    return p


# ───────── intro (a voz acaba aos 11 s; depois a banda e o pamonheiro) ─────────
T = R.tempos("intro#1", [{"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 6.5}, {"seg": 0.0}])
d = dur(T)
R.partes["intro#1"] = [
    {"linhas": 1, "cenario": RUA, "camera": corpo(1300), "titulo": "olha a pamonha!",
     "callout": [call(0.3, "BI-BI!", "amarelo"), call(round(d[0] * 0.45, 2), "OLHA A PAMONHA!", "verde")],
     "objetos": carro(d[0], -150, 600, buzina=(0.3, round(d[0] * 0.45, 2))),
     "atores": {LA: a(2250, ("look_around", 0.2), turn=-0.35, expr="joy")}},
    {"linhas": 1, "cenario": RUA, "camera": {"x": 1300, "y": 600, "zoom": 1.25, "zoom_fim": 1.36}, "fx": ["notas"],
     "callout": [call(0.2, "BI-BI! OLHA A PAMONHA!", "laranja")],
     "objetos": carro(d[1], 1300, buzina=(0.15, 1.1, 2.1), key="car2")},
    {"linhas": 1, "cenario": "danca_raios_amarelo", "camera": GCAM, "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "LAURINHA E LUISINHO!", "roxo")],
     "atores": {LA: g(640, ("wave", 0.1), turn=0.25, segura="pamonha") | {"depth": 1.05},
                LU: g(1280, ("wave", 0.2), turn=-0.25, segura="milho") | {"depth": 1.05}}},
    {**banda(max(0.6, d[3]), obj_extra=gato(d[3], 2300, key="gtb", z=1)), "titulo": "a banda na sala"},
    {"seg": max(0.6, d[4]), "cenario": RUA, "camera": corpo(1350), "titulo": "o pamonheiro: vovô Ciço",
     "callout": [call(0.5, "O PAMONHEIRO!", "verde")],
     "objetos": carro(d[4], 1950, buzina=(1.2,), key="car3"),
     "atores": {VC: a(500, ("wave", 0.2), ("cheguei", round(d[4] * 0.55, 2)), turn=0.35, segura="pamonha")}},
]


# ───────── 1º verso: o carro da pamonha, a roça e o NHAC ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
tnh = em(T[6][0], T[6][2], "nhac", default=round(d[6] * 0.6, 2))
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": RUA, "camera": corpo(1300, 1450), "callout": [call(0.2, "LÁ VEM O CARRO DA PAMONHA!", "verde")],
     "objetos": carro(d[0], 150, 1000, buzina=(0.4,), key="car4"),
     "atores": {LU: a(2000, ("look_around", 0.1), turn=-0.35, expr="surprised")}},
    {"linhas": 1, "cenario": CASA, "camera": corpo(1300), "callout": [call(0.2, "BUZINANDO NA RUA INTEIRA!", "amarelo")],
     "objetos": {**carro(d[1], 300, 1700, buzina=buzinas(d[1], 0.8), key="car5", z=4, depth=0.55), **gato(d[1], 2250, key="gt1", z=1)}},
    {"linhas": 1, "cenario": RUA, "camera": BU(1300), "callout": [call(0.2, "TEM DE QUEIJO, TEM DE DOCE!", "laranja")],
     "atores": {VC: a(1300, ("entregar", 0.3), segura="pamonha_aberta", segura_f="pamonha", expr="joy")}},
    {"linhas": 1, "cenario": RUA, "camera": corpo(1300, 1500), "callout": [call(0.2, "PRA TURMINHA BRINCALHEIRA!", "rosa")],
     "objetos": carro(d[3], 2150, key="car6", depth=0.55),
     "atores": {LA: anda(a(600, turn=0.4, expr="joy"), 1300, d[3], como="run"),
                FO: fundo(anda(a(250, turn=0.4), 900, d[3], como="run", t0=0.2), 0.75)}},
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300), "callout": [call(0.2, "O MILHO VEIO DA ROÇA!", "verde")],
     "objetos": {"pl": obj("plantinha", 1800, CHAO + 20, 0.5, d[4], z=3, fixo={"cresce": 1.0}, pts={"boca": [(0.4, 1.0), (0.9, 0.0), (1.4, 1.0)]})},
     "atores": {VZ: a(1100, ("take", 0.2), turn=0.35, segura="milho", expr="joy")}},
    R.dividida({"cenario": COZ, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {VO: a(1300, ("ajeitar_laco", 0.1), segura="pamonha", expr="joy")}},
               {"cenario": QR, "camera": {"x": 1300, "y": 650, "zoom": 1.25, "zoom_fim": 1.32},
                "objetos": {"cama": obj("cama", 1300, CHAO + 20, 0.75, d[5], z=1),
                            "len": obj("lencol", 1300, CHAO - 120, 0.7, d[5], z=4, fixo={"arrumado": 1.0})},
                "atores": {LA: a(1300, ("espreguicar", 0.2), y=CHAO - 120, z=2, turn=0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.2, "A PALHA É O COBERTOR!", "azul")]),
    {"linhas": 1, "cenario": RUA, "camera": cab(1300), "tremor": [round(tnh, 2)],
     "callout": [call(0.2, "DEI UMA MORDIDA…", "roxo"), call(round(tnh, 2), "NHAC!", "vermelho")],
     "atores": {LA: a(1300, ("eat", 0.1), segura="pamonha_aberta")}},
    {"linhas": 1, "cenario": CASA, "camera": BU(1000), "fx": ["coracoes"], "callout": [call(0.2, "HUM! QUE SABOR!", "rosa")],
     "atores": {LA: a(1000, ("sorriso", 0.1), turn=0.3, segura="pamonha_aberta")}},
]


# ───────── refrão: olha a pamonha, pamonha! bi-bi! quentinha! quem quer? eu quero uma inteirinha! ─────────
REF = {
    1: dict(casa=RUA, trio=("danca_xadrez_verde", (LA, FO, LU)), close=(LA, CASA), divide=(LU, CASA)),
    2: dict(casa=CASA, trio=("danca_bolinhas_amarelo", (LU, JO, LA)), close=(LU, SALA), divide=(LA, JARDIM)),
    3: dict(casa=PARQUE, trio=("danca_raios_laranja", (LA, VO, LU)), close=(LA, COZ), divide=(LU, PARQUE)),
}


def refrao(n):
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 2}] * (linhas // 2))
    out = []
    cfg = REF[n]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tq = em(t0, versos, "quem", "quentinha", default=round(dd * 0.5, 2))
        cal = [call(0.1, "OLHA A PAMONHA, PAMONHA!", "verde"),
               call(round(tq, 2), "BI-BI! QUENTINHA, QUENTINHA!" if i % 2 == 0 else "QUEM QUER? EU QUERO!", "laranja")]
        if i % 4 == 0:                                     # a dupla dança na frente do carro (o pamonheiro atrás)
            out.append({"linhas": 2, "cenario": cfg["casa"], "camera": corpo(1300), "fx": ["notas"], "callout": cal,
                        "objetos": carro(dd, 1950, buzina=(0.1, round(dd * 0.5, 2)), key=f"carr{n}", depth=0.55),
                        "atores": {LA: a(400, ("dance", 0.0, "passinho"), turn=0.3, segura="pamonha"),
                                   LU: a(1400, ("dance", 0.05, "gingado"), turn=-0.3, segura="pamonha_aberta"),
                                   VC: fundo(a(2350, ("wave", 0.2), turn=-0.35), 0.75)}})
        elif i % 4 == 1:                                   # a turma no fundo colorido, pamonha na mão
            cen, trio = cfg["trio"]
            out.append({"linhas": 2, "cenario": cen, "camera": GCAM, "fx": ["estrelas"], "flash": n == 1, "callout": cal,
                        "atores": {c: g(x, ("dance", 0.05 * j, ("passinho", "festa", "gingado")[j]), turn=tv_,
                                        segura="pamonha" if j != 1 else "milho") | ({"expr": "joy"} if c in (VO, VZ) else {})
                                   for j, (c, x, tv_) in enumerate(zip(trio, (380, 960, 1540), (0.2, 0.0, -0.2)))}})
        elif i % 4 == 2:                                   # o alto-falante × "quem quer? EU QUERO!" (mão pra cima)
            q, cen = cfg["divide"]
            out.append(R.dividida({"cenario": RUA, "camera": {"x": 1300, "y": 600, "zoom": 1.25, "zoom_fim": 1.34},
                                   "objetos": carro(dd, 1300, buzina=buzinas(dd, 0.9, 0.1), key=f"card{n}")},
                                  {"cenario": cen, "camera": {"x": 1300, "y": 540, "zoom": 1.5, "zoom_fim": 1.58},
                                   "atores": {q: a(1300, ("dance", 0.0, "festa"), ("wave", round(max(0.2, tq - 0.1), 2)))}},
                                  linhas=2, layout="vertical", callout=cal))
        else:                                              # "quem quer?" falando com a criança
            q, cen = cfg["close"]
            out.append({"linhas": 2, "cenario": cen, "camera": cab(1300), "fx": ["estrelas"],
                        "callout": [call(round(tq, 2), "QUEM QUER? EU QUERO UMA INTEIRINHA!", "rosa")],
                        "atores": {q: a(1300, ("dance", 0.0, "passinho"), ("apontar_camera", round(max(0.3, tq - 0.1), 2)),
                                        segura="pamonha")}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1: a vovó faz pamonha e a fila no carro ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 4.6}, {"seg": 4.6}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": BU(1300), "callout": [call(0.2, "BORA, TURMINHA!", "laranja")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("cheguei", 0.3), turn=-0.35)}},
    R.dividida({"cenario": "danca_bolinhas_rosa", "camera": GCAM, "atores": {LA: g(960, ("wave", 0.1)) | {"depth": 1.3}}},
               {"cenario": "danca_raios_azul", "camera": GCAM, "atores": {LU: g(960, ("wave", 0.2)) | {"depth": 1.3}}},
               linhas=1, layout="diagonal", callout=[call(0.1, "LAURINHA E LUISINHO!", "roxo")]),
    {**banda(max(0.6, d[2]), obj_extra=gato(d[2], 2300, key="gtb2", z=1)), "titulo": "a banda na sala"},
    {"seg": max(0.6, d[3]), "cenario": COZ, "camera": corpo(1300), "fx": ["notas"], "titulo": "a vovó e a mamãe fazem pamonha",
     "objetos": panela(d[3], 1300),
     "atores": {VO: a(800, ("dance", 0.0, "balanco"), turn=0.35, segura="milho", expr="joy"),
                MA: a(1800, ("dance", 0.1, "balanco"), turn=-0.35, segura="pamonha")}},
    {"seg": max(0.6, d[4]), "cenario": RUA, "camera": corpo(1400), "fx": ["estrelas"], "titulo": "a fila do carro da pamonha",
     "objetos": carro(d[4], 2000, buzina=(0.6, 2.4), key="car7", depth=0.58),
     "atores": {VC: a(1500, ("entregar", 0.4), turn=-0.35, segura="pamonha"),
                FM: fundo(a(800, ("receber", 0.8), turn=0.35), 0.78), FO: fundo(a(150, ("dance", 0.0, "pezinho"), turn=0.35), 0.72)}},
]


# ───────── ponte: o jogo do "quero!" ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4 + [{"linhas": 2}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}])
d = dur(T)
tno = em(T[7][0], T[7][2], "não", default=round(d[7] * 0.4, 2))
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": COZ, "camera": cab(1300), "callout": [call(0.1, "DE QUEIJO? QUERO!", "amarelo")],
     "atores": {LU: a(1300, ("wave", 0.3), segura_f="pamonha_aberta")}},
    {"linhas": 1, "cenario": COZ, "camera": BU(1300), "callout": [call(0.1, "DE DOCE? QUERO!", "rosa")],
     "objetos": panela(d[1], 1750, key="pan2"),
     "atores": {VO: a(900, ("entregar", 0.2), turn=0.35, segura="pamonha", expr="joy")}},
    {"linhas": 1, "cenario": SALA, "camera": cab(1300), "fx": ["estrelas"], "callout": [call(0.1, "DE CHOCOLATE?", "roxo")],
     "atores": {LA: a(1300, ("pensar", 0.1))}},
    R.dividida({"cenario": JARDIM, "camera": {"x": 1300, "y": 600, "zoom": 1.45, "zoom_fim": 1.52},
                "atores": {FO: a(1300, ("shock_reaction", 0.1), turn=0.3)}},
               {"cenario": SALA, "camera": {"x": 1300, "y": 540, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LA: a(1300, ("cheguei", 0.2), expr="joy")}},
               linhas=1, layout="vertical", callout=[call(0.1, "NINGUÉM NUNCA VIU…", "azul"), call(round(d[3] * 0.5, 2), "MAS EU QUERO!", "rosa")]),
    {"linhas": 2, "cenario": JARDIM, "camera": corpo(1300), "fx": ["estrelas"],
     "callout": [call(0.1, "E MAIS!", "verde"), call(round(d[4] * 0.3, 2), "DE GOIABA? QUERO!", "rosa")],
     "atores": {JO: a(850, ("cheguei", 0.0), ("wave", round(d[4] * 0.35, 2)), turn=0.35, expr="joy"),
                FM: a(1750, ("wave", round(d[4] * 0.4, 2)), turn=-0.35)}},
    {"linhas": 1, "cenario": SALA, "camera": BU(1300), "callout": [call(0.1, "DE BANANA? QUERO!", "amarelo")],
     "atores": {LU: a(1300, ("eat", 0.2), segura="banana")}},
    {"linhas": 1, "cenario": COZ, "camera": cab(1300), "callout": [call(0.1, "DE JILÓ?", "verde")],
     "atores": {LU: a(1300, ("look_around", 0.1), segura="jilo", expr="surprised")}},
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "tremor": [round(tno, 2)],
     "callout": [call(0.1, "HÃ?!", "vermelho"), call(round(tno, 2), "DESSA EU NÃO QUERO!", "roxo")],
     "atores": {LU: a(800, ("careta", 0.2), turn=0.35, segura="jilo"), LA: a(1800, ("laugh", round(tno, 2)), turn=-0.35)}},
]


# ───────── 2º verso: a NOVIDADE — pamonha de chocolate! ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
tch = em(T[6][0], T[6][2], "chocolate", default=round(d[6] * 0.4, 2))
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": QR, "camera": corpo(1300), "callout": [call(0.2, "NO OUTRO DIA, ADIVINHA…", "azul")],
     "objetos": {"cama": obj("cama", 1300, CHAO + 20, 0.75, d[0], z=1),
                 "len": obj("lencol", 1300, CHAO - 120, 0.7, d[0], z=4, fixo={"arrumado": 1.0})},
     "atores": {LA: a(1300, ("acordar", 0.2), y=CHAO - 120, z=2)}},
    {"linhas": 1, "cenario": RUA, "camera": corpo(1300, 1450), "callout": [call(0.2, "BUZINOU O CARRO DE NOVO!", "amarelo")],
     "objetos": carro(d[1], 150, 1050, buzina=(0.3, 1.2), key="car8"),
     "atores": {LA: anda(a(2300, turn=-0.4, expr="joy"), 1800, d[1], como="run")}},
    {"linhas": 1, "cenario": RUA, "camera": BU(1300), "callout": [call(0.2, "OLHA A NOVIDADE, GENTE!", "laranja")],
     "atores": {VC: a(1300, ("cheguei", 0.1), expr="joy")}},
    {"linhas": 1, "cenario": RUA, "camera": corpo(1200), "fx": ["notas"], "callout": [call(0.2, "PAMONHA PRA TODO O POVO!", "verde")],
     "objetos": carro(d[3], 2150, buzina=(0.5,), key="car9", depth=0.55),
     "atores": {VZ: fundo(a(1250, ("dance", 0.0, "balanco"), turn=0.35, expr="joy"), 0.72),
                JO: fundo(a(550, ("dance", 0.1, "pezinho"), turn=0.35), 0.7), FM: fundo(a(0, ("wave", 0.2), turn=0.35), 0.7)}},
    {"linhas": 1, "cenario": RUA, "camera": {"x": 1300, "y": 520, "zoom": 1.6, "zoom_fim": 1.7}, "callout": [call(0.2, "TINHA UMA DIFERENTE…", "roxo")],
     "atores": {VC: a(1300, ("entregar", 0.2), segura="pamonha_chocolate", expr="sly")}},
    R.dividida({"cenario": RUA, "camera": {"x": 1300, "y": 540, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LA: a(1300, ("pensar", 0.1), turn=0.3)}},
               {"cenario": CASA, "camera": {"x": 1300, "y": 540, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LU: a(1300, ("look_around", 0.1), turn=-0.3, expr="sly")}},
               linhas=1, layout="diagonal", callout=[call(0.2, "MARRONZINHA, QUE MISTÉRIO…", "azul")]),
    {"linhas": 1, "cenario": RUA, "camera": cab(1300), "flash": True, "fx": ["estrelas"], "tremor": [round(tch, 2)],
     "callout": [call(round(tch, 2), "PAMONHA DE CHOCOLATE!", "rosa")],
     "atores": {LA: a(1300, ("zum", round(max(0.1, tch - 0.2), 2)), segura="pamonha_chocolate")}},
    {"linhas": 1, "cenario": CASA, "camera": corpo(1300), "fx": ["coracoes"], "callout": [call(0.2, "NINGUÉM ACREDITOU, É SÉRIO!", "laranja")],
     "atores": {VO: a(850, ("shock_reaction", 0.1), turn=0.35), VZ: a(1750, ("laugh", 0.3), turn=-0.35, expr="joy")}},
]


# ───────── intervalo 2 (instrumental): o piquenique da pamonha de chocolate ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
d1 = round(D2 * 0.36, 2)
d2 = round(D2 * 0.3, 2)
d3 = round(D2 - d1 - d2, 2)
R.partes["intervalo#2"] = [
    {"seg": d1, "cenario": PARQUE, "camera": corpo(1300), "fx": ["coracoes"], "titulo": "o piquenique da pamonha de chocolate",
     "objetos": {"mesa": obj("mesa", 1300, CHAO, 0.6, d1, z=1, fixo={"tom": 2.0}), **gato(d1, 2150, key="gt2", miau=(1.5, 4.0))},
     "atores": {LA: a(750, ("eat", 0.3), ("sorriso", 2.5), turn=0.35, segura="pamonha_chocolate"),
                LU: a(1850, ("eat", 0.6), ("bacana", 3.0), turn=-0.35, segura="pamonha_chocolate")}},
    {**banda(d2, extra={VC: a(2350, ("dance", 0.0, "balanco"), turn=-0.3, expr="joy")}), "titulo": "a banda com o pamonheiro"},
    {"seg": d3, "cenario": RUA, "camera": corpo(1300, 1500), "fx": ["estrelas"], "titulo": "o carro da pamonha vai embora",
     "objetos": carro(d3, 1100, 2700, buzina=(0.4, 1.6, 3.0), key="car10"),
     "atores": {LA: fundo(a(650, ("wave", 0.2), turn=0.35), 0.8), FO: fundo(a(120, ("wave", 0.4), turn=0.35), 0.7)}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": CASA, "camera": cab(1300), "callout": [call(0.2, "E VOCÊ? PAMONHA DE QUÊ?", "laranja")],
     "atores": {LA: a(1300, ("apontar_camera", 0.1), segura="pamonha")}},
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
    {"linhas": 1, "seg": 3.2, "cenario": RUA, "camera": corpo(1300), "fx": ["notas"],
     "callout": [call(0.2, "OLHA A PAMONHA!", "verde"), call(1.5, "TCHAU!", "amarelo")],
     "objetos": carro(3.2, 1500, 2300, buzina=(0.3, 1.5), key="car11", depth=0.55),
     "atores": {LA: a(600, ("wave", 0.0), turn=0.35), LU: a(1050, ("wave", 0.1), turn=0.35)}},
    {"seg": round(dfim - 3.2, 2), "cenario": CASA, "camera": BU(1300), "flash": True, "fx": ["coracoes"],
     "callout": [call(0.3, "HUM!", "rosa")], "titulo": "o último nhac",
     "atores": {LA: a(900, ("eat", 0.2), ("sorriso", 1.6), turn=0.35, segura="pamonha_chocolate"),
                LU: a(1700, ("eat", 0.4), ("tocar", 1.8, "barriga"), turn=-0.35, segura="pamonha_aberta")}},
]


# ── vida no cenário: nuvens no céu, o gato em casa, o semáforo e o poste na rua ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    if cen in (RUA, CASA, CAMPO, JARDIM, PARQUE) and not any(k.startswith("nv") for k in ob):
        for i, x0 in enumerate(((300, 1700, 900, 2100)[j % 4], (1500, 600, 2000, 1100)[j % 4])):
            ob[f"nv{i}"] = obj("nuvem", x0, 240 + 50 * i, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 260)})
    if cen == CAMPO and not sb.get("tela_dividida"):
        for i, x0 in enumerate((350, 2250)):
            ob.setdefault(f"mt{i}", obj("moita", x0, CHAO + 30, 0.45, dd, z=1, lin={"onda": (0.0, round(dd, 1))}))
    if cen == RUA and not sb.get("tela_dividida") and not any(k.startswith("sem") for k in ob):   # o semáforo da esquina
        ob["sem"] = obj("semaforo", (2450, 150)[j % 2], CHAO + 20, 0.5, dd, z=1, fixo={"luz": float(j % 3)},
                        pts={"luz": [(round(dd * 0.5, 2), float((j + 1) % 3))]})
    if cen in (SALA, QR, COZ) and not sb.get("tela_dividida") and not any(k.startswith(("gt", "bat", "pan")) for k in ob) \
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

R.salvar("Roteiro de 38 'Olha a Pamonha!' (take inteiro, 2:49, E18, nota 4,7): o carro da pamonha (prop novo `carro_pamonha`, "
         "com alto-falante) e o pamonheiro vovô Ciço; itens novos pamonha / pamonha_aberta / pamonha_chocolate / jilo / milho; "
         "refrão com a fila e o 'quem quer? eu quero!'; ponte do jogo do 'quero!' (o jiló: careta do Luisinho); 2º verso: a "
         "pamonha de chocolate. Coadjuvantes só da turma de bichinhos. Gerado por scripts/roteiros/ep38_olha_a_pamonha.py.")

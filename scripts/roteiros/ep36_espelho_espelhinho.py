"""Roteiro verso a verso de 36 "Espelho, Espelhinho" (take 'Espelho, Espelhinho.wav', 2:36, nota 4,6; letra 5 a 8 anos)
→ canais/laurinha/musicas/36_espelho_espelhinho/roteiro.json.

A brincadeira de ESPELHO, contada como historinha que a criança entende antes do Luisinho:
  intro / 1º verso / 1º refrão — o espelho é DE VERDADE (moldura dourada com vidro): o "menino do espelho" (o REFLEXO, um
      segundo Luisinho atrás da moldura, virado para ele) faz tudo igual — levanta a mão, mostra a LÍNGUA (ação nova
      `lingua`)… e na careta, em vez de imitar, RI ("hi, hi!").
  intervalo 1 — o Luisinho sai para o lanchinho e a LAURINHA, de fininho, troca o espelho por uma MOLDURA VAZIA e se
      esconde atrás dela ("psiu! agora eu sou o espelho!").
  ponte (comandos) — o Luisinho dá os comandos olhando para a câmera e, na moldura, quem imita é a Laurinha (a criança
      vê, ele não: nunca os dois no mesmo quadro na ponte).
  2º verso — a VIRADA: ele chega pertinho, ouve a risada, a mão passa pelo "vidro"… era uma moldurinha! E do outro lado,
      rindo, a Laurinha.
  refrões 2 e 3 — a brincadeira de espelho com todo mundo: a dupla, vovó × vovô, os amigos (Bia, Davi, Nina, Mateo).
Padrão da Laurinha: escala 1,7, no máximo 2 personagens grandes por plano, BU; movimento B (pés no chão, danças largas,
"zum!"). O reflexo é o ator `reflexo` (personagem luisinho, `personagem` no roteiro) com z 1 atrás da moldura (z 2).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/ep36_espelho_espelhinho.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, LA, LU, Roteiro, cab, call, corpo  # noqa: E402

R = Roteiro("laurinha/ep36-espelho-espelhinho", "36_espelho_espelhinho", "luisinho")
QUARTO, QR, SALA, COZ, JARDIM, CASA = "plano_quarto_azul", "plano_quarto_rosa", "plano_sala", "plano_cozinha", "plano_jardim", "plano_casa_frente"
VO, VZ, MA, BIA, DAVI, NINA, MATEO = "vovo", "vovozinho", "mamae", "bia", "davi", "nina", "mateo"
RF = "reflexo"                      # o "menino do espelho": um segundo Luisinho atrás da moldura
CHAO = 930
MX = 1750                           # onde fica o espelho (a moldura) no quarto do Luisinho
MOL_D = 0.86                        # tamanho da moldura: o vão mostra o reflexo inteiro, a moldura cabe na tela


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


def moldura(d, x=MX, vidro=1.0, brilho=(0.4,), key="mol", lin=None):
    """o ESPELHO de pé (moldura dourada). vidro 1 = espelho de verdade; 0 = era só uma moldurinha vazia."""
    pts = {"brilho": [p for t in brilho for p in ((round(t, 2), 1.0), (round(t + 0.5, 2), 0.0))]} if brilho else None
    return {key: obj("moldura", x, CHAO + 30, MOL_D, d, z=2, fixo={"vidro": vidro, "brilho": 0.0}, lin=lin, pts=pts)}


def reflexo(*acoes, x=MX, turn=-0.35, **kw):
    """o 'menino do espelho': o Luisinho atrás da moldura, virado para quem está na frente (z 1 = atrás do vidro)."""
    return a(x, *acoes, turn=turn, personagem=LU, z=1, **kw)


def atras(quem, *acoes, x=MX, turn=-0.35, **kw):
    """quem está ATRÁS da moldura (z 1)."""
    return a(x, *acoes, turn=turn, z=1, **kw)


def gato(d, x, y=CHAO + 30, depth=0.6, z=4, lado=-1.0, miau=(), key="gt", lin_x=None):
    pts = {"miau": [p for t in miau for p in ((round(t, 2), 1.0), (round(t + 0.4, 2), 0.0))]} if miau else None
    lin = {"rabo": (0.0, round(max(0.6, d) * 1.5, 2))}
    if lin_x:
        lin["x"] = lin_x
    return {key: obj("gato", x, y, depth, d, z=z, fixo={"lado": lado, "y": y}, lin=lin, pts=pts)}


def em(t0, versos, *alvos, default=0.4):
    return R.tp(t0, versos, *alvos, default=default)


CAM_ESP = {"x": MX, "y": 520, "zoom": 1.4, "zoom_fim": 1.48}          # de pertinho no espelho
CAM_DUO = {"x": 1380, "y": 545, "zoom": 1.1, "zoom_fim": 1.15}        # o Luisinho e o espelho no mesmo quadro


def duo(d, acao_lu, acao_rf=None, vidro=1.0, quem_atras=None, cam=None, call_=None, fx=None, extra=None, brilho=(0.4,), obj_extra=None, **kw):
    """o par ESPELHO: o Luisinho na frente (virado para a moldura) e, atrás do vidro, o reflexo (ou quem estiver lá)."""
    acao_rf = acao_rf or acao_lu
    at = {LU: a(780, *acao_lu, turn=0.35, **kw)}
    if quem_atras is None:
        at[RF] = reflexo(*acao_rf, **kw)
    elif quem_atras:
        at[quem_atras] = atras(quem_atras, *acao_rf)
    p = {"cenario": QUARTO, "camera": cam or CAM_DUO, "objetos": moldura(d, vidro=vidro, brilho=brilho) | (obj_extra or {}),
         "atores": at | (extra or {})}
    if call_:
        p["callout"] = call_
    if fx:
        p["fx"] = fx
    return p


def no_espelho(d, *acoes, quem=RF, vidro=1.0, call_=None, fx=None, brilho=(0.3,), cam=None):
    """close NA MOLDURA: só quem está atrás do vidro."""
    at = {quem: reflexo(*acoes) if quem == RF else atras(quem, *acoes)}
    p = {"cenario": QUARTO, "camera": cam or CAM_ESP, "objetos": moldura(d, vidro=vidro, brilho=brilho), "atores": at}
    if call_:
        p["callout"] = call_
    if fx:
        p["fx"] = fx
    return p


# ───────── intro ─────────
T = R.tempos("intro#1", [{"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 0.0}])
d = dur(T)
R.partes["intro#1"] = [
    {"linhas": 1, **duo(d[0], [("dance", 0.0, "festa")], fx=["estrelas"],
                        call_=[call(0.4, "ESPELHO, ESPELHINHO!", "azul"), call(round(d[0] * 0.6, 2), "ZUM, ZUM!", "amarelo")]),
     "titulo": "espelho, espelhinho"},
    {"linhas": 1, **no_espelho(d[1], ("wave", 0.1), ("zum", round(d[1] * 0.5, 2)), call_=[call(0.2, "ESPELHO, ESPELHINHO!", "rosa")])},
    {"linhas": 1, "cenario": "danca_raios_amarelo", "camera": GCAM, "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "LAURINHA E LUISINHO!", "roxo")],
     "atores": {LA: g(640, ("wave", 0.1), turn=0.25) | {"depth": 1.05}, LU: g(1280, ("wave", 0.2), turn=-0.25) | {"depth": 1.05}}},
    {"seg": max(0.6, d[3]), **duo(d[3], [("dance", 0.0, "bracos")], cam=corpo(1400, 1500), fx=["notas"],
                                  extra={}), "titulo": "o menino do espelho dança igualzinho",
     "objetos": {**moldura(d[3]), **gato(d[3], 330, lado=1.0, miau=(round(d[3] * 0.5, 2),)),
                 "cx": obj("caixa_brinquedos", 2350, CHAO + 20, 0.55, d[3], z=4, pts={"carrinho": [(round(d[3] * 0.6, 2), 1.0)]})}},
]


# ───────── 1º verso: o espelho de verdade… que ri ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
R.partes["verso#1"] = [
    {"linhas": 1, **duo(d[0], [("look_around", 0.1)], call_=[call(0.2, "OLHEI NO ESPELHO…", "azul")])},
    {"linhas": 1, **no_espelho(d[1], ("wave", 0.2), call_=[call(0.2, "UM MENINO ALI!", "laranja")], fx=["estrelas"])},
    {"linhas": 1, **duo(d[2], [("wave", 0.1)], call_=[call(0.2, "LEVANTEI A MÃO…", "verde")])},
    R.dividida({"cenario": QUARTO, "camera": cab(1300), "atores": {LU: a(1300, ("laugh", 0.1))}},
               {**no_espelho(d[3], ("wave", 0.0), ("laugh", 0.6))},
               linhas=1, layout="diagonal", callout=[call(0.1, "ELE LEVANTOU! HA, HA!", "amarelo")]),
    {"linhas": 1, "cenario": QUARTO, "camera": cab(1300), "callout": [call(0.2, "MOSTREI A LÍNGUA…", "rosa")],
     "atores": {LU: a(1300, ("lingua", 0.1))}},
    {"linhas": 1, **no_espelho(d[5], ("lingua", 0.1), call_=[call(0.2, "ELE MOSTROU PRA MIM!", "roxo")],
                               cam={"x": MX, "y": 520, "zoom": 1.75, "zoom_fim": 1.85})},
    {"linhas": 1, "cenario": QUARTO, "camera": cab(1300), "callout": [call(0.2, "FIZ UMA CARETA…", "verde")],
     "atores": {LU: a(1300, ("careta", 0.1))}},
    {"linhas": 1, **duo(d[7], [("careta", 0.0)], [("laugh", 0.2)], fx=["coracoes"], cam=CAM_DUO,
                        call_=[call(0.3, "E ELE RIU: HI, HI!", "laranja")])},
]


# ───────── refrão: espelho, espelhinho! faz igual a mim! faz assim, assim! ─────────
def par_fundo(cen, c1, c2, st, turn=0.3, x1=640, x2=1280, **kw):
    """dois de frente um pro outro, fazendo IGUALZINHO (o espelho), num fundo colorido."""
    return {c1: g(x1, ("dance", 0.0, st), turn=turn) | {"depth": 1.05} | kw.get("k1", {}),
            c2: g(x2, ("dance", 0.0, st), turn=-turn) | {"depth": 1.05} | kw.get("k2", {})}


REF = {
    1: dict(duo=dict(), fundo=("danca_xadrez_azul", LU, RF, "bracos"), divide=(LU, RF, "twist"), close=(LU, QUARTO)),
    2: dict(duo=dict(quem_atras=LA, vidro=0.0), fundo=("danca_bolinhas_rosa", LA, LU, "cintura"), divide=(LA, LU, "festa"), close=(LA, QR)),
    3: dict(sala=(VO, VZ), fundo=("danca_raios_verde", BIA, DAVI, "bracos"), fundo2=("danca_xadrez_laranja", NINA, MATEO, "cintura"),
            divide=(LA, LU, "twist"), close=(LU, SALA)),
}


def refrao(n):
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 2}] * (linhas // 2))
    out = []
    cfg = REF[n]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tv = em(t0, versos, "assim", "igual", default=round(dd * 0.55, 2))
        cal = [call(0.1, "ESPELHO, ESPELHINHO!", "azul"), call(round(tv, 2), "FAZ IGUAL A MIM!" if i % 2 == 0 else "FAZ ASSIM, ASSIM!", "rosa")]
        if i % 4 == 0:
            if n == 3:                                     # a vovó e o vovô brincando de espelho na sala
                c1, c2 = cfg["sala"]
                out.append({"linhas": 2, "cenario": SALA, "camera": corpo(1300), "fx": ["notas"], "callout": cal,
                            "objetos": gato(dd, 1300, depth=0.5, key="gt0", miau=(round(dd * 0.5, 2),)),
                            "atores": {c1: a(850, ("dance", 0.0, "balanco"), turn=0.35, expr="joy"),
                                       c2: a(1750, ("dance", 0.0, "balanco"), turn=-0.35, expr="joy")}})
            else:
                cx = obj("caixa_brinquedos", 330, CHAO + 20, 0.55, dd, z=4, pts={"carrinho": [(round(dd * 0.4, 2), 1.0)]})
                out.append({"linhas": 2, **duo(dd, [("dance", 0.0, "festa")], fx=["notas"], call_=cal, obj_extra={"cx": cx}, **cfg["duo"])})
        elif i % 4 == 1:
            cen, c1, c2, st = cfg["fundo"] if (n != 3 or i < 4) else cfg["fundo2"]
            k2 = {"personagem": LU} if c2 == RF else {}
            out.append({"linhas": 2, "cenario": cen, "camera": GCAM, "fx": ["estrelas"], "flash": n == 1 and i == 1, "callout": cal,
                        "atores": par_fundo(cen, c1, c2, st, k2=k2)})
        elif i % 4 == 2:
            c1, c2, st = cfg["divide"]
            pa = {"cenario": QUARTO if n < 3 else SALA, "camera": cab(1300), "atores": {c1: a(1300, ("dance", 0.0, st), turn=0.2)}}
            if c2 == RF:
                pb = no_espelho(dd, ("dance", 0.0, st), cam={"x": MX, "y": 520, "zoom": 1.75, "zoom_fim": 1.85})
            else:
                pb = {"cenario": QR if n < 3 else COZ, "camera": cab(1300), "atores": {c2: a(1300, ("dance", 0.0, st), turn=-0.2)}}
            out.append(R.dividida(pa, pb, linhas=2, layout="vertical", callout=cal))
        else:
            q, cen = cfg["close"]
            out.append({"linhas": 2, "cenario": cen, "camera": cab(1300), "fx": ["estrelas"],
                        "callout": [call(round(tv, 2), "FAZ ASSIM, ASSIM!", "rosa")],
                        "atores": {q: a(1300, ("pentear", 0.0) if q == LA else ("dance", 0.0, "festa"),
                                        ("apontar_camera", round(max(0.3, tv - 0.1), 2)))}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1: a Laurinha troca o espelho! ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 4.0}, {"seg": 4.6}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, **duo(d[0], [("zum", 0.1)], call_=[call(0.2, "ZUM, ZUM, QUE MASSA!", "laranja")])},
    {"linhas": 1, "cenario": "danca_bolinhas_amarelo", "camera": GCAM, "fx": ["estrelas"], "callout": [call(0.1, "LAURINHA E LUISINHO!", "roxo")],
     "atores": {LA: g(640, ("cheguei", 0.1), turn=0.25) | {"depth": 1.05}, LU: g(1280, ("zum", 0.15), turn=-0.25) | {"depth": 1.05}}},
    {"seg": max(0.6, d[2]), "cenario": QUARTO, "camera": corpo(1300), "titulo": "o Luisinho vai lanchar",
     "callout": [call(0.3, "LANCHINHO!", "verde")], "objetos": {**moldura(d[2], brilho=()), **gato(d[2], 2350, lado=-1.0, key="gt3")},
     "atores": {LU: anda(a(1100, turn=-0.4, expr="joy"), -300, d[2], como="run", t0=0.3)}},
    {"seg": max(0.6, d[3]), "cenario": QUARTO, "camera": corpo(1300, 1450), "titulo": "a Laurinha troca o espelho",
     "callout": [call(0.4, "PSIU!", "roxo"), call(round(d[3] * 0.55, 2), "TROCOU O ESPELHO!", "laranja")],
     "objetos": moldura(d[3], x=1100, vidro=0.0, brilho=(), lin={"x": (1100, MX)}),
     "atores": {LA: anda(a(700, turn=0.4, expr="sly"), MX - 350, d[3], como="sneak")}},
    {"seg": max(0.6, d[4]), **no_espelho(d[4], ("ajeitar_laco", 0.2), ("estatua", round(d[4] * 0.55, 2)), quem=LA, vidro=0.0, brilho=(),
                                         call_=[call(0.4, "SHHH…", "azul"), call(round(d[4] * 0.5, 2), "AGORA EU SOU O ESPELHO!", "rosa")]),
     "titulo": "a Laurinha virou o espelho"},
]
R.partes["intervalo#1"][4]["atores"][LA]["expr"] = "sly"


# ───────── ponte: os comandos (a Laurinha imita na moldura; o Luisinho nem percebe) ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 2 + [{"linhas": 2}, {"linhas": 2}, {"linhas": 1}, {"linhas": 2}])
d = dur(T)
tcg = em(T[2][0], T[2][2], "congela", default=round(d[2] * 0.4, 2))
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": cab(1050), "callout": [call(0.1, "MÃO NA CABEÇA!", "vermelho")],
     "atores": {LU: a(1050, ("tocar", 0.1, "cabeca"))}},
    {"linhas": 1, **no_espelho(d[1], ("dance", 0.0, "cintura"), quem=LA, vidro=0.0, brilho=(), call_=[call(0.1, "MÃO NA CINTURA!", "laranja")])},
    R.dividida({"cenario": QUARTO, "camera": BU(1050), "atores": {LU: a(1050, ("jump", 0.05, 110), ("estatua", round(tcg, 2)))}},
               no_espelho(d[2], ("jump", 0.1, 110), ("estatua", round(tcg + 0.05, 2)), quem=LA, vidro=0.0, brilho=()),
               linhas=2, layout="vertical", callout=[call(0.05, "PULA DE LADO…", "verde"), call(round(tcg, 2), "E CONGELA! QUE FIGURA!", "roxo")]),
    {"linhas": 2, "cenario": QUARTO, "camera": BU(1050), "callout": [call(0.1, "E MAIS!", "verde"), call(round(d[3] * 0.35, 2), "MÃO NO JOELHO!", "azul")],
     "atores": {LU: a(1050, ("cheguei", 0.0), ("tocar", round(d[3] * 0.35, 2), "joelho"))}},
    {"linhas": 1, **no_espelho(d[4], ("tampar_nariz", 0.1), quem=LA, vidro=0.0, brilho=(), call_=[call(0.1, "MÃO NO NARIZ!", "laranja")])},
    R.dividida({"cenario": QUARTO, "camera": cab(1050), "atores": {LU: a(1050, ("sorriso", 0.2))}},
               no_espelho(d[5], ("sorriso", 0.3), quem=LA, vidro=0.0, brilho=(0.8,), cam={"x": MX, "y": 520, "zoom": 1.75, "zoom_fim": 1.85}),
               linhas=2, layout="diagonal", callout=[call(0.1, "AGORA UM SORRISO…", "rosa"), call(round(d[5] * 0.5, 2), "BEM GRANDE E FELIZ!", "amarelo")]),
]


# ───────── 2º verso: a VIRADA — não era espelho, era uma moldurinha! ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
tla = em(T[7][0], T[7][2], "laurinha", default=round(d[7] * 0.4, 2))
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": {"x": 900, "y": 580, "zoom": 1.32, "zoom_fim": 1.45, "x_fim": 1100},
     "callout": [call(0.2, "CHEGUEI BEM PERTINHO…", "azul")],
     "atores": {LU: anda(a(800, turn=0.4), 1150, d[0], como="sneak")}},
    {"linhas": 1, "cenario": QUARTO, "camera": cab(1500), "callout": [call(0.2, "OLHANDO COM ATENÇÃO…", "roxo")],
     "atores": {LU: a(1500, ("pensar", 0.1), turn=0.3)}},
    {"linhas": 1, "cenario": QUARTO, "camera": cab(1150), "callout": [call(0.3, "HI, HI, HI!", "rosa")], "tremor": [0.3],
     "atores": {LU: a(1150, ("shock_reaction", 0.2), turn=0.3)}},
    {"linhas": 1, "cenario": QUARTO, "camera": BU(1500), "callout": [call(0.2, "E ME DEU A MÃO?!", "laranja")],
     "atores": {LU: a(1500, ("receber", 0.1), turn=0.4, expr="surprised")}},
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1500), "callout": [call(0.2, "NÃO ERA ESPELHO, NÃO!", "verde")],
     "objetos": moldura(d[4], vidro=0.0, brilho=()),
     "atores": {LU: a(1400, ("point", 0.2), turn=0.4, expr="surprised")}},
    {"linhas": 1, "cenario": QUARTO, "camera": CAM_ESP, "fx": ["estrelas"], "callout": [call(0.2, "ERA UMA MOLDURINHA!", "amarelo")],
     "objetos": {**moldura(d[5], vidro=0.0, brilho=(0.3,)), **gato(d[5], MX - 120, depth=0.5, z=1, lado=1.0, lin_x=(MX - 220, MX + 160), key="gt1")}},
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1300, 1700), "callout": [call(0.3, "E DO OUTRO LADO, RINDO…", "roxo")],
     "objetos": moldura(d[6], vidro=0.0, brilho=()),
     "atores": {LU: a(1150, ("look_around", 0.1), turn=0.35), LA: atras(LA, ("laugh", 0.3), x=2150, turn=-0.35)}},
    {"linhas": 1, "cenario": QUARTO, "camera": BU(1600), "flash": True, "fx": ["coracoes"], "tremor": [round(tla, 2)],
     "callout": [call(round(tla, 2), "TAVA A LAURINHA!", "rosa")],
     "objetos": moldura(d[7], vidro=0.0, brilho=(round(tla, 2),)),
     "atores": {LU: a(950, ("shock_reaction", 0.0), ("laugh", round(tla + 0.5, 2)), turn=0.35),
                LA: atras(LA, ("zum", round(max(0.2, tla - 0.2), 2)))}},
]


# ───────── intervalo 2 (instrumental): o espelho virou brincadeira de todo mundo ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
d1 = round(D2 * 0.36, 2)
d2 = round(D2 * 0.32, 2)
d3 = round(D2 - d1 - d2, 2)
R.partes["intervalo#2"] = [
    {"seg": d1, "cenario": JARDIM, "camera": corpo(1300), "fx": ["notas"], "titulo": "o espelho no jardim",
     "objetos": {**moldura(d1, x=1450, vidro=0.0, brilho=(0.8,)), **gato(d1, 2150, lado=-1.0, miau=(1.2,), key="gt2"),
                 "bal": obj("balao", 1800, CHAO - 40, 0.5, d1, z=3, fixo={"cor": 2.0, "enche": 1.0}, lin={"balanco": (0.0, round(d1, 1))})},
     "atores": {DAVI: a(350, ("dance", 0.0, "bracos"), turn=0.35), MATEO: atras(MATEO, ("dance", 0.0, "bracos"), x=1450)}},
    {"seg": d2, "cenario": SALA, "camera": corpo(1300), "fx": ["coracoes"], "titulo": "a vovó e o vovô no espelho",
     "objetos": moldura(d2, x=1650, vidro=0.0, brilho=(0.6,)),
     "atores": {VZ: a(820, ("dance", 0.0, "balanco"), turn=0.35, expr="joy"), VO: atras(VO, ("dance", 0.0, "balanco"), x=1650, expr="joy")}},
    {"seg": d3, "cenario": CASA, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "todo mundo faz igual",
     "objetos": {"pipa": obj("pipa", 1900, 330, 0.45, d3, z=0, lin={"x": (1900, 2150), "y": (330, 280)})},
     "atores": {BIA: fundo(a(250, ("dance", 0.05, "festa"), turn=0.3), 0.8), LA: a(1000, ("dance", 0.0, "festa"), turn=0.35),
                LU: a(1850, ("dance", 0.0, "festa"), turn=-0.35)}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4 + [{"seg": 0.0}])
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": cab(1300), "callout": [call(0.2, "E VOCÊ? IMITA QUEM?", "laranja")],
     "atores": {LU: a(1300, ("apontar_camera", 0.1))}},
    {"linhas": 1, "cenario": "danca_raios_verde", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {NINA: g(640, ("bacana", 0.2), turn=0.2) | {"depth": 1.0}}},
    {"linhas": 1, "cenario": CASA, "camera": BU(1300), "callout": [call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")],
     "atores": {LA: a(880, ("point", 0.1), turn=0.3), MA: a(1720, ("wave", 0.2), turn=-0.3)}},
    {"linhas": 1, "cenario": "danca_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {LU: g(560, ("point", 0.2), ("zum", max(0.6, round(d[3] - 1.4, 2))), turn=0.2) | {"depth": 1.0}}},
    {"seg": max(0.6, d[4]), **duo(d[4], [("abraco", 0.1)], quem_atras=False, vidro=0.0, brilho=(0.5,), cam=CAM_DUO,
                                  extra={LA: a(1450, ("abraco", 0.15), turn=-0.35)}),
     "titulo": "o abraço na frente da moldura"},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": 2.6, "cenario": QUARTO, "camera": corpo(1400), "fx": ["notas"],
     "callout": [call(0.2, "ESPELHO, ESPELHINHO!", "azul"), call(1.3, "TCHAU!", "amarelo")],
     "objetos": {**moldura(2.6, vidro=0.0, brilho=()), **gato(2.6, 700, lado=1.0, key="gt5", miau=(1.2,))},
     "atores": {LU: a(1050, ("wave", 0.0), turn=0.35), LA: atras(LA, ("wave", 0.1))}},
    {"seg": round(dfim - 2.6, 2), **no_espelho(dfim - 2.6, ("sorriso", 0.1), quem=LA, vidro=0.0, brilho=(0.2, 0.9),
                                               call_=[call(0.2, "PISCA!", "rosa")], fx=["estrelas"]),
     "flash": True, "titulo": "a Laurinha no retrato"},
]


# ── vida no cenário: o gato passeia pelo quarto; nuvens lá fora ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    if cen in (JARDIM, CASA) and not any(k.startswith("nv") for k in ob):
        x0 = (300, 1700, 900, 2100)[j % 4]
        ob["nv"] = obj("nuvem", x0, 260, 0.32, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 280)})
    if cen in (QUARTO, QR, SALA, COZ) and not sb.get("tela_dividida") and not any(k.startswith("gt") for k in ob) \
            and len(sb.get("atores") or {}) <= 2 and "joinha" not in ob:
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

R.salvar("Roteiro de 36 'Espelho, Espelhinho' (take inteiro, 2:36, nota 4,6): o espelho de verdade com o REFLEXO (um 2º "
         "Luisinho atrás da moldura) que imita tudo e ri na careta; a Laurinha troca o espelho por uma moldura vazia no "
         "intervalo e imita os comandos da ponte; a virada no 2º verso (era uma moldurinha!); refrões de espelho com a "
         "turma (vovó × vovô, Bia, Davi, Nina, Mateo). Prop novo `moldura`, ação nova `lingua`. "
         "Gerado por scripts/roteiros/ep36_espelho_espelhinho.py.")

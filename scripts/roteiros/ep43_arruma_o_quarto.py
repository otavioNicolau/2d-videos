"""Roteiro verso a verso de 43 "Arruma o Quarto!" (take "Arruma o Quarto!", 2:56, 143,6 BPM, Luisinho v2; letra na receita
dos Fofolucos, tema trocado em 14/12 a pedido do usuário: dia a dia da criança) → canais/laurinha/musicas/43_arruma_o_quarto/
roteiro.json.

O fio do clipe é o QUARTO DO LUISINHO (plano_quarto_azul) e a ideia "genial": esconder tudo DEBAIXO DA CAMA.
Objetos novos (todos da letra): a cama ganhou os canais `bagunca` (o que foi escondido aparece pelas bordas), `sobe` (a pilha
de brinquedos LEVANTA a cama) e `lanche` (o sanduíche no colchão); `comoda` (a gaveta abre com o carrinho dentro);
`brinquedo` solto (carrinho, pião rodando, sanduíche…); itens de mão `piao`, `sanduiche` e `meia`; passo novo "arruma"
(pega e joga, uma mão de cada lado). 1º verso = a bagunça da letra, cada coisa no seu lugar (meia no chão, carrinho na
gaveta, lanche no colchão), a mamãe manda arrumar, demora… e a ideia. Refrão = o passo "arruma" + jogar debaixo da cama
(a bagunça vai aparecendo pelas bordas) + "ninguém vai ver" (pose de estátua inocente). Ponte = comandos (abaixa e pega a
meia, levanta o carrinho, empurra, cabe mais um — a cama já sobe). 2º verso = a VIRADA: a mamãe elogia o "quarto
arrumadão", a cama SOBE, voam meia e pião; ela ri, os três arrumam juntinhos na cômoda e vão brincar lá fora (quintal).
Contexto (07/12): só o que a letra traz — o quarto, a cama, a cômoda, a meia, o carrinho, o pião, o lanche, a mamãe, o
quintal do "lá fora" (+ o papai do convite). Padrão da Laurinha: escala 1,7, adulto 1,3×, BU, movimento B.
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/ep43_arruma_o_quarto.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, LA, LU, Roteiro, busto, cab, call, corpo  # noqa: E402

R = Roteiro("laurinha/ep43-arruma-o-quarto", "43_arruma_o_quarto", "luisinho")
QUARTO, SALA, CASA = "plano_quarto_azul_cama", "plano_sala", "plano_casa_frente"   # _cama: sem o abajur (parecia chapéu na cabeceira)
MA, PA = "mamae", "papai"
CHAO = 930
X_CAMA, X_COMODA = 2150, 500            # o mundo do quarto: a cômoda à esquerda, a cama à direita
# planos da cama (a câmera não passa de ~1725, borda do cenário): a cama no centro do quadro, uma criança de cada lado
X_CAMA_C, CAM_C = 1700, {"x": 1700, "y": 540, "zoom": 1.15, "zoom_fim": 1.22}
CARRINHO, PIAO, SANDUICHE, URSO, LIVRO = 0, 1, 2, 3, 4


def dur(T):
    return [round(t1 - t0, 2) for t0, t1, _ in T]


def a(x, *acoes, turn=0.0, **kw):
    out = []
    for ac in acoes:
        do, t = ac[0], (ac[1] if len(ac) > 1 else 0.0)
        d = {"t": round(t, 2), "do": do, "dur": "resto"}
        if do == "dance":
            d["style"] = ac[2] if len(ac) > 2 else "festa"
        elif do == "jump":
            d = {"t": round(t, 2), "do": "jump", "dur": 0.8, "height": ac[2] if len(ac) > 2 else 150}
        elif isinstance(ac[-1], dict):
            d.update(ac[-1])
        elif len(ac) > 2:
            d["dur"] = ac[2]
        out.append(d)
    return {"x": x, "turn": turn, "acoes": out, **kw}


def ma(x, *acoes, **kw):
    kw.setdefault("expr", "joy")
    return a(x, *acoes, **kw)


def g(x, *acoes, turn=0.0, **kw):
    return a(x, *acoes, turn=turn, y=1010, depth=0.85, **kw)


def BU(x=1300, y=580):
    return {"x": x, "y": y, "zoom": 1.32, "zoom_fim": 1.38}


def LARGO(x=1300):
    return {"x": x, "y": 560, "zoom": 1.0, "zoom_fim": 1.06}


def ks(*muda, fixo=None):
    k = [{"t": 0.0, "pose": dict(fixo or {}), "ease": "step"}]
    k += [{"t": round(t, 2), "pose": p, "ease": e} for t, p, e in muda]
    return {"keys": k}


def obj(id_, x, y, depth, d, z=1, fixo=None, lin=None, pts=None):
    d = max(0.6, d)
    ks_ = [{"t": 0.0, "pose": dict(fixo or {}), "ease": "step"}]
    for c, (v0, v1) in (lin or {}).items():
        ks_[0]["pose"][c] = float(v0)
        ks_.append({"t": round(d - 0.06, 2), "pose": {c: float(v1)}, "ease": "linear"})
    for c, vs in (pts or {}).items():
        ks_ += [{"t": round(t, 2), "pose": {c: float(v)}, "ease": "out"} for t, v in vs]
    return {"id": id_, "x": x, "y": y, "z": z, "depth": depth, "keys": sorted(ks_, key=lambda k: k["t"])}


def em(t0, versos, *alvos, default=0.4):
    return R.tp(t0, versos, *alvos, default=default)


# ── o quarto: cama, cômoda e o que está no chão ──
def cama(d, bag=0.0, sobe=0.0, lanche=0.0, pts=None, lin=None, x=X_CAMA, depth=0.5):
    return {"cama": obj("cama", x, CHAO, depth, d, z=1, fixo={"bagunca": bag, "sobe": sobe, "lanche": lanche}, lin=lin, pts=pts)}


def comoda(d, gaveta=0.0, carrinho=1.0, meia=0.0, pts=None, x=X_COMODA):
    return {"com": obj("comoda", x, CHAO - 10, 0.5, d, z=1, fixo={"gaveta": gaveta, "carrinho": carrinho, "meia": meia}, pts=pts)}


def brinq(tipo, x, d, key, tam=1.5, depth=0.5, y=CHAO + 30, z=4, lin=None, pts=None, ang=0.0):
    fixo = {"tipo": float(tipo), "tam": tam, "ang": ang}
    if tipo == PIAO and not (lin and "fase" in lin):
        lin = dict(lin or {}, fase=(0.0, round(max(0.6, d) * 6, 2)))              # o pião sempre rodando
    return {key: obj("brinquedo", x, y, depth, d, z=z, fixo=fixo, lin=lin, pts=pts)}


def meia(x, d, key="meia", cor=1.0, suja=0.0, lin=None, pts=None, depth=0.32, y=CHAO + 30, z=4):
    return {key: obj("meia", x, y, depth, d, z=z, fixo={"cor": cor, "suja": suja}, lin=lin, pts=pts)}


def baguncado(d, sem=()):
    """o quarto de pernas pro ar (antes de esconder): meias no chão, pião rodando, ursinho e livrinho jogados."""
    o = {**cama(d, lanche=1.0), **comoda(d, gaveta=1.0)}
    o.update(meia(1150, d, "m1", cor=1.0))
    o.update(meia(2450, d, "m2", cor=2.0))
    o.update(brinq(PIAO, 1450, d, "pi", tam=1.4))
    o.update(brinq(URSO, 300, d, "ur", tam=1.3, depth=0.45))
    o.update(brinq(LIVRO, 2000, d, "li", tam=1.2, depth=0.45))
    for k in sem:
        o.pop(k, None)
    return o


def escondido(d, bag=1.0, **kw):
    """chão limpinho… e tudo debaixo da cama (aparecendo pelas bordas)."""
    return {**cama(d, bag=bag, **kw), **comoda(d, carrinho=0.0)}


def arrumado(d):
    return {**cama(d), **comoda(d, carrinho=0.0)}


def banda(d, cen=QUARTO, objetos=None):
    p = R.banda(cen, d, teclado=True, sax=LA, bateria=LU, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04})
    if objetos:
        p["objetos"].update(objetos)
    p["cantam"] = [LU]
    return p


def esconde(x, item, t, turn=0.4, como="enfiar", **kw):
    """segura o objeto e ENFIA debaixo da cama (agacha, empurra pra dentro, solta e levanta); na gaveta: `guardar`."""
    return a(x, ("segurar", max(0.0, t - 0.6), {"item": item}), (como, t, 1.3 if como == "enfiar" else 0.9), turn=turn, **kw)


# ───────── intro: a mamãe tá chegando! ─────────
T = R.tempos("intro#1", [{"seg": 3.7}, {"seg": 0.0}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 2.8}, {"seg": 0.0}])
d = dur(T)
tz = em(T[2][0], T[2][2], "zum", default=round(d[2] * 0.6, 2))
R.partes["intro#1"] = [
    {"seg": 3.7, "cenario": SALA, "camera": {"x": 1100, "y": 560, "zoom": 1.0, "zoom_fim": 1.08},
     "titulo": "a mamãe vem pelo corredor, de mãos na cintura",
     "atores": {MA: ma(600, ("walk", 0.1, {"to_x": 1500}), expr="neutral", turn=0.35)}},
    {"seg": 0.0, "cenario": QUARTO, "camera": LARGO(1350), "titulo": "e o quarto do Luisinho de pernas pro ar: meia no chão, pião rodando",
     "objetos": baguncado(d[1]),
     "atores": {LU: a(1650, ("sit", 0.0), ("segurar", 0.3, {"item": "carrinho"}), turn=-0.2),
                LA: a(750, ("dance", 0.0, "pulinho"), turn=0.3)}},
    {"linhas": 1, "cenario": QUARTO, "camera": busto(1300), "cantam": [LU],
     "callout": [call(0.1, "A MAMÃE TÁ CHEGANDO!", "vermelho"), call(round(tz, 2), "ZUM, ZUM!", "amarelo")],
     "atores": {LA: a(1300, ("take", 0.1), ("zum", round(tz, 2)), turn=-0.1)}},
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.1, "ESCONDE TUDO, RÁPIDO!", "laranja")],
     "objetos": baguncado(d[3], sem=("m2", "li", "pi")),
     "atores": {LU: a(550, ("run", 0.0, {"to_x": 1120}), ("slip", round(max(0.6, d[3] * 0.45), 2)), segura="carrinho",
                      turn=0.4)}},
    {"linhas": 1, "cenario": QUARTO, "camera": BU(1300), "flash": True, "fx": ["estrelas"], "cantam": [LU],
     "callout": [call(0.1, "LAURINHA E LUISINHO!", "rosa")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("cheguei", 0.1), turn=-0.35)}},
    {**banda(d[5]), "titulo": "a banda no quarto do Luisinho"},
    {"seg": 0.0, **R.dividida({"cenario": SALA, "camera": {"x": 1000, "y": 520, "zoom": 1.3, "zoom_fim": 1.38},
                               "atores": {MA: ma(700, ("walk", 0.0, {"to_x": 1150}), expr="neutral", turn=0.3)}},
                              {"cenario": QUARTO, "camera": {"x": 1650, "y": 580, "zoom": 1.4, "zoom_fim": 1.48},
                               "objetos": cama(d[6], lanche=1.0),
                               "atores": {LU: a(1550, ("look_around", 0.0), ("take", round(d[6] * 0.55, 2)), turn=-0.2)}},
                              layout="diagonal"),
     "titulo": "de um lado a mamãe vem vindo… do outro, o Luisinho olha a bagunça"},
]


# ───────── 1º verso: a bagunça da letra, cada coisa no seu lugar ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
tl = em(T[3][0], T[3][2], "lanche", default=round(d[3] * 0.3, 2))
ti = em(T[6][0], T[6][2], "ideia", default=round(d[6] * 0.6, 2))
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": LARGO(1350), "cantam": [LU], "callout": [call(0.1, "MEU QUARTO É UMA BAGUNÇA!", "azul")],
     "objetos": baguncado(d[0]),
     "atores": {LU: a(1250, ("look_around", 0.0), ("laugh", round(d[0] * 0.55, 2)), segura="carrinho")}},
    {"linhas": 1, "cenario": QUARTO, "camera": {"x": 1250, "y": 600, "zoom": 1.45, "zoom_fim": 1.52}, "cantam": [LU],
     "callout": [call(0.1, "TEM MEIA PELO CHÃO!", "verde")],
     "objetos": meia(900, d[1], "m1", cor=1.0, suja=0.6, depth=0.6, y=CHAO - 40, lin={"onda": (0.0, 2.0)}),
     "atores": {LU: a(1550, ("tampar_nariz", 0.2), turn=-0.25)}},
    {"linhas": 1, "cenario": QUARTO, "camera": {"x": 700, "y": 600, "zoom": 1.3, "zoom_fim": 1.36}, "cantam": [LU],
     "callout": [call(0.1, "CARRINHO NA GAVETA!", "laranja")],
     "objetos": comoda(d[2], pts={"gaveta": [(0.25, 0.0), (0.6, 1.0)]}),
     "atores": {LA: a(1200, ("point", 0.5), ("laugh", round(d[2] * 0.6, 2)), turn=-0.3)}},
    {"linhas": 1, "cenario": QUARTO, "camera": {"x": 1950, "y": 600, "zoom": 1.3, "zoom_fim": 1.36}, "cantam": [LU],
     "callout": [call(0.1, "E LANCHE NO COLCHÃO!", "vermelho")],
     "objetos": cama(d[3], lanche=1.0, pts={"lanche": [(round(tl + 0.35, 2), 0.0)]}),
     "atores": {LU: a(1500, ("look_around", 0.0), ("segurar", round(tl + 0.35, 2), {"item": "sanduiche"}),
                      ("comer", round(tl + 0.7, 2), {"item": "sanduiche"}), turn=0.3)}},
    {"linhas": 1, "cenario": QUARTO, "camera": busto(1300), "cantam": [LU], "callout": [call(0.1, "A MAMÃE DISSE: “ARRUMA!”", "roxo")],
     "atores": {MA: ma(1300, ("point", 0.3), expr="neutral")}},
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.1, "MAS ARRUMAR DEMORA…", "azul")],
     "objetos": baguncado(d[5], sem=("cama",)),
     "atores": {LU: a(1720, ("bocejar", 0.1), turn=-0.2), LA: a(880, ("espreguicar", 0.2), turn=0.3)}},
    {"linhas": 1, "cenario": QUARTO, "camera": cab(1300), "cantam": [LU], "fx": ["estrelas"],
     "callout": [call(0.1, "EU TIVE UMA IDEIA!", "amarelo")],
     "atores": {LU: a(1300, ("pensar", 0.0), ("point", round(max(0.4, ti), 2)))}},
    {"linhas": 1, "cenario": QUARTO, "camera": {"x": 1500, "y": 570, "zoom": 1.0, "zoom_fim": 1.07}, "cantam": [LU],
     "callout": [call(0.1, "ESCONDER TUDO… DEBAIXO DA CAMA!", "verde")],
     "objetos": cama(d[7], lanche=0.0),
     "atores": {LU: a(1550, ("point", 0.1), ("laugh", round(d[7] * 0.6, 2)), turn=0.35),
                LA: a(500, ("bacana", 0.4), turn=0.35)}},
]


# ───────── refrão: arruma, arruma, arruma o quarto! / debaixo da cama, rapidinho! / ninguém vai ver, tá tudo limpinho! ─────────
REF = {
    1: dict(fundo=("danca_xadrez_azul", "danca_bolinhas_amarelo"), itens=(("carrinho", "piao"), ("ursinho", "meia")),
            bag=(0.0, 0.45, 0.45, 1.0)),
    2: dict(fundo=("danca_raios_laranja", "danca_ondas_azul"), itens=(("livrinho", "piao"), ("ursinho", "carrinho")),
            bag=(1.0, 1.0, 1.0, 1.0)),
    3: dict(fundo=("danca_bolinhas_rosa",), itens=(("piao", "piao"),), bag=(0.0, 0.0)),
}


def refrao(n):
    cfg = REF[n]
    nl = 8 if n < 3 else 4
    T = R.tempos(f"refrao#{n}", [{"linhas": 1}] * nl)
    out = []
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        k, meta = i % 4, i // 4
        tr = em(t0, versos, "rapidinho", default=round(dd * 0.55, 2))
        tlp = em(t0, versos, "limpinho", "tá", default=round(dd * 0.55, 2))
        bag0 = cfg["bag"][min(meta * 2, len(cfg["bag"]) - 1)]
        bag1 = cfg["bag"][min(meta * 2 + 1, len(cfg["bag"]) - 1)]
        if k == 0:                                   # o passo do refrão, no quarto
            if n == 3:                               # o quarto arrumado: os três dançam o "arruma" (a mamãe no meio)
                out.append({"linhas": 1, "cenario": QUARTO, "camera": LARGO(1300), "cantam": [LU], "fx": ["estrelas"],
                            "callout": [call(0.1, "ARRUMA, ARRUMA, ARRUMA O QUARTO!", "azul")], "objetos": arrumado(dd),
                            "atores": {LA: a(400, ("dance", 0.0, "arruma"), turn=0.3), MA: ma(1300, ("dance", 0.1, "arruma")),
                                       LU: a(2200, ("dance", 0.2, "arruma"), turn=-0.3)}})
            elif meta == 0:
                ob = baguncado(dd, sem=("cama",)) if n == 1 else escondido(dd, bag=bag0)
                out.append({"linhas": 1, "cenario": QUARTO, "camera": corpo(1300), "cantam": [LU],
                            "callout": [call(0.1, "ARRUMA, ARRUMA, ARRUMA O QUARTO!", "azul")], "objetos": ob,
                            "atores": {LA: a(880, ("dance", 0.0, "arruma"), turn=0.3),
                                       LU: a(1720, ("dance", 0.15, "arruma"), turn=-0.3)}})
            else:                                    # tela dividida: um de cada lado, o mesmo passo
                out.append({**R.dividida({"cenario": QUARTO, "camera": {"x": 1000, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                                          "atores": {LA: a(1000, ("dance", 0.0, "arruma"), turn=0.2)}},
                                         {"cenario": QUARTO, "camera": {"x": 1650, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                                          "atores": {LU: a(1650, ("dance", 0.1, "arruma"), turn=-0.2)}},
                                         linhas=1, layout="diagonal",
                                         callout=[call(0.1, "ARRUMA, ARRUMA, ARRUMA O QUARTO!", "azul")]), "cantam": [LU]})
        elif k == 1:                                 # debaixo da cama, rapidinho! — joga e a bagunça aparece pelas bordas
            it_la, it_lu = cfg["itens"][min(meta, len(cfg["itens"]) - 1)]
            if n == 3:                               # o quarto já arrumado… e o Luisinho esconde UM pião, escondidinho
                out.append({"linhas": 1, "cenario": QUARTO, "camera": {"x": 1700, "y": 600, "zoom": 1.2, "zoom_fim": 1.27},
                            "cantam": [LU], "callout": [call(0.1, "DEBAIXO DA CAMA…", "verde"), call(round(tr, 2), "RAPIDINHO!", "laranja")],
                            "objetos": cama(dd, x=1850, pts={"bagunca": [(round(tr + 0.1, 2), 0.3)]}),
                            "atores": {LU: a(1100, ("sneak", 0.0, {"to_x": 1250}), ("segurar", 0.6, {"item": "piao"}),
                                             ("enfiar", round(tr, 2), 1.3), ("laugh", round(tr + 1.4, 2)), turn=0.4)}})
                continue
            alvo = round(bag1, 2)
            out.append({"linhas": 1, "cenario": QUARTO, "camera": CAM_C,
                        "cantam": [LU], "callout": [call(0.1, "DEBAIXO DA CAMA…", "verde"), call(round(tr, 2), "RAPIDINHO!", "laranja")],
                        "objetos": cama(dd, bag=bag0, x=X_CAMA_C, pts={"bagunca": [(round(tr - 0.5, 2), round((bag0 + alvo) / 2, 2)),
                                                                       (round(tr + 0.5, 2), alvo)]}),
                        "atores": {LA: esconde(850, it_la, round(max(0.5, tr - 0.5), 2), turn=0.45),
                                   LU: esconde(2550, it_lu, round(tr + 0.4, 2), turn=-0.45)}})
        elif k == 2:                                 # o passo de novo — cada vez num lugar (fundo de dança só uma vez)
            cl = [call(0.1, "ARRUMA O QUARTO!", "azul")]
            if n == 1 and meta == 0:
                out.append({"linhas": 1, "cenario": cfg["fundo"][0], "camera": GCAM, "cantam": [LU], "fx": ["estrelas"], "callout": cl,
                            "atores": {LA: g(640, ("dance", 0.0, "arruma"), turn=0.2), LU: g(1300, ("dance", 0.1, "arruma"), turn=-0.2)}})
            elif n == 1:                             # no quarto, trocados de lado, bem pertinho
                out.append({"linhas": 1, "cenario": QUARTO, "camera": BU(1300), "cantam": [LU], "callout": cl,
                            "atores": {LU: a(900, ("dance", 0.0, "arruma"), turn=0.3), LA: a(1700, ("dance", 0.1, "arruma"), turn=-0.3)}})
            elif n == 2:                             # lá fora, no quintal (depois da virada), com o pião rodando
                out.append({"linhas": 1, "cenario": CASA, "camera": corpo(1250 if meta == 0 else 1400), "cantam": [LU], "callout": cl,
                            "objetos": brinq(PIAO, 1250 if meta == 0 else 1400, dd, "pi", tam=1.5, depth=0.6),
                            "atores": {LA: a(650 if meta == 0 else 800, ("dance", 0.0, "arruma"), turn=0.3),
                                       LU: a(1850 if meta == 0 else 2000, ("dance", 0.1, "arruma"), turn=-0.3)}})
            else:                                    # a mamãe e o Luisinho, de pertinho
                out.append({"linhas": 1, "cenario": QUARTO, "camera": BU(1300), "cantam": [LU], "callout": cl, "fx": ["coracoes"],
                            "atores": {MA: ma(700, ("dance", 0.0, "arruma"), turn=0.3), LU: a(1900, ("dance", 0.1, "arruma"), turn=-0.3)}})
        else:                                        # ninguém vai ver… tá tudo limpinho! (estátua inocente)
            mae = n == 2 or (n == 1 and meta == 1)
            xa, xu = (800, 1450) if mae and n != 3 else (300, 1150)     # à esquerda: a bagunça da cama aparece à direita
            at = {LA: a(xa, ("estatua", round(max(0.3, tlp - 0.3), 2), {"pose": "bracos"}), turn=0.25),
                  LU: a(xu, ("estatua", round(max(0.3, tlp - 0.2), 2), {"pose": "perna"}), turn=-0.1)}
            if n == 3:
                at = {LA: a(400, ("laugh", 0.3), turn=0.3), MA: ma(1300, ("laugh", 0.2)), LU: a(2200, ("bacana", 0.4), turn=-0.3)}
            elif mae:                                # a mamãe espiando da porta… e rindo
                at[MA] = ma(100, ("look_around", 0.0), ("laugh", round(tlp + 0.2, 2)), turn=0.4, expr="neutral")
            out.append({"linhas": 1, "cenario": QUARTO, "camera": LARGO(1300), "cantam": [LU],
                        "fx": ["estrelas"],
                        "callout": [call(0.1, "NINGUÉM VAI VER…", "roxo"), call(round(tlp, 2), "TÁ TUDO LIMPINHO!", "verde")],
                        "objetos": arrumado(dd) if n == 3 else escondido(dd, bag=bag1), "atores": at})
    return out


R.partes["refrao#1"] = refrao(1)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 2.8}, {"seg": 2.9}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": BU(1300), "cantam": [LU], "callout": [call(0.2, "ZUM, ZUM! QUE MASSA!", "laranja")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("bacana", 0.3), turn=-0.35)}},
    R.dividida({"cenario": QUARTO, "camera": {"x": 1000, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LA: a(1000, ("wave", 0.1), turn=0.2)}},
               {"cenario": QUARTO, "camera": {"x": 1650, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LU: a(1650, ("wave", 0.2), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.1, "LAURINHA E LUISINHO!", "rosa")]),
    {**banda(d[2]), "titulo": "a banda no quarto"},
    {"seg": d[3], "cenario": QUARTO, "camera": corpo(1550), "titulo": "pé ante pé, mais um ursinho pra debaixo da cama",
     "objetos": escondido(d[3], bag=1.0),
     "atores": {LU: a(800, ("sneak", 0.0, {"to_x": 1650}), segura="ursinho", turn=0.4)}},
    {"seg": 0.0, "cenario": QUARTO, "camera": CAM_C,
     "titulo": "a cama começa a tremer…", "tremor": [0.6, 1.8],
     "objetos": cama(d[4], bag=1.0, x=X_CAMA_C, lin={"treme": (0.0, round(d[4] * 3, 2))}),
     "atores": {LU: a(2550, ("take", 0.5), turn=-0.3), LA: a(850, ("shock_reaction", 0.7), turn=0.3)}},
]


# ───────── ponte: os comandos ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4)
d = dur(T)
tpe = em(T[0][0], T[0][2], "pega", default=round(d[0] * 0.5, 2))
te = [round(t, 2) for t in R.tps(T[2][0], T[2][2], "empurra")] or [0.3, round(d[2] * 0.5, 2)]
tc = em(T[3][0], T[3][2], "cabe", default=0.3)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1200), "cantam": [LU],
     "callout": [call(0.1, "ABAIXA!", "azul"), call(round(tpe, 2), "PEGA A MEIA!", "verde")],
     "objetos": meia(1330, d[0], "m1", cor=1.0, depth=0.4, pts={"hidden": [(round(tpe + 0.35, 2), 1.0)]}),
     "atores": {LA: a(1150, ("grab", round(max(0.1, tpe - 0.2), 2), {"reach_x": 140, "reach_y": 170, "item": "meia"}), turn=0.35)}},
    {"linhas": 1, "cenario": QUARTO, "camera": busto(1300), "cantam": [LU], "callout": [call(0.1, "LEVANTA O CARRINHO!", "laranja")],
     "atores": {LU: a(1300, ("segurar", 0.1, {"item": "carrinho", "pose": "alto"}), ("laugh", round(d[1] * 0.6, 2)))}},
    {"linhas": 1, "cenario": QUARTO, "camera": CAM_C, "cantam": [LU],
     "callout": [call(0.1, "EMPURRA, EMPURRA…", "vermelho")], "tremor": [round(t + 0.4, 2) for t in te[:2]],
     "objetos": cama(d[2], bag=1.0, x=X_CAMA_C, lin={"treme": (0.0, round(d[2] * 3, 2))}),
     "atores": {LU: a(2250, *[("empurrar", round(t, 2), 0.7) for t in te[:2]], turn=-0.45),
                LA: a(850, ("look_around", 0.0), ("laugh", round(te[-1] + 0.3, 2)), turn=0.3)}},
    {"linhas": 1, "cenario": QUARTO, "camera": CAM_C, "cantam": [LU],
     "callout": [call(0.1, "CABE MAIS UM POUQUINHO!", "roxo")], "tremor": [round(tc + 0.9, 2)],
     "objetos": cama(d[3], bag=1.0, x=X_CAMA_C, pts={"sobe": [(round(tc + 0.8, 2), 0.0), (round(tc + 1.2, 2), 0.3)]},
                     lin={"treme": (0.0, round(d[3] * 3, 2))}),
     "atores": {LU: esconde(850, "ursinho", round(tc + 0.4, 2), turn=0.45),          # trocam de lado em relação ao "empurra"
                LA: a(2550, ("take", round(tc + 1.1, 2)), turn=-0.35)}},
]


# ───────── 2º verso: a VIRADA — a mamãe chega e a cama sobe ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
tv = em(T[3][0], T[3][2], "voou", default=0.3)
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": LARGO(1350), "cantam": [LU], "callout": [call(0.1, "A MAMÃE CHEGOU OLHANDO…", "roxo")],
     "objetos": escondido(d[0], bag=1.0, sobe=0.3),
     "atores": {MA: ma(100, ("walk", 0.0, {"to_x": 350}), ("look_around", round(d[0] * 0.55, 2)), expr="neutral", turn=0.3),
                LA: a(1400, ("estatua", 0.0, {"pose": "bracos"}), turn=-0.1),
                LU: a(2250, ("estatua", 0.0, {"pose": "perna"}), turn=-0.2)}},
    {"linhas": 1, "cenario": QUARTO, "camera": busto(1300), "cantam": [LU], "fx": ["estrelas"],
     "callout": [call(0.1, "“QUE QUARTO ARRUMADÃO!”", "verde")],
     "atores": {MA: ma(1300, ("bacana", 0.2))}},
    {"linhas": 1, "cenario": QUARTO, "camera": LARGO(1450), "cantam": [LU], "callout": [call(0.1, "A CAMA FOI SUBINDO…", "laranja")],
     "tremor": [0.5, round(d[2] * 0.7, 2)],
     "objetos": escondido(d[2], bag=0.0, lin={"sobe": (0.3, 1.0), "treme": (0.0, round(d[2] * 3, 2))}),
     "atores": {MA: ma(400, ("take", round(d[2] * 0.6, 2)), expr="neutral", turn=0.3),
                LU: a(1300, ("shock_reaction", 0.6), turn=0.3)}},
    {"linhas": 1, "cenario": QUARTO, "camera": {"x": 1750, "y": 560, "zoom": 1.05, "zoom_fim": 1.12}, "cantam": [LU],
     "callout": [call(round(tv, 2), "VOOU MEIA E PIÃO!", "vermelho")], "tremor": [round(tv, 2)],
     "objetos": {**cama(d[3], sobe=1.0, lin={"treme": (0.0, round(d[3] * 3, 2))}),
                 **meia(X_CAMA - 120, d[3], "m1", cor=2.0, depth=0.45, y=CHAO - 250, z=5,
                        lin={"x": (X_CAMA - 120, X_CAMA - 700), "y": (CHAO - 250, CHAO - 780)}),
                 **brinq(PIAO, X_CAMA + 80, d[3], "pi", tam=1.6, depth=0.6, y=CHAO - 230, z=5,
                         lin={"x": (X_CAMA + 80, X_CAMA + 520), "y": (CHAO - 230, CHAO - 760), "ang": (0.0, 5.0)}),
                 **brinq(CARRINHO, X_CAMA - 20, d[3], "ca", tam=1.4, depth=0.6, y=CHAO - 200, z=5,
                         lin={"x": (X_CAMA - 20, X_CAMA - 260), "y": (CHAO - 200, CHAO - 900), "ang": (0.0, -3.0)})},
     "atores": {LU: a(1100, ("take", round(tv, 2)), turn=0.35)}},
    {"linhas": 1, "cenario": QUARTO, "camera": busto(1300), "cantam": [LU], "callout": [call(0.1, "A MAMÃE DISSE, RINDO:", "rosa")],
     "atores": {MA: ma(1300, ("laugh", 0.1))}},
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.1, "“ARRUMA SEM DEMORA!”", "roxo")],
     "objetos": escondido(d[5], bag=0.0, sobe=1.0),
     "atores": {MA: ma(600, ("point", 0.2), turn=0.3), LU: a(1500, ("sorriso", 0.5), turn=-0.2)}},
    {"linhas": 1, "cenario": QUARTO, "camera": {"x": 1300, "y": 560, "zoom": 1.0, "zoom_fim": 1.06}, "cantam": [LU], "fx": ["coracoes"],
     "callout": [call(0.1, "ARRUMAMOS JUNTINHOS!", "verde")],
     "objetos": comoda(d[6], gaveta=1.0, carrinho=0.0, pts={"carrinho": [(1.1, 1.0)]}),
     "atores": {LU: esconde(500, "carrinho", 0.9, turn=-0.45, como="guardar"),
                LA: esconde(1300, "ursinho", 1.3, turn=-0.4, como="guardar"),
                MA: ma(2100, ("segurar", 0.2, {"item": "meia"}), ("guardar", 1.6, 0.9), turn=-0.4)}},
    {"linhas": 1, "cenario": CASA, "camera": corpo(1300), "cantam": [LU], "fx": ["estrelas"],
     "callout": [call(0.1, "E BRINCAMOS LÁ FORA!", "amarelo")],
     "objetos": brinq(PIAO, 1300, d[7], "pi", tam=1.5, depth=0.6),
     "atores": {LA: a(700, ("dance", 0.0, "pulinho"), turn=0.3), LU: a(1900, ("dance", 0.15, "pulinho"), turn=-0.3)}},
]
R.partes["refrao#2"] = refrao(2)


# ───────── intervalo 2 (instrumental): a banda, o quintal e o quarto arrumado ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
dd2 = [round(D2 * f_, 2) for f_ in (0.24, 0.26, 0.26)]
dd2.append(round(D2 - sum(dd2), 2))
R.partes["intervalo#2"] = [
    {**banda(dd2[0]), "titulo": "a banda no quarto arrumado"},
    {"seg": dd2[1], "cenario": CASA, "camera": corpo(1300), "titulo": "lá fora: o pião rodando e os dois brincando de roda",
     "objetos": brinq(PIAO, 1300, dd2[1], "pi", tam=1.6, depth=0.6),
     "atores": {LA: a(700, ("dance", 0.0, "roda"), turn=0.3),
                LU: a(1900, ("jump", 0.3, 160), ("dance", 1.2, "roda"), turn=-0.3)}},
    {"seg": dd2[2], "cenario": QUARTO, "camera": LARGO(1300), "titulo": "o quarto arrumadinho: a mamãe dança o \"arruma\" com eles",
     "fx": ["estrelas"], "objetos": arrumado(dd2[2]),
     "atores": {LA: a(400, ("dance", 0.0, "arruma"), turn=0.3), MA: ma(1300, ("dance", 0.1, "arruma")),
                LU: a(2200, ("dance", 0.2, "arruma"), turn=-0.3)}},
    {"seg": 0.0, "cenario": QUARTO, "camera": {"x": 800, "y": 600, "zoom": 1.2, "zoom_fim": 1.28},
     "titulo": "a cômoda arrumada: a gaveta abre e fecha no ritmo e a Laurinha dança do lado",
     "objetos": comoda(dd2[3], carrinho=1.0, pts={"gaveta": [(round(0.2 + 0.84 * j, 2), float(j % 2 == 0))
                                                             for j in range(int((dd2[3] - 0.4) / 0.84))]}),
     "atores": {LA: a(1450, ("dance", 0.0, "arruma"), turn=-0.3)}},
]
R.partes["refrao#3"] = refrao(3)


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": BU(1300), "cantam": [LU], "callout": [call(0.2, "SEU QUARTO TÁ BAGUNÇADO?", "azul")],
     "atores": {LU: a(880, ("apontar_camera", 0.1), turn=0.3), LA: a(1720, ("laugh", 0.3), turn=-0.3)}},
    {"linhas": 1, "cenario": "danca_raios_roxo", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"],
     "cantam": [LU],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {LU: g(640, ("bacana", 0.2), turn=0.2)}},
    R.dividida({"cenario": CASA, "camera": {"x": 1000, "y": 520, "zoom": 1.3, "zoom_fim": 1.38},
                "atores": {PA: ma(1000, ("wave", 0.1), turn=0.2)}},
               {"cenario": QUARTO, "camera": {"x": 1650, "y": 520, "zoom": 1.3, "zoom_fim": 1.38},
                "atores": {MA: ma(1650, ("wave", 0.3), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")]),
    {"linhas": 1, "cenario": "danca_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [LU],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {LA: g(560, ("point", 0.2), ("zum", max(0.6, round(d[3] - 1.4, 2))), turn=0.2) | {"depth": 1.0}}},
]
(f0, f1, fv), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
tt = R.tp(f0, fv, "tchau", default=1.7)
R.partes["final#2"] = [
    {"linhas": 1, "seg": round(min(3.4, dfim - 1.0), 2), "cenario": QUARTO, "camera": LARGO(1300), "fx": ["estrelas"], "cantam": [LU],
     "callout": [call(0.1, "ARRUMA O QUARTO!", "azul"), call(round(min(tt, 2.4), 2), "TCHAU!", "amarelo")],
     "objetos": arrumado(3.4),
     "atores": {LA: a(400, ("dance", 0.0, "arruma"), ("wave", round(min(tt, 2.4), 2)), turn=0.3),
                MA: ma(1300, ("wave", round(min(tt, 2.4), 2))),
                LU: a(2200, ("dance", 0.1, "arruma"), ("wave", round(min(tt, 2.4), 2)), turn=-0.3)}},
    {"seg": 0.0, "cenario": QUARTO, "camera": cab(1300), "flash": True, "cantam": [LU],
     "callout": [call(0.2, "ZUM, ZUM!", "amarelo")], "titulo": "o último zum do Luisinho",
     "atores": {LU: a(1300, ("zum", 0.1), ("sorriso", 1.0))}},
]


# ── o quarto é um lugar só: a cama e a cômoda sempre no lugar, no estado da história (bagunça → escondido → arrumado) ──
ESTADO = {"intro#1": "bagunca", "verso#1": "bagunca", "refrao#1": "escondido", "intervalo#1": "escondido",
          "ponte#1": "escondido", "refrao#2": "escondido", "intervalo#2": "arrumado", "refrao#3": "arrumado",
          "final#1": "arrumado", "final#2": "arrumado"}


def _ambiente(sb, dd, estado, idx):
    if sb.get("cenario") != QUARTO:
        return
    ob = sb.setdefault("objetos", {})
    if any(o.get("id") == "bateria_show" for o in ob.values()):
        return                                                    # a banda já tem a arrumação dela
    sobe = 0.0
    if estado == "verso2":                                        # a mamãe chega (cama já um pouco alta) → sobe → arrumam
        estado = "escondido" if idx < 6 else "arrumado"
        sobe = 0.3 if idx < 3 else 1.0
    base = {"bagunca": baguncado(dd) if (sb.get("camera") or {}).get("zoom", 1.0) <= 1.12 else
            {**cama(dd, lanche=1.0), **comoda(dd, gaveta=1.0)},
            "escondido": escondido(dd, bag=0.0 if sobe >= 1.0 else 1.0, sobe=sobe),
            "arrumado": arrumado(dd)}[estado]
    for k, v in base.items():
        if k not in ob and not any(o.get("id") == v["id"] for o in ob.values()):
            ob[k] = v


ESTADO["verso#2"] = "verso2"
for chave, planos in R.partes.items():
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(chave, planos))):
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), ESTADO[chave], j)

R.salvar("Roteiro de 43 'Arruma o Quarto!' (take 'Arruma o Quarto!', 2:56, 143,6 BPM, Luisinho v2; letra na receita dos "
         "Fofolucos, tema trocado em 14/12): o quarto do Luisinho de pernas pro ar e a ideia de esconder tudo DEBAIXO DA "
         "CAMA. Objetos novos: cama com `bagunca`/`sobe`/`lanche`, `comoda` (gaveta com o carrinho), `brinquedo` solto "
         "(pião rodando), itens `piao`/`sanduiche`/`meia`; passo novo \"arruma\" (pega e joga). 1º verso = a bagunça da "
         "letra; refrão = o passo, jogar debaixo da cama e a estátua inocente; ponte = comandos; 2º verso = a mamãe "
         "elogia, a cama SOBE, voam meia e pião, ela ri e os três arrumam juntinhos e vão brincar lá fora. Gerado por "
         "scripts/roteiros/ep43_arruma_o_quarto.py.")

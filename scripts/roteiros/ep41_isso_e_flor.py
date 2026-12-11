"""Roteiro verso a verso de 41 "Isso é Flor?" (take "Isso é Flor", 2:41, 136 BPM, Ré maior, Style batida nova (suingueira),
nota 4,7; letra na receita dos Fofolucos, reescrita 09/12) → canais/laurinha/musicas/41_abelhinha/roteiro.json.

O LUISINHO SEM ÓCULOS no JARDIM DA VOVÓ: ele acorda cedo pra buscar o pó da flor, mas "esqueceu" os óculos — e os óculos
estão o tempo todo EM CIMA DA CABEÇA DELE (canal `oculos_cabeca`; a criança vê desde a 1ª cena e ele não: a piada do fim).
Sem enxergar (ação nova `enxergar_mal`), ele pousa em tudo que é colorido achando que é flor: no VESTIDO FLORIDO da vovó
(canal novo `vestido`), no GUARDA-CHUVA COLORIDO do jardim (prop novo `guarda_chuva`) e no NARIZ VERMELHO do vovô (canal
novo `nariz_vermelho`). Refrão = A DANÇA: "Isso é flor? Não é, não!" (cada refrão num pouso errado diferente) + passo
novo `bate_asas` ("bate as asas, sai do chão!": bracinhos de asa e pulinho baixo) + "Zum, zum! Que confusão!" (ele trombar
na Laurinha). Ponte = comandos de voo. 2º verso = a VIRADA: a Laurinha empresta os ÓCULOS DE SOL dela (canal novo
`oculos_sol`), fica tudo escurinho (efeito novo `escurinho`) e ele pousa no CARACOL (prop novo `caracol`, que se esconde no
casco); a vovó ri e aponta: os óculos tão na cabeça! (ele puxa pro rosto — canal novo `oculos_grau`) — tava ali o tempo
todinho. Depois disso ele enxerga tudo e, no 3º refrão, pousa numa flor DE VERDADE.
07/12 (usuário: "evite usar contexto de outros vídeos… só reutilize quando estiver no contexto da cena"): tudo no JARDIM
DA VOVÓ (+ o quarto do Luisinho, que "acordou cedo", e a frente da casa para o papai e a mamãe do convite). Coadjuvantes
só os da letra: a vovó, o vovô, o caracol (e a mamãe do convite). Objetos só os da letra: guarda-chuva, caracol, flores.
Padrão da Laurinha: escala 1,7, no máximo 2 personagens grandes por plano, BU; movimento B (pés no chão, danças largas,
"zum!"). Lição da 29 (mesma piada dos óculos na cabeça): aqui ela vira o fio do clipe inteiro, com a abelhinha no jardim.
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/ep41_isso_e_flor.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, LA, LU, Roteiro, busto, cab, call, corpo  # noqa: E402

R = Roteiro("laurinha/ep41-isso-e-flor", "41_abelhinha", "luisinho")
CASA, JARDIM, QUARTO = "plano_casa_frente", "plano_jardim", "plano_quarto_azul"
VO, VZ, MA = "vovo", "vovozinho", "mamae"
CHAO = 930
GC_X = 1650                      # o guarda-chuva colorido fincado no jardim da vovó

OC = {"cabeca": {"oculos_cabeca": 1.0}, "sol": {"oculos_cabeca": 1.0, "oculos_sol": 1.0}, "grau": {"oculos_grau": 1.0}}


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
            d = {"t": t, "do": "jump", "dur": 0.8, "height": ac[2] if len(ac) > 2 else 150}
        elif do == "fly":
            d = {"t": t, "do": "fly", "to_x": float(ac[2]), "to_y": float(ac[3]), "dur": ac[4] if len(ac) > 4 else 1.0}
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


def ks(fixo=None, *muda):
    """canais de pose: `fixo` desde o começo; `muda` = (t, canal, valor) — os óculos indo e vindo."""
    k = [{"t": 0.0, "pose": dict(fixo or {}), "ease": "step"}]
    k += [{"t": round(t, 2), "pose": {c: float(v)}, "ease": "step"} for t, c, v in muda]
    return {"keys": k}


def lu(x, *acoes, oc="cabeca", muda=(), **kw):
    """o Luisinho: até a vovó apontar, os óculos estão EM CIMA DA CABEÇA dele (a criança vê, ele não)."""
    return a(x, *acoes, **kw, **ks(OC[oc], *muda))


def vo(x, *acoes, **kw):
    kw.setdefault("expr", "joy")
    return a(x, *acoes, **kw, **ks({"vestido": 1.0}))


def vz(x, *acoes, **kw):
    kw.setdefault("expr", "joy")
    return a(x, *acoes, **kw, **ks({"nariz_vermelho": 1.0}))


def obj(id_, x, y, depth, d, z=1, fixo=None, lin=None, pts=None):
    d = max(0.6, d)
    ks_ = [{"t": 0.0, "pose": dict(fixo or {}), "ease": "step"}]
    for c, (v0, v1) in (lin or {}).items():
        ks_[0]["pose"][c] = float(v0)
        ks_.append({"t": round(d - 0.06, 2), "pose": {c: float(v1)}, "ease": "linear"})
    for c, vs in (pts or {}).items():
        ks_ += [{"t": round(t, 2), "pose": {c: float(v)}, "ease": "out"} for t, v in vs]
    return {"id": id_, "x": x, "y": y, "z": z, "depth": depth, "keys": sorted(ks_, key=lambda k: k["t"])}


def gchuva(d, x=GC_X, depth=0.7, sacode=None, key="gc", z=1):
    pts = {"balanca": [(round(sacode, 2), 1.0), (round(sacode + 0.9, 2), 0.0)]} if sacode is not None else None
    return {key: obj("guarda_chuva", x, CHAO + 10, depth, d, z=z, lin={"fase": (0.0, round(max(0.6, d) * 0.5, 2))}, pts=pts)}


def caracol(d, x=1300, depth=0.6, esconde=None, escondido=0.0, sai=None, anda=None, key="cr", z=3):
    pts = {}
    if esconde is not None:
        pts["esconde"] = [(round(esconde, 2), escondido), (round(esconde + 0.35, 2), 1.0)]
    if sai is not None:
        pts["esconde"] = [(round(sai, 2), 1.0), (round(sai + 0.6, 2), 0.0)]
    lin = {"anda": (0.0, round(max(0.6, d) * 0.6, 2))}
    if anda:
        lin["x"] = anda
    return {key: obj("caracol", x, CHAO + 20, depth, d, z=z, fixo={"esconde": escondido}, lin=lin, pts=pts or None)}


def canteiro(d, x, depth=0.5, key="ct", z=1):
    return {key: obj("canteiro", x, CHAO - 40, depth, d, z=z, lin={"vento": (0.0, round(max(0.6, d), 1))})}


def em(t0, versos, *alvos, default=0.4):
    return R.tp(t0, versos, *alvos, default=default)


def banda(d, cen=JARDIM):
    p = R.banda(cen, d, teclado=True, sax=LA, bateria=LU, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04})
    p["cantam"] = [LA]
    for c, at in (p.get("atores") or {}).items():       # na banda o Luisinho também está com os óculos (cabeça ou rosto)
        if c == LU:
            at.update(ks(OC[banda.oc]))
    return p


banda.oc = "cabeca"
ESC = "escurinho"


# ───────── intro: cadê meus óculos? (estão na cabeça dele!) ─────────
T = R.tempos("intro#1", [{"seg": 2.0}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 2.4}, {"seg": 0.0}])
d = dur(T)
tz = em(T[1][0], T[1][2], "zum", default=round(d[1] * 0.6, 2))
R.partes["intro#1"] = [
    {"seg": 2.0, "cenario": JARDIM, "camera": {"x": 1300, "y": 560, "zoom": 1.0, "zoom_fim": 1.12},
     "titulo": "o jardim da vovó de manhã: flores, o guarda-chuva colorido e o caracol",
     "objetos": {**gchuva(d[0], x=1900, depth=0.6), **caracol(d[0], x=700, depth=0.45, anda=(700, 760)), **canteiro(d[0], 1250, 0.4)}},
    {"linhas": 1, "cenario": JARDIM, "camera": busto(1300), "cantam": [LU],
     "callout": [call(0.2, "CADÊ MEUS ÓCULOS?", "roxo"), call(round(tz, 2), "ZUM, ZUM!", "amarelo")],
     "atores": {LU: lu(1300, ("enxergar_mal", 0.0), ("zum", round(tz, 2)), turn=0.2)}},
    R.dividida({"cenario": JARDIM, "camera": {"x": 1150, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "atores": {LU: lu(1150, ("look_around", 0.0), turn=0.3)}},
               {"cenario": JARDIM, "camera": {"x": 1400, "y": 430, "zoom": 2.2, "zoom_fim": 2.35},
                "atores": {LU: lu(1400, ("pensar", 0.1), turn=-0.1)}},
               linhas=1, layout="diagonal", callout=[call(0.1, "CADÊ MEUS ÓCULOS?", "roxo")]),
    {"linhas": 1, "cenario": JARDIM, "camera": BU(1300), "flash": True, "fx": ["estrelas"], "cantam": [LU],
     "callout": [call(0.1, "LAURINHA E LUISINHO!", "rosa")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: lu(1720, ("cheguei", 0.1), turn=-0.35)}},
    {**banda(d[4]), "titulo": "a banda no jardim da vovó"},
    {"seg": 0.0, "cenario": JARDIM, "camera": busto(1200), "titulo": "a Laurinha já viu onde estão os óculos… e guarda o segredo",
     "atores": {LA: a(1200, ("point", 0.1), ("laugh", round(max(0.4, d[5] * 0.45), 2)), turn=0.3)}},
]


# ───────── 1º verso: acordou cedo, esqueceu os óculos e pousa em tudo que é colorido ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
tpo = [em(T[i][0], T[i][2], "pousou", "guarda", "nariz", default=round(d[i] * 0.2, 2)) for i in range(8)]
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.3, "O LUISINHO ACORDOU CEDO!", "azul")],
     "objetos": {"cama": obj("cama", 650, CHAO + 10, 0.6, d[0], z=1)},
     "atores": {LU: lu(1350, ("acordar", 0.0), ("espreguicar", round(d[0] * 0.4, 2)), turn=-0.2)}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1100, x_fim=1450), "cantam": [LU], "callout": [call(0.3, "PRA BUSCAR O PÓ DA FLOR!", "amarelo")],
     "objetos": canteiro(d[1], 1900, 0.5),
     "atores": {LU: lu(500, ("fly", 0.0, 1400, CHAO, round(min(2.4, d[1] - 0.5), 2)), turn=0.4, y=800, depth=0.7)}},
    {"linhas": 1, "cenario": JARDIM, "camera": cab(1300), "cantam": [LU], "callout": [call(0.3, "MAS ESQUECEU OS ÓCULOS…", "roxo")],
     "atores": {LU: lu(1300, ("enxergar_mal", 0.1))}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.3, "E CONFUNDIU TUDO!", "laranja"),
                                                                                  call(round(d[3] * 0.6, 2), "QUE HORROR!", "vermelho")],
     "atores": {LU: lu(1000, ("look_around", 0.0), ("take", round(d[3] * 0.55, 2)), turn=0.35)}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.3, "POUSOU NO VESTIDO DA VOVÓ!", "rosa")],
     "atores": {VO: vo(1550, ("take", round(tpo[4] + 1.0, 2)), ("laugh", round(tpo[4] + 1.8, 2)), turn=-0.3),
                LU: lu(400, ("fly", round(tpo[4], 2), 1530, 905, 0.9), ("abraco", round(tpo[4] + 1.1, 2)), turn=0.4, y=640, z=4,
                       depth=0.42)}},
    {"linhas": 1, "cenario": JARDIM, "camera": {"x": GC_X - 150, "y": 480, "zoom": 1.15, "zoom_fim": 1.25}, "cantam": [LU],
     "callout": [call(0.3, "NO GUARDA-CHUVA DE COR!", "verde")],
     "objetos": gchuva(d[5], depth=0.75, sacode=round(tpo[5] + 0.9, 2)),
     "atores": {LU: lu(700, ("fly", round(tpo[5], 2), GC_X - 40, 470, 0.9), turn=0.4, y=520, z=4, depth=0.7)}},
    {"linhas": 1, "cenario": JARDIM, "camera": busto(1300), "cantam": [LU], "callout": [call(0.3, "E NO NARIZ DO VOVÔ!", "vermelho")],
     "atores": {VZ: vz(1300, ("look_around", 0.0), ("take", round(tpo[6] + 0.9, 2)), turn=0.0),
                LU: lu(300, ("fly", round(tpo[6], 2), 1300, 590, 0.9), turn=0.4, y=380, z=5, depth=0.42)}},
    {"linhas": 1, "cenario": JARDIM, "camera": cab(1300), "cantam": [LU], "fx": ["estrelas"],
     "callout": [call(0.3, "VERMELHO QUE NEM FLOR!", "vermelho")],
     "atores": {VZ: vz(1300, ("cosquinha", 0.3)), LU: lu(1300, ("sorriso", 0.2), y=560, z=5, depth=0.42, turn=0.2)}},
]


# ───────── refrão: isso é flor? não é, não! / bate as asas, sai do chão! / zum, zum! que confusão! ─────────
# cada refrão num POUSO ERRADO da história: 1º o guarda-chuva, 2º o caracol (logo depois do verso 2), 3º — já de óculos —
# uma flor DE VERDADE (o canteiro) e a festa. A graça do "que confusão!": sem óculos ele tromba na Laurinha.
REF = {
    1: dict(oc="cabeca", coisa="gchuva", trio=(VO, LU), festa="danca_raios_amarelo", fx=None),
    2: dict(oc="grau", coisa="caracol", trio=(VZ, LA), festa="danca_raios_rosa", fx=None),
    3: dict(oc="grau", coisa="canteiro", trio=(VO, VZ), festa=None, fx=["coracoes"]),
}
GRUPOS = [2, 2, 2, 2]


def coisa(n, dd, x):
    if REF[n]["coisa"] == "gchuva":
        return gchuva(dd, x=x, depth=0.55)
    if REF[n]["coisa"] == "caracol":
        return caracol(dd, x=x, depth=0.55, anda=(x, x + 60))
    return canteiro(dd, x, 0.45)


def refrao(n):
    T = R.tempos(f"refrao#{n}", [{"linhas": k} for k in GRUPOS] + ([{"seg": 0.0}] if n == 3 else []))
    cfg, out = REF[n], []
    oc = cfg["oc"]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tb = em(t0, versos, "bate", default=round(dd * 0.5, 2))
        tz = em(t0, versos, "zum", default=round(dd * 0.55, 2))
        cal_flor = call(0.05, "ISSO É FLOR?", "amarelo")
        cal_nao = call(0.9, "NÃO É, NÃO!", "vermelho")
        if i == 0:                      # a dupla com a "coisa" no meio: isso é flor? não! bate as asas
            out.append({"linhas": 2, "cenario": JARDIM, "camera": corpo(1300), "cantam": [LU], "fx": cfg["fx"] or [],
                        "objetos": coisa(n, dd, 1300),
                        "callout": [cal_flor, cal_nao, call(round(tb, 2), "BATE AS ASAS, SAI DO CHÃO!", "azul")],
                        "atores": {LA: a(700, ("pensar", 0.0), ("dance", round(max(0.3, tb - 0.1), 2), "bate_asas"), turn=0.3),
                                   LU: lu(1900, ("look_around", 0.0), ("dance", round(max(0.3, tb), 2), "bate_asas"), oc=oc,
                                          turn=-0.3)}})
        elif i == 1:                    # que confusão! sem óculos ele tromba na Laurinha (no 3º, de óculos, abraça)
            if n < 2:
                acoes_lu = (("sneak", 0.0), ("crash", round(max(0.4, tz - 0.2), 2)))
                at_lu = lu(700, oc=oc, turn=0.4)
                at_lu["acoes"] = [{"t": 0.0, "do": "sneak", "to_x": 1150.0, "dur": round(max(0.4, tz - 0.3), 2)},
                                  {"t": round(max(0.4, tz - 0.2), 2), "do": "crash", "dur": "resto"}]
                at_la = a(1500, ("look_around", 0.0), ("laugh", round(tz + 0.4, 2)), turn=-0.35)
            else:
                at_lu = lu(950, ("zum", round(tz, 2)), ("abraco", round(tz + 0.7, 2)), oc=oc, turn=0.35)
                at_la = a(1650, ("bounce", 0.2), ("abraco", round(tz + 0.7, 2)), turn=-0.35)
            out.append({"linhas": 2, "cenario": JARDIM, "camera": BU(1300), "cantam": [LU], "fx": cfg["fx"] or [],
                        "callout": [cal_flor, cal_nao, call(round(tz, 2), "ZUM, ZUM! QUE CONFUSÃO!", "rosa")],
                        "tremor": [round(tz, 2)] if n < 2 else [],
                        "atores": {LU: at_lu, LA: at_la}})
        elif i == 2:                    # a vovó/o vovô também dançam (o coadjuvante da história)
            c1, c2 = cfg["trio"]
            mk = {VO: vo, VZ: vz}

            def ator(c, x, tn, k):
                acs = (("dance", 0.05 * k, "bate_asas"),)
                if c in mk:
                    return fundo(mk[c](x, *acs, turn=tn), 0.85)
                if c == LU:
                    return fundo(lu(x, *acs, oc=oc, turn=tn), 0.85)
                return fundo(a(x, *acs, turn=tn), 0.85)
            out.append({"linhas": 2, "cenario": JARDIM, "camera": {"x": 1300, "y": 600, "zoom": 1.0, "zoom_fim": 1.06},
                        "cantam": [LU], "flash": n == 1, "fx": ["estrelas"] + (cfg["fx"] or []),
                        "objetos": coisa(n, dd, 1300 if n != 1 else 2250),
                        "callout": [cal_flor, cal_nao, call(round(tb, 2), "BATE AS ASAS!", "azul")],
                        "atores": {c1: ator(c1, 750, 0.25, 0), c2: ator(c2, 1850, -0.25, 1)}})
        else:                           # a festa: fundo de dança (1º e 2º) / o jardim florido (3º)
            if cfg["festa"]:
                out.append({"linhas": 2, "cenario": cfg["festa"], "camera": GCAM, "cantam": [LU], "fx": ["estrelas"],
                            "callout": [cal_flor, call(round(tz, 2), "ZUM, ZUM! QUE CONFUSÃO!", "rosa")],
                            "atores": {LA: g(620, ("dance", 0.0, "bate_asas"), ("zum", round(tz, 2)), turn=0.2),
                                       LU: g(1300, ("dance", 0.1, "bate_asas"), ("zum", round(tz + 0.1, 2)), turn=-0.2,
                                             **ks(OC[oc]))}})
            elif i == 3:
                out.append({"linhas": 2, "cenario": JARDIM, "camera": cab(1300), "cantam": [LU], "fx": ["coracoes"],
                            "callout": [call(0.05, "ISSO É FLOR? É, SIM!", "verde"), call(round(tz, 2), "ZUM, ZUM!", "amarelo")],
                            "objetos": canteiro(dd, 1300, 0.6, z=1),
                            "atores": {LU: lu(1300, ("sorriso", 0.1), ("zum", round(tz, 2)), oc=oc)}})
            else:                       # 3º refrão, a cauda instrumental: a festa no jardim florido, todo mundo junto
                out.append({"seg": 0.0, "cenario": JARDIM, "camera": {"x": 1300, "y": 600, "zoom": 1.0, "zoom_fim": 1.1},
                            "fx": ["coracoes", "estrelas"], "titulo": "a festa no jardim: todo mundo batendo as asas",
                            "objetos": gchuva(dd, x=1300, depth=0.5, z=1),
                            "atores": {LA: a(700, ("dance", 0.0, "bate_asas"), turn=0.3),
                                       LU: lu(1900, ("dance", 0.1, "bate_asas"), oc=oc, turn=-0.3),
                                       VO: fundo(vo(1050, ("dance", 0.2, "festa"), turn=0.2, z=0), 0.55),
                                       VZ: fundo(vz(1550, ("dance", 0.3, "festa"), turn=-0.2, z=0), 0.55)}})
    return out


R.partes["refrao#1"] = refrao(1)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 2.4}, {"seg": 2.0}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": BU(1300), "cantam": [LU], "callout": [call(0.2, "ZUM, ZUM! QUE MASSA!", "laranja")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: lu(1720, ("bacana", 0.3), turn=-0.35)}},
    R.dividida({"cenario": JARDIM, "camera": {"x": 1000, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LA: a(1000, ("wave", 0.1), turn=0.2)}},
               {"cenario": JARDIM, "camera": {"x": 1650, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LU: lu(1650, ("wave", 0.2), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.1, "LAURINHA E LUISINHO!", "rosa")]),
    {**banda(d[2]), "titulo": "a banda no jardim"},
    {"seg": d[3], "cenario": JARDIM, "camera": {"x": 1250, "y": 700, "zoom": 1.6, "zoom_fim": 1.72},
     "titulo": "o caracol passeando devagarinho no jardim (o próximo pouso errado…)",
     "objetos": caracol(d[3], x=1100, depth=0.75, anda=(1100, 1300))},
    {"seg": 0.0, "cenario": JARDIM, "camera": corpo(1300), "titulo": "a vovó de vestido florido e o vovô do nariz vermelho dançam",
     "atores": {VO: vo(850, ("dance", 0.0, "bate_asas"), turn=0.3), VZ: vz(1750, ("dance", 0.1, "festa"), turn=-0.3)}},
]


# ───────── ponte: os comandos de voo ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4 + [{"seg": 0.0}])
d = dur(T)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": busto(1300), "cantam": [LU], "callout": [call(0.1, "BATE AS ASAS!", "azul")],
     "atores": {LU: lu(1300, ("dance", 0.0, "bate_asas"))}},
    {"linhas": 1, "cenario": JARDIM, "camera": {"x": 1300, "y": 500, "zoom": 1.0, "zoom_fim": 1.1}, "cantam": [LU],
     "callout": [call(0.1, "VOA PRA CIMA!", "verde")],
     "atores": {LA: a(800, ("fly", 0.2, 850, 800, 1.1), turn=0.0, depth=0.7), LU: lu(1750, ("fly", 0.35, 1750, 780, 1.1), turn=0.0, depth=0.7)}},
    {"linhas": 1, "cenario": JARDIM, "camera": {"x": 1300, "y": 500, "zoom": 1.0, "zoom_fim": 1.06}, "cantam": [LU],
     "callout": [call(0.1, "ZIGUE-ZAGUE, ZIGUE-ZAGUE…", "laranja")],
     "atores": {LU: lu(400, *[("fly", round(0.5 * k, 2), 400 + 380 * (k + 1), 840 if k % 2 else 930, 0.45) for k in range(4)],
                       turn=0.4, y=880, depth=0.7)}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.1, "POUSA BEM DE MANSINHO!", "rosa")],
     "objetos": canteiro(d[3], 2150, 0.45),
     "atores": {LA: a(750, ("fly", 0.0, 750, CHAO, 1.4), y=850, turn=0.3, depth=0.7),
                LU: lu(1500, ("fly", 0.15, 1500, CHAO, 1.4), y=830, turn=-0.3, depth=0.7)}},
    {"seg": 0.0, "cenario": JARDIM, "camera": busto(1300), "titulo": "ufa! tanto zigue-zague cansa",
     "atores": {LU: lu(1300, ("ofegante", 0.0), ("laugh", round(max(0.6, d[4] * 0.6), 2)))}},
]


# ───────── 2º verso: a VIRADA — óculos de sol, o caracol e os óculos na cabeça ─────────
T = R.tempos("verso#2", [{"linhas": 2}] + [{"linhas": 1}] * 6)
d = dur(T)
tcar = em(T[2][0], T[2][2], "caracol", "pousou", default=round(d[2] * 0.2, 2))
tcab = min(em(T[5][0], T[5][2], "cabeça", default=round(d[5] * 0.4, 2)), round(d[5] * 0.45, 2))
R.partes["verso#2"] = [
    {"linhas": 2, "cenario": JARDIM, "camera": {"x": 1300, "y": 560, "zoom": 1.32, "zoom_fim": 1.5}, "cantam": [LU],
     "callout": [call(0.1, "A LAURINHA EMPRESTOU…", "rosa"), call(round(d[0] * 0.5, 2), "ÓCULOS DE SOL!", "laranja")],
     "atores": {LA: a(880, ("entregar", 0.05), ("sorriso", round(d[0] * 0.55, 2)), turn=0.35, **ks({"oculos_sol": 1.0}, (0.55, "oculos_sol", 0.0))),
                LU: lu(1720, ("receber", 0.3), ("bacana", round(d[0] * 0.5, 2)), turn=-0.35, muda=((0.65, "oculos_sol", 1.0),))}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300), "cantam": [LU], "fx": [{"type": ESC, "t0": 0.1}],
     "callout": [call(0.2, "FICOU TUDO ESCURINHO!", "roxo")],
     "atores": {LU: lu(1100, ("enxergar_mal", 0.0), oc="sol", turn=0.3)}},
    {"linhas": 1, "cenario": JARDIM, "camera": {"x": 1300, "y": 640, "zoom": 1.25, "zoom_fim": 1.32}, "cantam": [LU],
     "fx": [{"type": ESC, "t0": 0.0, "forca": 0.8}], "callout": [call(0.2, "POUSOU NO CARACOL!", "verde")],
     "objetos": caracol(d[3], x=1450, depth=0.75, esconde=round(tcar + 0.5, 2)),
     "atores": {LU: lu(600, ("fly", round(max(0.0, tcar - 0.4), 2), 1380, 760, 0.8), ("take", round(tcar + 0.6, 2)), oc="sol",
                       turn=0.4, y=600, z=5, depth=0.7)}},
    {"linhas": 1, "cenario": JARDIM, "camera": busto(1250), "cantam": [LU], "callout": [call(0.2, "MAS A VOVÓ DEU RISADA!", "rosa")],
     "atores": {VO: vo(1250, ("laugh", 0.1), turn=0.1)}},
    {"linhas": 1, "cenario": JARDIM, "camera": BU(1300), "cantam": [LU], "callout": [call(0.2, "E APONTOU PRO LUISINHO!", "azul")],
     "atores": {VO: vo(850, ("point", 0.1), turn=0.35),
                LU: lu(1750, ("look_around", 0.2), turn=-0.3, muda=((0.1, "oculos_sol", 0.0),))}},
    {"linhas": 1, "cenario": JARDIM, "camera": {"x": 1300, "y": 420, "zoom": 1.9, "zoom_fim": 2.05}, "cantam": [LU], "flash": True,
     "callout": [call(0.1, "OS ÓCULOS TÃO NA CABEÇA!", "amarelo")],
     "atores": {LU: lu(1300, ("tocar", 0.0, "cabeca"), ("take", round(tcab + 0.15, 2)),
                       muda=((round(tcab, 2), "oculos_cabeca", 0.0), (round(tcab, 2), "oculos_grau", 1.0)))}},
    {"linhas": 1, "cenario": JARDIM, "camera": corpo(1300), "cantam": [LU], "fx": ["estrelas"],
     "callout": [call(0.2, "TAVA ALI O TEMPO TODINHO!", "verde")],
     "atores": {LA: a(700, ("laugh", 0.1), turn=0.35), LU: lu(1300, ("laugh", 0.2), oc="grau", turn=0.0),
                VO: fundo(vo(1950, ("laugh", 0.3), turn=-0.3), 0.75)}},
]
banda.oc = "grau"
R.partes["refrao#2"] = refrao(2)


# ───────── intervalo 2 (instrumental): agora sim! de óculos ele enxerga o jardim ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
dd2 = [round(D2 * f_, 2) for f_ in (0.2, 0.2, 0.2, 0.2)]
dd2.append(round(D2 - sum(dd2), 2))
R.partes["intervalo#2"] = [
    {"seg": dd2[0], "cenario": JARDIM, "camera": busto(1300), "fx": ["estrelas"], "titulo": "de óculos, agora ele enxerga tudo!",
     "atores": {LU: lu(1300, ("look_around", 0.0), ("sorriso", round(dd2[0] * 0.55, 2)), oc="grau")}},
    {"seg": dd2[1], "cenario": JARDIM, "camera": {"x": 1500, "y": 620, "zoom": 1.25, "zoom_fim": 1.35}, "titulo": "pede desculpa pro caracol — e ele sai do casco",
     "objetos": caracol(dd2[1], x=1650, depth=0.75, escondido=1.0, sai=round(dd2[1] * 0.4, 2)),
     "atores": {LU: lu(1050, ("wave", 0.2), ("fofinho", round(dd2[1] * 0.5, 2)), oc="grau", turn=0.35)}},
    {**banda(dd2[2]), "titulo": "a banda no jardim (o Luisinho de óculos)"},
    {"seg": dd2[3], "cenario": JARDIM, "camera": corpo(1300), "titulo": "a vovó e o vovô dançam embaixo do guarda-chuva",
     "objetos": gchuva(dd2[3], x=1300, depth=0.7, z=1),
     "atores": {VO: vo(950, ("dance", 0.0, "bate_asas"), turn=0.3), VZ: vz(1650, ("dance", 0.1, "bate_asas"), turn=-0.3)}},
    {"seg": 0.0, "cenario": JARDIM, "camera": corpo(1300), "fx": ["coracoes"], "titulo": "o pó da flor, finalmente: numa flor de verdade",
     "objetos": canteiro(dd2[4], 1400, 0.55, z=1),
     "atores": {LU: lu(500, ("fly", 0.2, 1350, 860, 1.2), ("cheguei", 1.6), oc="grau", turn=0.4, y=800, z=4, depth=0.7)}},
]
R.partes["refrao#3"] = refrao(3)


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4 + [{"seg": 0.0}])
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": JARDIM, "camera": BU(1300), "cantam": [LU], "callout": [call(0.2, "E VOCÊ? JÁ PERDEU ALGUMA COISA?", "roxo")],
     "titulo": "o Luisinho pergunta e a Laurinha confere se o laço tá no lugar",
     "atores": {LU: lu(1720, ("apontar_camera", 0.1), oc="grau", turn=-0.3),
                LA: a(880, ("ajeitar_laco", round(d[0] * 0.35, 2)), ("laugh", round(d[0] * 0.7, 2)), turn=0.35)}},
    {"linhas": 1, "cenario": "danca_raios_verde", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"],
     "cantam": [LU],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {VO: g(640, ("bacana", 0.2), turn=0.2, **ks({"vestido": 1.0})) | {"depth": 1.0, "expr": "joy"}}},
    {"linhas": 1, "cenario": CASA, "camera": BU(1300), "cantam": [LU], "callout": [call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")],
     "atores": {LU: lu(880, ("point", 0.1), oc="grau", turn=0.3), MA: a(1720, ("wave", 0.2), turn=-0.3)}},
    {"linhas": 1, "cenario": "danca_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [LU],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {LA: g(560, ("point", 0.2), ("zum", max(0.6, round(d[3] - 1.4, 2))), turn=0.2) | {"depth": 1.0}}},
    {"seg": 0.0, "cenario": CASA, "camera": BU(1300), "fx": ["coracoes"], "titulo": "a mamãe já se inscreveu: joinha pro Luisinho",
     "atores": {MA: a(880, ("bacana", 0.1), turn=0.3), LU: lu(1720, ("sorriso", 0.2), oc="grau", turn=-0.3)}},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": round(min(2.8, dfim - 1.0), 2), "cenario": JARDIM, "camera": corpo(1300), "fx": ["notas"], "cantam": [LU],
     "callout": [call(0.2, "ISSO É FLOR?", "amarelo"), call(1.4, "TCHAU!", "amarelo")],
     "objetos": caracol(2.8, x=1300, depth=0.5, anda=(1300, 1340)),
     "atores": {LA: a(700, ("wave", 0.0), turn=0.35), LU: lu(1900, ("beijo", 0.1), ("wave", 1.3), oc="grau", turn=-0.35)}},
    {"seg": 0.0, "cenario": JARDIM, "camera": cab(1300), "flash": True, "cantam": [LU],
     "callout": [call(0.2, "ZUM, ZUM!", "amarelo")], "titulo": "o último zum: de óculos, na flor de verdade",
     "objetos": canteiro(2.4, 1300, 0.6, z=1),
     "atores": {LU: lu(1300, ("zum", 0.1), ("sorriso", 1.0), oc="grau")}},
]


# ── vida no cenário: uma nuvem no céu e as flores do jardim (07/12: só o que é desta história) ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    if cen in (CASA, JARDIM) and not any(k.startswith("nv") for k in ob):
        x0 = (300, 1700, 900, 2100)[j % 4]
        ob["nv0"] = obj("nuvem", x0, 240, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 260)})
    if cen == JARDIM and not sb.get("tela_dividida") and not any(o.get("id") == "canteiro" for o in ob.values()):
        xs = [o["x"] for o in ob.values() if o.get("id") in ("guarda_chuva", "caracol")]
        xc = (450 if xs[0] > 1300 else 2200) if xs else (450, 2200)[j % 2]
        ob["ct"] = obj("canteiro", xc, CHAO - 80, 0.32, dd, z=1, lin={"vento": (0.0, round(dd, 1))})   # atrás da linha dos pés
    if not ob:
        sb.pop("objetos", None)


for chave, planos in R.partes.items():
    k_info = chave if chave in R.info else f"{chave}#1"
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(k_info, planos))):
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), j)

R.salvar("Roteiro de 41 'Isso é Flor?' (take 'Isso é Flor', 2:41, Style batida nova, nota 4,7; letra na receita dos "
         "Fofolucos): o Luisinho sem óculos no jardim da vovó — os óculos estão na cabeça dele o tempo todo (oculos_cabeca); "
         "pousa no vestido florido da vovó (canal novo `vestido`), no guarda-chuva colorido (prop novo `guarda_chuva`) e no "
         "nariz vermelho do vovô (canal novo `nariz_vermelho`); refrão com o passo novo `bate_asas`; 2º verso: óculos de sol "
         "(canal novo `oculos_sol`, efeito novo `escurinho`), pousa no caracol (prop novo `caracol`), a vovó aponta e ele "
         "puxa os óculos pro rosto (canal novo `oculos_grau`); ação nova `enxergar_mal`. Tudo no jardim da vovó. Gerado por "
         "scripts/roteiros/ep41_isso_e_flor.py.")

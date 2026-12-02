"""Roteiro verso a verso do canal FOFOLUCOS — 13 "Dança da Gosma!" (take inteiro, 2:54, 136 BPM, Dó maior, estilo F5, nota 4,7;
série "DANÇA DO/DA ___") → canais/fofolucos/musicas/13_danca_da_gosma/roteiro.json.

Na ESCOLA DOS MONSTRINHOS o TECO inventa: mistura tinta (`potes_tinta`) e sabão (`sabonete`), põe no PANELÃO pra
esquentar… e sai a GOSMA (prop novo `gosma`: bolha verde-água molenga com carinha; canais `derrete`, `estica`, `pulo`,
`sorri`) que pula no chão — PLOFT! — e chama a turma. Refrão = A DANÇA: estilo novo `gosma` (derrete devagar até o chão e
levanta num PULÃO) + RAWR. Ponte = comandos (ação nova `derreter`: bracinho / cabeça; `grudado`: o pé grudado e puxa;
balança molenga, escorrega de lado — `slip` —, estica e BOING). 2º verso = a VIRADA: o NHOQUE acha que é GELATINA
(`gelatina` na mesa do jantar), chega de colher… a gosma pula, faz cosquinha no nariz e GRUDA nele todinho (canal novo
`gosma` do monstrinho) — e ele dança feliz.
Bíblia: canais/fofolucos/BIBLIA_VISUAL.md — CABEÇA / BUSTO / CORPO, chifres/antenas no quadro, closes do Zuzu em BUSTO,
nunca monstrinho na frente da própria cor, nunca "monstro". Objetos animados por plano: alvo fixo 1,8–3,0 (30/11).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/fo13_danca_da_gosma.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, Roteiro, busto, cab, call, corpo  # noqa: E402

R = Roteiro("fofolucos/ep13-danca-da-gosma", "13_danca_da_gosma", "gogo")
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
ESCOLA, COZ, FESTA, PARQUE, VILA, PALCO, NOITE, JAN, BAN, CAMPO, CEU, QUARTO = (
    "mon_escola", "mon_cozinha", "mon_festa", "mon_parque", "mon_vila", "mon_palco", "mon_noite", "mon_jantar", "mon_banheiro",
    "mon_campinho", "mon_abertura", "mon_quarto")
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


def gosma(d, x, y=CHAO + 20, depth=0.8, key="gm", z=3, danca=True, pulos=(), derrete=None, estica=None, x1=None,
          sorri=1.0, lado=1.0):
    """a GOSMA: `danca` = derrete e levanta no ritmo (a dança da gosma); `pulos` = pulinhos (sobe o y);
    `derrete`/`estica` = (v0, v1) ao longo do plano; `x1` = escorrega até lá."""
    d = max(0.6, d)
    pts, lin = {}, {}
    if danca:
        cada = 1.76                                           # 4 batidas a 136 BPM: derrete… e PULÃO
        ts = [round(0.1 + cada * i, 2) for i in range(int((d - 0.2) / cada) + 1)]
        pts["derrete"] = [p for t in ts for p in ((round(t + cada * 0.6, 2), 0.7), (round(t + cada * 0.78, 2), 0.0))]
        pts["pulo"] = [p for t in ts for p in ((round(t + cada * 0.8, 2), 1.0), (round(t + cada * 0.95, 2), 0.0))]
    if pulos:
        pts["y"] = [p for t in pulos for p in ((round(t, 2), y - 150), (round(t + 0.35, 2), y))]
        pts.setdefault("pulo", []).extend(p for t in pulos for p in ((round(t, 2), 1.0), (round(t + 0.35, 2), 0.0)))
    if derrete:
        lin["derrete"] = derrete
    if estica:
        lin["estica"] = estica
    if x1 is not None:
        lin["x"] = (x, x1)
    for k_ in pts:
        pts[k_] = [p for p in pts[k_] if p[0] < d - 0.05]
    return {key: obj("gosma", x, y, depth, d, z=z, fixo={"sorri": sorri, "lado": lado, "derrete": 0.0, "pulo": 0.0, "estica": 0.0,
                                                          "y": y}, lin=lin or None, pts={k_: v for k_, v in pts.items() if v} or None)}


def melado(v0, v1=None, t1=None):
    """a gosma GRUDADA no monstrinho (canal `gosma`): fixa em v0, ou indo de v0 a v1 até t1."""
    if v1 is None:
        return {"pose": {"gosma": float(v0)}}
    return {"pose": {"gosma": float(v0)}, "keys": [{"t": 0.0, "pose": {"gosma": float(v0)}, "ease": "step"},
                                                   {"t": round(t1, 2), "pose": {"gosma": float(v1)}, "ease": "inout"}]}


def panela(d, x, ploc=(), key="pan", depth=0.62, z=2):
    pts = {"ploc": [p for t in ploc for p in ((round(t, 2), 1.0), (round(t + 0.3, 2), 0.0))]} if ploc else None
    return {key: obj("panelao", x, CHAO, depth, d, z=z, fixo={"tampa": 0.0, "cheio": 1.0, "fogo": 1.0},
                     lin={"treme": (0.0, round(max(0.6, d) * 2, 2)), "chama": (0.0, round(max(0.6, d) * 3, 1))}, pts=pts)}


def banda(cen, d, extra=None, obj_extra=None):
    p = R.banda(cen, d, teclado=True, sax=ZU, bateria=BI, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04}, extra=extra)
    p["cantam"] = [ZU]
    if obj_extra:
        p["objetos"].update(obj_extra)
    return p


def dancam(quem, d, style="gosma", xs=(380, 960, 1540), turns=(0.2, 0.0, -0.2), **kw):
    return {c: g(x, ("dance", 0.05 * j, style), turn=tv) | kw for j, (c, x, tv) in enumerate(zip(quem, xs, turns))}


# ───────── intro (a voz acaba aos 11 s; depois a banda e a turma a caminho da escola) ─────────
T = R.tempos("intro#1", [{"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 4.2}, {"seg": 0.0}])
d = dur(T)
tpl = em(T[1][0], T[1][2], "ploft", default=round(d[1] * 0.3, 2))
R.partes["intro#1"] = [
    {"linhas": 1, "cenario": ESCOLA, "camera": corpo(1300), "titulo": "dança da gosma", "cantam": [TE],
     "callout": [call(0.3, "DANÇA DA GOSMA!", "verde")],
     "objetos": gosma(d[0], 1550, danca=False, pulos=(0.4, round(d[0] * 0.55, 2))),
     "atores": {TE: a(850, ("shock_reaction", 0.2), turn=0.35, expr="surprised")}},
    {"linhas": 1, "cenario": ESCOLA, "camera": {"x": 1300, "y": 720, "zoom": 1.7, "zoom_fim": 1.82}, "cantam": [TE],
     "tremor": [round(tpl, 2), round(tpl + 0.5, 2)],
     "callout": [call(round(tpl, 2), "PLOFT, PLOFT…", "azul"), call(round(d[1] * 0.7, 2), "RAWR!", "vermelho")],
     "objetos": gosma(d[1], 1300, depth=0.9, danca=False, pulos=(round(tpl - 0.3, 2), round(tpl + 0.2, 2)), key="gm2")},
    {"linhas": 1, "cenario": "mon_xadrez_laranja", "camera": GCAM, "flash": True, "fx": ["estrelas"], "cantam": [GO],
     "callout": [call(0.1, "FOFOLUCOS! RAWR!", "roxo")],
     "atores": {TE: g(210, ("rawr", 0.3), turn=0.2), GO: g(710, ("rawr", 0.38)), BI: g(1210, ("rawr", 0.46)),
                MI: g(1710, ("rawr", 0.54), turn=-0.2)}},
    {**banda(PALCO, max(0.6, d[3]), obj_extra=gosma(d[3], 2350, depth=0.6, key="gmb", z=2)), "titulo": "a banda e a gosma"},
    {"seg": max(0.6, d[4]), "cenario": VILA, "camera": corpo(1300, 1450), "titulo": "a turma vai pra escola", "cantam": [GO],
     "atores": {GO: anda(a(700, turn=0.4, expr="joy"), 1200, d[4], como="walk"),
                MI: anda(a(1300, turn=0.4, expr="joy"), 1850, d[4], como="walk", t0=0.2)}},
]


# ───────── 1º verso: a invenção do Teco ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
tpf = em(T[5][0], T[5][2], "ploft", default=round(d[5] * 0.45, 2))
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": ESCOLA, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.3, "NA ESCOLA DOS MONSTRINHOS!", "azul")],
     "atores": {TE: a(850, ("wave", 0.2), turn=0.35), BI: a(1750, ("dance", 0.1, "cabeca"), turn=-0.35)}},
    {"linhas": 1, "cenario": ESCOLA, "camera": busto(1300), "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.3, "O TECO QUIS INVENTAR!", "roxo")],
     "atores": {TE: a(1300, ("pensar", 0.1), ("cheguei", round(d[1] * 0.6, 2)))}},
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.3, "MISTUROU TINTA E SABÃO…", "laranja")],
     "objetos": {"tin": obj("potes_tinta", 1750, CHAO + 10, 0.55, d[2], z=3),
                 "sb": obj("sabonete", 1500, CHAO - 10, 0.4, d[2], z=3, fixo={"bolhas": 1.0}, pts={"pulo": [(0.8, 1.0), (1.2, 0.0)]})},
     "atores": {TE: a(950, ("take", 0.3), turn=0.35, segura="colher")}},
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.3, "PÔS NA PANELA PRA ESQUENTAR!", "vermelho")],
     "objetos": panela(d[3], 1550),
     "atores": {TE: a(1000, ("dance", 0.0, "balanco"), turn=0.35, segura="colher")}},
    {"linhas": 1, "cenario": COZ, "camera": {"x": 1450, "y": 650, "zoom": 1.55, "zoom_fim": 1.65}, "cantam": [GO],
     "callout": [call(0.3, "SAIU UMA GOSMA MOLENGA…", "verde")],
     "objetos": {**panela(d[4], 1450, ploc=(0.3, 1.4), key="pan2", z=3),
                 **gosma(d[4], 1450, y=CHAO - 160, depth=0.6, danca=False, estica=(0.0, 0.8), key="gm3", z=2)}},
    {"linhas": 1, "cenario": COZ, "camera": corpo(1300), "cantam": [GO], "tremor": [round(tpf, 2)],
     "callout": [call(round(tpf, 2), "PLOFT! NO CHÃO!", "azul")],
     "objetos": {**panela(d[5], 1800, key="pan3"),
                 **gosma(d[5], 1700, depth=0.75, danca=False, pulos=(round(max(0.1, tpf - 0.35), 2),), x1=1250, key="gm4")},
     "atores": {TE: a(700, ("shock_reaction", round(tpf, 2)), turn=0.35)}},
    {"linhas": 1, "cenario": COZ, "camera": {"x": 1300, "y": 720, "zoom": 1.7, "zoom_fim": 1.82}, "cantam": [GO], "fx": ["coracoes"],
     "callout": [call(0.3, "DEU UM SORRISO…", "rosa")],
     "objetos": gosma(d[6], 1300, depth=0.9, danca=False, estica=(0.0, 0.3), key="gm5")},
    R.dividida({"cenario": COZ, "camera": {"x": 1300, "y": 650, "zoom": 1.4, "zoom_fim": 1.48},
                "objetos": gosma(d[7], 1300, depth=0.8, key="gm6")},
               {"cenario": ESCOLA, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [GO],
                "atores": {GO: a(1150, ("laugh", 0.1), turn=0.3), MI: a(1500, ("jump", 0.4, 100), turn=-0.3, expr="joy")}},
               linhas=1, layout="diagonal", callout=[call(0.2, "VEM DANÇAR COMIGO, ENTÃO!", "verde")]),
]


# ───────── refrão: dança da gosma! derrete, derrete no chão! rawr! levanta num pulão! ─────────
REF = {
    1: dict(cen=ESCOLA, quem=(TE, GO), trio=("mon_xadrez_azul", (MI, ZU, NH)), close=(BI, ESCOLA), melado=False),
    2: dict(cen=PARQUE, quem=(MI, BI), trio=("mon_raios_verde", (TE, ZU, NH)), close=(ZU, PARQUE), melado=True),
    3: dict(cen=FESTA, quem=(NH, ZU), trio=("mon_raios_laranja", (GO, BI, MI)), close=(GO, FESTA), melado=True),
}


def refrao(n):
    linhas = len(R.bloco(f"refrao#{n}")[1])
    T = R.tempos(f"refrao#{n}", [{"linhas": 2}] * (linhas // 2))
    out = []
    cfg = REF[n]
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tr = em(t0, versos, "rawr", "levanta", default=round(dd * 0.5, 2))
        cal = [call(0.1, "DANÇA DA GOSMA!", "verde"), call(round(tr, 2), "DERRETE… E LEVANTA NUM PULÃO!", "laranja")]
        mel = lambda c: melado(1.0) if (cfg["melado"] and c == NH) else {}          # noqa: E731 — o Nhoque melado depois da virada
        if i % 4 == 0:                                     # dois monstrinhos e a gosma dançam juntos
            q1, q2 = cfg["quem"]
            out.append({"linhas": 2, "cenario": cfg["cen"], "camera": corpo(1300), "cantam": [q1], "fx": ["estrelas"], "callout": cal,
                        "objetos": gosma(dd, 1300, depth=0.7, key=f"gmr{n}", z=2),
                        "atores": {q1: a(700, ("dance", 0.0, "gosma"), turn=0.3, **mel(q1)),
                                   q2: a(1900, ("dance", 0.1, "gosma"), turn=-0.3, **mel(q2))}})
        elif i % 4 == 1:                                   # o monstrinho derrete × a gosma derrete (igualzinho)
            q, _ = cfg["close"]
            out.append(R.dividida(
                {"cenario": cfg["cen"], "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [q],
                 "atores": {q: a(1300, ("dance", 0.0, "gosma"), ("rawr", round(tr, 2)), turn=0.3)}},
                {"cenario": cfg["cen"], "camera": {"x": 1300, "y": 650, "zoom": 1.4, "zoom_fim": 1.48},
                 "objetos": gosma(dd, 1300, depth=0.85, key=f"gmd{n}")},
                linhas=2, layout="diagonal", callout=cal))
        elif i % 4 == 2:                                   # a turma no fundo colorido
            cen, trio = cfg["trio"]
            out.append({"linhas": 2, "cenario": cen, "camera": GCAM, "flash": n == 1, "fx": ["estrelas"], "cantam": [trio[1]],
                        "callout": [call(0.1, "DERRETE, DERRETE NO CHÃO!", "verde")],
                        "atores": {c: at | mel(c) for c, at in dancam(trio, dd).items()}})
        else:                                              # RAWR e o PULÃO de pertinho (Zuzu em BUSTO)
            q, cen = cfg["close"]
            out.append({"linhas": 2, "cenario": cen, "camera": busto(1300), "cantam": [q], "fx": ["estrelas"],
                        "callout": [call(round(tr, 2), "RAWR! LEVANTA NUM PULÃO!", "roxo")],
                        "atores": {q: a(1300, ("dance", 0.0, "gosma"), ("rawr", round(tr, 2)))}})
    return out


for n in (1, 2, 3):
    R.partes[f"refrao#{n}"] = refrao(n)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"seg": 2.6}, {"seg": 4.0}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": VILA, "camera": busto(1300), "cantam": [ZU], "callout": [call(0.1, "FOFOLUCOS! RAWR!", "laranja")],
     "objetos": gosma(d[0], 1650, depth=0.42, danca=False, pulos=(0.5,), key="gmi", z=4),
     "atores": {ZU: a(1050, ("rawr", 0.2), turn=0.3)}},
    R.dividida({"cenario": "mon_brilho_azul", "camera": GCAM, "cantam": [TE], "atores": {TE: g(960, ("rawr", 0.1)) | {"depth": 1.3}}},
               {"cenario": "mon_raios_verde", "camera": GCAM, "atores": {NH: g(960, ("rawr", 0.25)) | {"depth": 1.3}}},
               linhas=1, layout="diagonal", callout=[call(0.1, "FOFOLUCOS!", "roxo")]) | {"seg": 2.6},
    {**banda(PALCO, max(0.6, d[2]), obj_extra=gosma(d[2], 2350, depth=0.6, key="gmb2", z=2)), "seg": 4.0, "titulo": "a banda e a gosma"},
    {"seg": 0.0, "cenario": CAMPO, "camera": corpo(1300, 1500), "fx": ["estrelas"], "titulo": "a gosma escorrega no campinho",
     "cantam": [GO], "objetos": gosma(d[3], 700, depth=0.7, danca=False, derrete=(0.3, 0.3), x1=1900, key="gmc"),
     "atores": {BI: a(1500, ("slip", 1.0), ("sacudir", 2.0), turn=-0.3)}},
]


# ───────── ponte: os comandos da dança da gosma ─────────
T = R.tempos("ponte#1", [{"linhas": 1}, {"linhas": 1}, {"linhas": 2}, {"linhas": 2}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}])
d = dur(T)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": QUARTO, "camera": busto(1300), "cantam": [GO], "callout": [call(0.1, "DERRETE O BRACINHO!", "verde")],
     "atores": {GO: a(1300, ("derreter", 0.1, "bracinho"))}},
    {"linhas": 1, "cenario": PARQUE, "camera": busto(1300), "cantam": [GO], "callout": [call(0.1, "DERRETE A CABEÇA!", "rosa")],
     "atores": {MI: a(1300, ("derreter", 0.1, "cabeca"))}},
    {"linhas": 2, "cenario": ESCOLA, "camera": corpo(1300), "cantam": [GO],
     "callout": [call(0.1, "GRUDA O PÉ NO CHÃO…", "azul"), call(round(d[2] * 0.5, 2), "E PUXA, PUXA, DEPRESSA!", "laranja")],
     "objetos": gosma(d[2], 1300, y=CHAO + 30, depth=0.75, danca=False, derrete=(1.0, 1.0), key="gmp", z=1),
     "atores": {TE: a(1300, ("grudado", 0.2), turn=0.2)}},
    {"linhas": 2, "cenario": FESTA, "camera": corpo(1300), "cantam": [GO], "fx": ["estrelas"],
     "callout": [call(0.1, "E MAIS!", "verde"), call(round(d[3] * 0.3, 2), "BALANÇA, MOLENGA!", "rosa")],
     "atores": {BI: a(850, ("cheguei", 0.0), ("dance", round(d[3] * 0.3, 2), "balanco"), turn=0.35),
                ZU: a(1750, ("dance", round(d[3] * 0.3, 2), "balanco"), turn=-0.35)}},
    {"linhas": 1, "cenario": CAMPO, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.1, "ESCORREGA DE LADO!", "azul")],
     "objetos": gosma(d[4], 1250, y=CHAO + 30, depth=0.7, danca=False, derrete=(1.0, 1.0), key="gmp2", z=1),
     "atores": {NH: a(1050, ("slip", 0.2), turn=0.3)}},
    {"linhas": 1, "cenario": NOITE, "camera": {"x": 1300, "y": 560, "zoom": 1.25, "zoom_fim": 1.4}, "cantam": [GO],
     "callout": [call(0.1, "ESTICA, ESTICA, ESTICA…", "roxo")],
     "objetos": gosma(d[5], 1300, depth=0.9, danca=False, estica=(0.0, 1.0), key="gme")},
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [GO], "flash": True, "fx": ["estrelas"], "tremor": [0.3],
     "callout": [call(0.2, "BOING! QUE PULO ENGRAÇADO!", "laranja")],
     "objetos": gosma(d[6], 1650, depth=0.75, danca=False, pulos=(0.2,), key="gmbo"),
     "atores": {GO: a(950, ("jump", 0.25, 170), ("laugh", 1.1), turn=0.35)}},
]


# ───────── 2º verso: a VIRADA — o Nhoque acha que é gelatina ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
MESA_Y = CHAO - 240 * 0.7 * 1.45 + 4                     # o tampo da mesa do jantar
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": JAN, "camera": busto(1000), "cantam": [GO], "callout": [call(0.3, "MAS O NHOQUE, COMILÃO…", "vermelho")],
     "atores": {NH: a(1000, ("eat", 0.2), turn=0.3, segura="biscoito_mordido")}},
    {"linhas": 1, "cenario": JAN, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.3, "VIU A GOSMA E SE ANIMOU!", "verde")],
     "objetos": {"mesa": obj("mesa", 1600, CHAO, 0.7, d[1], z=1, fixo={"tom": 2.0}),
                 "gel": obj("gelatina", 1450, MESA_Y, 0.45, d[1], z=2, lin={"treme": (0.0, round(d[1] * 2, 1))}),
                 **gosma(d[1], 1750, y=MESA_Y, depth=0.45, danca=False, key="gmj")},
     "atores": {NH: a(850, ("look_around", 0.1), turn=0.35, expr="joy")}},
    R.dividida({"cenario": JAN, "camera": {"x": 1600, "y": 700, "zoom": 1.6, "zoom_fim": 1.7},
                "objetos": {"mesa": obj("mesa", 1600, CHAO, 0.7, d[2], z=1, fixo={"tom": 2.0}),
                            **gosma(d[2], 1600, y=MESA_Y, depth=0.5, danca=False, estica=(0.0, 0.4), key="gmj2")}},
               {"cenario": JAN, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [NH],
                "atores": {NH: a(1300, ("fofinho", 0.1), turn=0.3)}},
               linhas=1, layout="diagonal", callout=[call(0.2, "QUE GELATINA GIGANTE!", "rosa")]),
    {"linhas": 1, "cenario": JAN, "camera": corpo(1350), "cantam": [GO], "callout": [call(0.3, "PEGOU A COLHER… E CHEGOU!", "laranja")],
     "objetos": {"mesa": obj("mesa", 1700, CHAO, 0.7, d[3], z=1, fixo={"tom": 2.0}),
                 **gosma(d[3], 1750, y=MESA_Y, depth=0.45, danca=False, key="gmj3")},
     "atores": {NH: anda(a(700, turn=0.4, expr="sly", segura="colher"), 1250, d[3])}},
    R.dividida({"cenario": JAN, "camera": {"x": 1600, "y": 650, "zoom": 1.5, "zoom_fim": 1.6}, "tremor": [0.5],
                "objetos": {"mesa": obj("mesa", 1600, CHAO, 0.7, d[4], z=1, fixo={"tom": 2.0}),
                            **gosma(d[4], 1600, y=MESA_Y, depth=0.5, danca=False, pulos=(0.3,), key="gmj4")}},
               {"cenario": JAN, "camera": {"x": 1300, "y": 560, "zoom": 1.5, "zoom_fim": 1.58}, "cantam": [GO],
                "atores": {NH: a(1300, ("look_around", 0.1), expr="surprised", segura="colher")}},
               linhas=1, layout="vertical", callout=[call(0.3, "A GOSMA DEU UM PULINHO!", "verde")]),
    {"linhas": 1, "cenario": JAN, "camera": busto(1300), "cantam": [NH], "fx": ["coracoes"],
     "callout": [call(0.3, "FEZ COSQUINHA NO NARIZ!", "rosa")],
     "atores": {NH: a(1300, ("cosquinha", 0.1), segura="colher")}},
    {"linhas": 1, "cenario": JAN, "camera": corpo(1300), "cantam": [GO], "tremor": [0.4],
     "callout": [call(0.3, "GRUDOU NO NHOQUE TODINHO!", "verde")],
     "atores": {NH: a(950, ("shock_reaction", 0.2), turn=0.3, **melado(0.0, 1.0, min(1.0, d[6] * 0.6)))}},
    {"linhas": 1, "cenario": FESTA, "camera": corpo(1300), "cantam": [NH], "fx": ["estrelas"],
     "callout": [call(0.3, "E ELE DANÇOU, FELIZ!", "laranja")],
     "objetos": gosma(d[7], 1800, depth=0.7, key="gmf", z=2),
     "atores": {NH: a(950, ("dance", 0.0, "gosma"), turn=0.35, expr="joy", **melado(1.0))}},
]


# ───────── intervalo 2 (só instrumental, 6,5 s): banho no Nhoque melado ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
d1 = round(D2 * 0.36, 2)
d2 = round(D2 * 0.32, 2)
NA_BANHEIRA = CHAO - 120
R.partes["intervalo#2"] = [
    {"seg": d1, "cenario": BAN, "camera": corpo(1300), "fx": ["coracoes"], "titulo": "banho de espuma no Nhoque melado", "cantam": [GO],
     "objetos": {"bh": obj("banheira", 1300, CHAO, 0.7, d1, z=4, fixo={"espuma": 0.8, "patinho": 1.0, "respingo": 0.0},
                           lin={"bolhas": (0.0, round(d1 * 1.2, 2))}),
                 **gosma(d1, 1900, depth=0.55, danca=False, pulos=(0.6, 2.0), key="gmbn")},
     "atores": {NH: a(1300, ("esfregar", 0.2, "barriga"), y=NA_BANHEIRA, z=2, **melado(1.0, 0.3, d1 - 0.3))}},
    {"seg": d2, "cenario": QUARTO, "camera": busto(1300), "fx": ["estrelas"], "titulo": "a Mimi derrete na cama", "cantam": [GO],
     "atores": {MI: a(1300, ("derreter", 0.1, "tudo"))}},
    {"seg": round(D2 - d1 - d2, 2), "cenario": VILA, "camera": corpo(1300), "fx": ["estrelas"], "titulo": "a turma dança na Vila", "cantam": [GO],
     "objetos": gosma(D2 - d1 - d2, 1300, depth=0.65, key="gmv", z=2),
     "atores": {MI: a(650, ("dance", 0.0, "gosma"), turn=0.3), TE: a(1950, ("dance", 0.05, "gosma"), turn=-0.3)}},
]


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": ESCOLA, "camera": cab(1300), "cantam": [GO], "callout": [call(0.2, "E VOCÊ? DERRETE NO CHÃO?", "roxo")],
     "atores": {GO: a(1300, ("apontar_camera", 0.1), expr="joy")}},
    {"linhas": 1, "cenario": "mon_brilho_azul", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"], "cantam": [NH],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {NH: g(640, ("bacana", 0.2), turn=0.2) | {"depth": 1.0}}},
    {"linhas": 1, "cenario": VILA, "camera": busto(1300), "callout": [call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")], "cantam": [TE],
     "atores": {TE: a(850, ("point", 0.1), turn=0.3), MI: a(1750, ("wave", 0.2), turn=-0.25)}},
    {"linhas": 1, "cenario": "mon_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [GO],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {GO: g(560, ("point", 0.2), ("rawr", max(0.6, round(d[3] - 1.4, 2))), turn=0.2) | {"depth": 1.0}}},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": 2.0, "cenario": CEU, "camera": corpo(1300), "fx": ["estrelas"], "cantam": [GO],
     "callout": [call(0.1, "FOFOLUCOS! TCHAU!", "roxo")],
     "atores": {c: a(x, ("wave", 0.0 + 0.1 * k), turn=tn_, y=y, depth=dp, z=zz) for k, (c, x, y, dp, zz, tn_) in
                enumerate(((TE, 400, 880, 0.62, 2, 0.3), (MI, 1000, 880, 0.62, 2, 0.15), (NH, 1600, 880, 0.62, 2, -0.15),
                           (ZU, 2200, 880, 0.62, 2, -0.3), (BI, 700, 975, 0.74, 3, 0.2), (GO, 1900, 975, 0.74, 3, -0.2)))}},
    {"seg": round(dfim - 2.0, 2), "cenario": ESCOLA, "camera": {"x": 1300, "y": 720, "zoom": 1.6, "zoom_fim": 1.75}, "flash": True,
     "callout": [call(0.2, "PLOFT!", "verde")], "titulo": "o ploft final da gosma", "cantam": [GO],
     "objetos": gosma(dfim - 2.0, 1300, depth=0.9, danca=False, derrete=(0.0, 1.0), key="gmfim")},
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
    elif falta and not sb.get("tela_dividida") and (cen in (FESTA, ESCOLA, COZ, JAN, QUARTO, PALCO)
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

R.salvar("Roteiro do canal Fofolucos — 13 'Dança da Gosma!' (take inteiro, 2:54, F5, nota 4,7; série Dança do/da): a invenção do "
         "Teco na escola (tinta + sabão no panelão) e a GOSMA (prop novo `gosma`); refrão = a dança (estilo novo `gosma`: derrete "
         "e levanta num pulão); ponte de comandos (ações novas `derreter`, `grudado`); a virada: o Nhoque acha que é gelatina e "
         "fica melado (canal `gosma`). Gerado por scripts/roteiros/fo13_danca_da_gosma.py.")

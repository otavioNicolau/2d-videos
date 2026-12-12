"""Roteiro verso a verso de 42 "Segura, Papai!" (take "Segura, Papai!", 2:56, 136 BPM, Style batida nova (suingueira),
nota 4,8; letra na receita dos Fofolucos, reescrita 11/12) → canais/laurinha/musicas/42_segura_papai/roteiro.json.

O PAPAI (personagem novo, aprovado 11/12: verde, topetinho e bigode castanho; adulto 1,3×) é o herói do Luisinho.
O fio do clipe é a brincadeira de JOGAR PRO ALTO: ações novas `jogar_pro_alto` (o papai agacha e estica os braços pro céu,
junto com o `jump` alto do Luisinho) e `pegar` (braços abertos e o abraço fecha no instante em que ele cai no colo).
1º verso = o papai herói da letra, cada verso no seu lugar: joga pro alto (quintal), conserta a bicicleta (oficina,
item novo `chave_inglesa`), dança igual um sapo (`sapinho`), queima a pipoca (cozinha, panelão com o canal novo
`queimada`), ronca igual um leão (sala: dorme sentado no sofá, Zzz e a JUBA de leão aparecendo) e o abraço.
Refrão = "Segura, papai! Lá vou eu!" (o papai joga) / "Me joga pro alto, até o céu!" (corte pro CÉU: ele passa pelas
nuvens) / "Zum, zum! Me pegou! Valeu!" (ele cai do alto direto no colo). Ponte = comandos: `musculo`, `aviao`, me gira
(o papai gira com ele no alto), abraço grandão. 2º verso = a VIRADA no parque, domingo: o Luisinho tenta jogar o papai
pro alto (ação nova `forca`), não aguenta, cai sentadinho "que nem um sapo"; o papai ri, pega ele do chão e faz o
músculo: "o herói sou eu, campeão!". A Laurinha também é jogada (a vez dela) e voa com ele no céu.
Contexto (07/12): só o que a letra traz — o papai, a dupla, a bicicleta, a pipoca, o sofá, o céu e o parque de domingo
(+ a mamãe do convite). Padrão da Laurinha: escala 1,7, adultos 1,3× sem profundidade solta, no máximo 2 grandes por
plano (exceto a festa final), BU; movimento B.
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/ep42_segura_papai.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, LA, LU, Roteiro, busto, cab, call, corpo  # noqa: E402

from toonstudio.characters.base import expression  # noqa: E402

R = Roteiro("laurinha/ep42-segura-papai", "42_segura_papai", "luisinho")
CASA, OFI, COZ, SALA, CEU, PARQUE = ("plano_casa_frente", "plano_oficina", "plano_cozinha", "plano_sala", "plano_ceu",
                                     "plano_parque")
PA, MA = "papai", "mamae"
CHAO = 930
# o plano com o papai encolhe junto (clip_draft._padroniza: o adulto cabe no quadro → base ~0,8); medidas nessa base
COLO = 130                      # no colo do papai: os pés da criança nessa altura acima do chão…
LADO = 520                      # …e no BRAÇO dele, do lado da frente (nunca na frente do rosto)
AVIAO = 330                     # avião / me gira: segura com os braços esticados pra frente, na altura do peito


def dur(T):
    return [round(t1 - t0, 2) for t0, t1, _ in T]


def a(x, *acoes, turn=0.0, **kw):
    out = []
    for ac in acoes:
        do, t = ac[0], (ac[1] if len(ac) > 1 else 0.0)
        d = {"t": round(t, 2), "do": do, "dur": "resto"}
        if do == "dance":
            d["style"] = ac[2] if len(ac) > 2 else "festa"
        elif do == "fly":
            d = {"t": round(t, 2), "do": "fly", "to_x": float(ac[2]), "to_y": float(ac[3]), "dur": ac[4] if len(ac) > 4 else 1.0}
        elif isinstance(ac[-1], dict):
            d.update(ac[-1])
        elif len(ac) > 2:
            d["dur"] = ac[2]
        out.append(d)
    return {"x": x, "turn": turn, "acoes": out, **kw}


def pa(x, *acoes, **kw):
    kw.setdefault("expr", "joy")
    kw.setdefault("z", 3)
    return a(x, *acoes, **kw)


def g(x, *acoes, turn=0.0, **kw):
    return a(x, *acoes, turn=turn, y=1010, depth=0.85, **kw)


def BU(x=1300, y=580):
    return {"x": x, "y": y, "zoom": 1.32, "zoom_fim": 1.38}


def ks(*muda, fixo=None):
    """chaves do ator: `fixo` desde o começo; `muda` = (t, {canais}, ease)."""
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


def banda(d, cen=CASA):
    p = R.banda(cen, d, teclado=True, sax=LA, bateria=LU, cam={"x": 1350, "y": 600, "zoom": 1.0, "zoom_fim": 1.04})
    p["cantam"] = [LU]
    return p


# ── a brincadeira: o papai joga e pega ──
def joga(xp, tempos, quem=LU, lado=1, alt=620, voo=1.1, dd=3.0, depois=None, turn_p=None):
    """o papai em `xp` joga `quem` pro alto em cada t de `tempos` e pega de volta (o `pegar` fecha o abraço no instante
    em que ele cai no colo). `lado` 1 = a criança fica à direita do papai (na frente dele)."""
    acp, ack = [], []
    for t in tempos:
        t = round(max(0.0, t), 2)
        acp.append({"t": t, "do": "jogar_pro_alto", "dur": 0.9})
        acp.append({"t": round(t + 0.9, 2), "do": "pegar", "dur": "resto", "pega": round(voo - 0.7, 2)})
        ack.append({"t": t, "do": "jump", "dur": voo, "height": alt})
    fim = round(tempos[-1] + 0.2 + voo + 0.35, 2)
    if depois and fim < dd - 0.5:
        ack.append({"t": fim, "do": depois, "dur": "resto"})
    p = pa(xp, turn=turn_p if turn_p is not None else 0.25 * lado)
    p["acoes"] = acp
    k = {"x": xp + LADO * lado, "y": CHAO - COLO, "z": 5, "turn": -0.3 * lado, "acoes": ack, "expr": "joy"}
    return {PA: p, quem: k}


def no_colo(xp, *acoes_k, lado=1, acoes_p=(), quem=LU):
    """criança no colo do papai (parada), cada um com as suas ações."""
    return {PA: pa(xp, *acoes_p, turn=0.25 * lado),
            quem: a(xp + LADO * lado, *acoes_k, turn=-0.3 * lado, y=CHAO - COLO, z=5)}


def cai_do_ceu(xp, tp, quem=LU, lado=1, extra_k=()):
    """ele cai do alto (vem de fora do quadro) direto no colo, no instante `tp`."""
    p = pa(xp, ("pegar", 0.0, {"pega": round(tp, 2)}), turn=0.25 * lado)
    p["acoes"][0]["dur"] = "resto"
    k = a(xp + LADO * lado, *extra_k, turn=-0.3 * lado, y=-380, z=5,
          **ks((round(tp, 2), {"y": float(CHAO - COLO)}, "in"), (round(tp + 0.12, 2), {"squash": 0.8}, "out"),
               (round(tp + 0.35, 2), {"squash": 1.0}, "back")))
    return {PA: p, quem: k}


def nuvens(dd, sobe=True, xs=(350, 2150, 2250), ys=(300, 500, 1100)):
    """nuvens do céu passando pra BAIXO (quem sobe é ele)."""
    out = {}
    for i, (x, y) in enumerate(zip(xs, ys)):
        dy = 700 if sobe else 0
        out[f"nv{i}"] = obj("nuvem", x, y, 0.55 + 0.1 * (i % 2) - (0.2 if i == 2 else 0.0), dd, z=1 if i != 2 else 6,
                            fixo={"cara": 1.0 if i != 2 else 0.0}, lin={"y": (y - dy * 0.3, y + dy * 0.7)})
    return out


def ceu(dd, quem=(LU,), xs=(1300,), callout=None, fx=None):
    if len(xs) > 1:                                          # os dois bem separados (a Laurinha não cobre o Luisinho)
        xs = (min(xs) - 120, max(xs) + 120)
    """corte pro céu: ele(s) sobem passando pelas nuvens (até o céu!)."""
    at = {}
    for i, (q, x) in enumerate(zip(quem, xs)):
        at[q] = a(x, ("fly", 0.05 + 0.15 * i, x + 60, 980 - 40 * i, round(max(0.8, dd * 0.7), 2)), turn=0.1 - 0.2 * i,
                  y=1500 + 120 * i, z=4, expr="joy")
    return {"cenario": CEU, "camera": {"x": 1300, "y": 560, "zoom": 1.0, "zoom_fim": 1.08}, "fx": fx or ["estrelas"],
            "callout": callout or [], "objetos": nuvens(dd), "atores": at}


# ───────── intro: papai, me joga! ─────────
T = R.tempos("intro#1", [{"seg": 2.0}, {"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 2.4}, {"seg": 0.0}])
d = dur(T)
tz = em(T[1][0], T[1][2], "zum", default=round(d[1] * 0.6, 2))
tj = em(T[2][0], T[2][2], "joga", default=0.4)
R.partes["intro#1"] = [
    {"seg": 2.0, "cenario": CASA, "camera": {"x": 1300, "y": 560, "zoom": 1.0, "zoom_fim": 1.12},
     "titulo": "o quintal de casa num dia de sol: a bicicleta do papai encostada",
     "objetos": {"bic": obj("bicicleta", 2000, CHAO - 30, 0.45, d[0], z=1)}},
    {"linhas": 1, "cenario": CASA, "camera": busto(1300), "cantam": [LU],
     "callout": [call(0.2, "PAPAI, ME JOGA!", "verde"), call(round(tz, 2), "ZUM, ZUM!", "amarelo")],
     "atores": {LU: a(1300, ("wave", 0.0), ("zum", round(tz, 2)), turn=-0.2)}},
    {"linhas": 1, "cenario": CASA, "camera": corpo(1250), "cantam": [LU], "callout": [call(0.1, "PAPAI, ME JOGA!", "verde")],
     "atores": joga(1150, [max(0.1, tj - 0.1)], dd=d[2], depois="laugh")},
    {"linhas": 1, "cenario": CASA, "camera": BU(1300), "flash": True, "fx": ["estrelas"], "cantam": [LU],
     "callout": [call(0.1, "LAURINHA E LUISINHO!", "rosa")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("cheguei", 0.1), turn=-0.35)}},
    {**banda(d[4]), "titulo": "a banda no quintal"},
    {"seg": 0.0, "cenario": CASA, "camera": BU(1300), "titulo": "o papai, o herói da casa, faz o músculo — a Laurinha ri",
     "atores": {LA: a(850, ("bounce", 0.1), ("laugh", 1.4), turn=0.35), PA: pa(1700, ("musculo", 0.1), turn=-0.3)}},
]


# ───────── 1º verso: o papai herói — cada coisa da letra no seu lugar ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
tq = em(T[4][0], T[4][2], "queima", default=round(d[4] * 0.5, 2))
tl = em(T[5][0], T[5][2], "leão", "leao", default=round(d[5] * 0.5, 2))
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": CASA, "camera": busto(1300), "cantam": [LU], "fx": ["estrelas"],
     "callout": [call(0.1, "PAPAI É O MEU HERÓI!", "verde")],
     "atores": {PA: pa(1300, ("musculo", 0.0), turn=0.1)}},
    {"linhas": 1, "cenario": CASA, "camera": corpo(1350), "cantam": [LU], "callout": [call(0.1, "ME JOGA LÁ PRO ALTO!", "azul")],
     "atores": joga(1500, [0.05], lado=-1, alt=540, voo=0.95, dd=d[1])},
    {"linhas": 1, "cenario": OFI, "camera": {"x": 1300, "y": 600, "zoom": 1.15, "zoom_fim": 1.22}, "cantam": [LU],
     "callout": [call(0.1, "CONSERTA A BICICLETA!", "laranja")],
     "objetos": {"bic": obj("bicicleta", 1550, CHAO + 10, 0.75, d[2], z=2, lin={"giro": (0.0, 2.0)})},
     "atores": {PA: pa(1150, ("segurar", 0.0, {"item": "chave_inglesa"}), ("bacana", round(d[2] * 0.55, 2)),
                       turn=0.35)}},
    {"linhas": 1, "cenario": CASA, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.1, "E DANÇA IGUAL UM SAPO!", "verde")],
     "atores": {PA: pa(950, ("dance", 0.0, "sapinho"), turn=0.3), LU: a(1750, ("laugh", 0.3), turn=-0.3)}},
    {"linhas": 1, "cenario": COZ, "camera": {"x": 1300, "y": 600, "zoom": 1.15, "zoom_fim": 1.22}, "cantam": [LU],
     "callout": [call(0.1, "FAZ PIPOCA…", "amarelo"), call(round(tq, 2), "E QUEIMA TUDO!", "vermelho")],
     "objetos": {"pan": obj("panelao", 1600, CHAO + 10, 0.6, d[4], z=2, fixo={"cheio": 1.0, "queimada": 0.0},
                            lin={"chama": (0.0, 3.0), "fumaca": (0.0, 1.6), "treme": (0.0, 2.0)},
                            pts={"queimada": [(round(tq, 2), 0.0), (round(tq + 0.15, 2), 1.0)]})},
     "tremor": [round(tq, 2)],
     "atores": {PA: pa(950, ("look_around", 0.0), ("shock_reaction", round(tq + 0.1, 2)), turn=0.35, expr="neutral",
                       **ks((round(tq + 0.05, 2), {**expression("shock"), "mouth": "D"}, "step")))}},
    {"linhas": 1, "cenario": SALA, "camera": {"x": 1300, "y": 600, "zoom": 1.05, "zoom_fim": 1.12}, "cantam": [LU],
     "callout": [call(0.1, "RONCA…", "roxo"), call(round(tl, 2), "IGUAL UM LEÃO!", "laranja")],
     "objetos": {"sofa": obj("sofa", 1300, CHAO + 20, 0.55, d[5], z=1),
                 "zz": obj("zzz", 1480, CHAO - 520, 0.7, d[5], z=6, lin={"fase": (0.0, round(d[5] * 0.8, 2))})},
     "atores": {PA: pa(1300, ("dormir", 0.0, {"sentado": 1, "lado": 1}), y=CHAO - 95, z=3, depth=0.7,
                       **ks((round(tl, 2), {"juba": 1.0}, "step"), fixo={"juba": 0.0}))}},
    {"linhas": 1, "cenario": SALA, "camera": BU(1300), "cantam": [LU], "fx": ["coracoes"],
     "callout": [call(0.1, "MAS QUANDO ELE ME ABRAÇA…", "rosa")],
     "objetos": {"sofa": obj("sofa", 1900, CHAO + 20, 0.55, d[6], z=1)},
     "atores": no_colo(1150, ("abraco", 0.1), acoes_p=(("abraco", 0.0),))},
    {"linhas": 1, "cenario": SALA, "camera": cab(1300), "cantam": [LU], "fx": ["coracoes"],
     "callout": [call(0.1, "É O MELHOR, CAMPEÃO!", "amarelo")],
     "atores": {LU: a(1300, ("bacana", 0.05))}},
]


# ───────── refrão: segura, papai! lá vou eu! / me joga pro alto, até o céu! / zum, zum! me pegou! valeu! ─────────
REF = {
    1: dict(cen=CASA, xp=1150, festa="danca_raios_amarelo", vez=LA),
    2: dict(cen=PARQUE, xp=1400, festa="danca_raios_rosa", vez=LA),
    3: dict(cen=CASA, xp=1550, festa=None, vez=LA),
}


def refrao(n):
    cfg = REF[n]
    nl = 8 if n < 3 else 4
    T = R.tempos(f"refrao#{n}", [{"linhas": 1}] * nl)
    cen, xp, out = cfg["cen"], cfg["xp"], []
    for i, (t0, t1, versos) in enumerate(T):
        dd = round(t1 - t0, 2)
        tv = em(t0, versos, "vou", default=round(dd * 0.45, 2))
        tz = em(t0, versos, "zum", default=0.2)
        tpg = em(t0, versos, "pegou", default=round(dd * 0.45, 2))
        seg = call(0.05, "SEGURA, PAPAI!", "verde")
        lav = call(round(tv, 2), "LÁ VOU EU!", "amarelo")
        if n == 3 and i == 4:                       # cauda instrumental: a festa no quintal, os três juntos
            out.append({"seg": 0.0, "cenario": CASA, "camera": {"x": 1300, "y": 600, "zoom": 1.0, "zoom_fim": 1.08},
                        "fx": ["coracoes", "estrelas"], "titulo": "a festa no quintal: o papai dança o sapinho com os dois",
                        "objetos": {"bic": obj("bicicleta", 2250, CHAO - 30, 0.4, dd, z=0)},
                        "atores": {LA: a(600, ("dance", 0.0, "pulinho"), turn=0.3),
                                   PA: pa(1300, ("dance", 0.1, "sapinho")),
                                   LU: a(2000, ("dance", 0.2, "pulinho"), turn=-0.3)}})
            continue
        k = i % 4
        if k == 0 and (i >= 4 or n == 3):           # tela dividida: o papai joga aqui embaixo | e ele já lá no céu
            pc = ceu(dd, quem=(LU,), xs=(1300,))
            out.append({**R.dividida({"cenario": cen, "camera": {"x": xp + 50, "y": 520, "zoom": 1.1, "zoom_fim": 1.18},
                                      "atores": joga(xp, [max(0.1, tv - 0.25)], lado=1, dd=dd, depois="laugh")},
                                     {k_: v for k_, v in pc.items() if k_ not in ("callout", "fx")},
                                     linhas=1, layout="diagonal", callout=[seg, lav]), "cantam": [LU]})
        elif k == 0:                                # o papai joga o Luisinho (no quintal / no parque)
            out.append({"linhas": 1, "cenario": cen, "camera": corpo(xp + 100), "cantam": [LU], "callout": [seg, lav],
                        "atores": joga(xp, [max(0.1, tv - 0.25)], lado=1 if i == 0 else -1, dd=dd, depois="zum")})
        elif k == 1:                                # até o céu! (na 2ª vez a Laurinha voa junto)
            junto = i >= 4 or n == 3
            out.append({"linhas": 1, **ceu(dd, quem=(LU, LA) if junto else (LU,), xs=(1000, 1650) if junto else (1300,),
                                           callout=[call(0.1, "ME JOGA PRO ALTO…", "azul"),
                                                    call(round(dd * 0.5, 2), "ATÉ O CÉU!", "amarelo")]),
                        "cantam": [LU]})
        elif k == 2:
            if i == 2:                              # a vez da Laurinha!
                out.append({"linhas": 1, "cenario": cen, "camera": corpo(xp + 150), "cantam": [LU],
                            "callout": [seg, call(round(tv, 2), "A VEZ DA LAURINHA!", "rosa")],
                            "atores": joga(xp + 300, [max(0.1, tv - 0.25)], quem=cfg["vez"], lado=-1, dd=dd, depois="fofinho")})
            else:                                   # o passo do refrão: braços pra cima e pulinho, no fundo de dança
                out.append({"linhas": 1, "cenario": cfg["festa"] or "danca_raios_verde", "camera": GCAM, "cantam": [LU],
                            "fx": ["estrelas"], "callout": [seg, lav],
                            "atores": {PA: g(620, ("dance", 0.0, "pulinho"), turn=0.2, expr="joy"),
                                       LU: g(1300, ("dance", 0.1, "pulinho"), turn=-0.2)}})
        else:                                       # zum, zum! me pegou! — ele cai do céu direto no colo
            fx = ["coracoes"] if i == 7 or n == 3 else ["estrelas"]
            at = cai_do_ceu(xp - 100 if i == 3 else xp + 150, max(0.5, tpg), lado=1 if i == 3 else -1,
                            extra_k=(("abraco", round(tpg + 0.5, 2)),) if i == 7 or n == 3 else
                            (("laugh" if n == 2 else "bacana", round(tpg + 0.5, 2)),))
            if n == 2 and i == 3:                   # no parque: depois de pegar, cosquinha!
                at[PA]["acoes"].append({"t": round(tpg + 0.6, 2), "do": "cosquinha", "dur": "resto"})
            out.append({"linhas": 1, "cenario": cen, "camera": corpo(xp + 50), "cantam": [LU], "fx": fx,
                        "callout": [call(round(tz, 2), "ZUM, ZUM!", "amarelo"), call(round(tpg, 2), "ME PEGOU! VALEU!", "verde")],
                        "atores": at})
    return out


R.partes["refrao#1"] = refrao(1)


# ───────── bordão + intervalo 1 ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 2.0}, {"seg": 1.9}, {"seg": 0.0}])
d = dur(T)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": CASA, "camera": BU(1300), "cantam": [LU], "callout": [call(0.2, "ZUM, ZUM! QUE MASSA!", "laranja")],
     "atores": {LA: a(880, ("zum", 0.1), turn=0.35), LU: a(1720, ("bacana", 0.3), turn=-0.35)}},
    R.dividida({"cenario": CASA, "camera": {"x": 1000, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LA: a(1000, ("wave", 0.1), turn=0.2)}},
               {"cenario": CASA, "camera": {"x": 1650, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LU: a(1650, ("wave", 0.2), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.1, "LAURINHA E LUISINHO!", "rosa")]),
    {**banda(d[2]), "titulo": "a banda no quintal"},
    {"seg": d[3], "cenario": CASA, "camera": corpo(1300), "titulo": "o papai dança igual um sapo (sozinho, todo feliz)",
     "objetos": {"bic": obj("bicicleta", 450, CHAO - 30, 0.45, d[3], z=0)},
     "atores": {PA: pa(1400, ("dance", 0.0, "sapinho"), turn=-0.1)}},
    {"seg": 0.0, "cenario": CASA, "camera": corpo(1500), "titulo": "e joga a Laurinha pro alto — a vez dela",
     "atores": joga(1700, [0.1], quem=LA, lado=-1, alt=520, voo=1.0, dd=d[4])},
]


# ───────── ponte: os comandos — músculo, avião, me gira, abraço ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4)
d = dur(T)
XG = 1650                       # o "me gira" acontece do outro lado da sala (o avião foi à esquerda)
NG = int((d[2] - 0.2) / 0.32)   # me gira: o papai vira de um lado pro outro e o Luisinho passa pela frente dele
gira = [(round(0.15 + 0.32 * j, 2), {"turn": -0.6 if j % 2 == 0 else 0.6}, "inout") for j in range(NG)]
giro_k = [(round(0.15 + 0.32 * j, 2), {"x": XG + (-1.0 if j % 2 == 0 else 1.0) * (LADO + 40), "turn": 0.5 if j % 2 == 0 else -0.5},
           "inout") for j in range(NG)]
BRACOS_FRENTE = {"hand_n_x": 120, "hand_n_y": -70, "hand_n_bend": 0.3, "paw_n": 3, "hand_f_x": 200, "hand_f_y": -70,
                 "hand_f_bend": -0.3, "paw_f": 3, "head_tilt": 0.05, "mouth": "D"}
R.partes["ponte#1"] = [
    R.dividida({"cenario": SALA, "camera": {"x": 1000, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LU: a(1000, ("musculo", 0.0), turn=0.2)}},
               {"cenario": SALA, "camera": {"x": 1650, "y": 520, "zoom": 1.3, "zoom_fim": 1.38},
                "atores": {PA: pa(1650, ("musculo", 0.15), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.1, "FAZ O MÚSCULO!", "laranja")]),
    {"linhas": 1, "cenario": SALA, "camera": {"x": 1050, "y": 480, "zoom": 1.0, "zoom_fim": 1.08}, "cantam": [LU],
     "callout": [call(0.1, "FAZ O AVIÃO!", "azul")],
     "atores": {PA: pa(850, turn=0.3, **ks(fixo=BRACOS_FRENTE)),
                LU: a(850 + LADO + 40, ("aviao", 0.0), y=CHAO - AVIAO, z=5, turn=0.2, expr="joy")}},
    {"linhas": 1, "cenario": SALA, "camera": {"x": XG, "y": 480, "zoom": 1.0, "zoom_fim": 1.1}, "cantam": [LU], "fx": ["estrelas"],
     "callout": [call(0.1, "ME GIRA, PAPAI…", "rosa")],
     "atores": {PA: pa(XG, turn=0.6, **ks(*gira, fixo=BRACOS_FRENTE)),
                LU: a(XG + LADO + 40, ("aviao", 0.0), y=CHAO - AVIAO, z=5, expr="joy", turn=-0.5, **ks(*giro_k))}},
    {"linhas": 1, "cenario": SALA, "camera": BU(1250), "cantam": [LU], "fx": ["coracoes"],
     "callout": [call(0.1, "E UM ABRAÇO BEM GRANDÃO!", "vermelho")],
     "atores": no_colo(1150, ("abraco", 0.1), acoes_p=(("abraco", 0.0),))},
]


# ───────── 2º verso: a VIRADA — no parque, domingo, ele tenta jogar o papai pro alto ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
tcai = em(T[3][0], T[3][2], "caí", "cai", default=round(d[3] * 0.25, 2))
tpg = em(T[5][0], T[5][2], "pegou", default=round(d[5] * 0.35, 2))
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": PARQUE, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.1, "DOMINGO EU QUIS SER HERÓI!", "azul")],
     "atores": {LU: a(1300, ("pensar", 0.0), ("musculo", round(d[0] * 0.4, 2)))}},
    {"linhas": 1, "cenario": PARQUE, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.1, "JOGUEI PAPAI PRO ALTO…", "verde")],
     "atores": {PA: pa(1500, ("look_around", 0.2), turn=-0.2), LU: a(1150, ("forca", 0.3), z=5, turn=0.3)}},
    {"linhas": 1, "cenario": PARQUE, "camera": cab(1250), "cantam": [LU], "callout": [call(0.1, "MAS ELE É TÃO PESADO!", "roxo")],
     "atores": {LU: a(1250, ("forca", 0.0), turn=0.2)}},
    {"linhas": 1, "cenario": PARQUE, "camera": corpo(1350), "cantam": [LU], "tremor": [round(tcai + 0.5, 2)],
     "callout": [call(round(tcai, 2), "CAÍ QUE NEM UM SAPO!", "laranja")],
     "atores": {PA: pa(1700, ("take", round(tcai + 0.6, 2)), turn=-0.2),
                LU: a(1300, ("forca", 0.0, {"cai": 1, "dur": round(tcai + 0.95, 2)}), z=5,
                      turn=0.3)}},
    {"linhas": 1, "cenario": PARQUE, "camera": busto(1300), "cantam": [LU], "callout": [call(0.1, "O PAPAI RIU DE TUDO!", "amarelo")],
     "atores": {PA: pa(1300, ("laugh", 0.0), turn=0.1)}},
    {"linhas": 1, "cenario": PARQUE, "camera": corpo(1300), "cantam": [LU], "callout": [call(0.1, "ME PEGOU LÁ DO CHÃO!", "verde")],
     "atores": {PA: pa(1150, ("pegar", 0.0, {"pega": round(max(0.6, tpg + 0.3), 2)}), turn=0.25),
                LU: a(1150 + LADO, ("sit", 0.0), ("laugh", round(tpg + 0.6, 2)), z=5, turn=-0.3,
                      **ks((round(max(0.6, tpg + 0.3), 2), {"y": float(CHAO - COLO)}, "out")))}},
    R.dividida({"cenario": PARQUE, "camera": {"x": 1650, "y": 520, "zoom": 1.3, "zoom_fim": 1.38},
                "atores": {PA: pa(1650, ("point", 0.0), turn=-0.25)}},
               {"cenario": PARQUE, "camera": {"x": 1000, "y": 560, "zoom": 1.5, "zoom_fim": 1.58},
                "atores": {LU: a(1000, ("musculo", 0.4), turn=0.25)}},
               linhas=1, layout="diagonal", callout=[call(0.1, "E DISSE: “VOCÊ É FORTE…”", "azul")]),
    {"linhas": 1, "cenario": PARQUE, "camera": busto(1300), "cantam": [LU], "fx": ["estrelas"],
     "callout": [call(0.1, "MAS O HERÓI SOU EU, CAMPEÃO!", "laranja")],
     "atores": {PA: pa(1300, ("musculo", 0.0), turn=0.1)}},
]
R.partes["refrao#2"] = refrao(2)


# ───────── intervalo 2 (instrumental): mais brincadeira no parque ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
dd2 = [round(D2 * f_, 2) for f_ in (0.18, 0.22, 0.2, 0.2)]
dd2.append(round(D2 - sum(dd2), 2))
R.partes["intervalo#2"] = [
    {**banda(dd2[0], PARQUE), "titulo": "a banda no parque"},
    {"seg": dd2[1], "cenario": PARQUE, "camera": corpo(1200), "titulo": "o papai joga a Laurinha — duas vezes!",
     "atores": joga(1000, [0.15, 1.6], quem=LA, lado=1, alt=520, voo=1.0, dd=dd2[1], depois="zum")},
    {"seg": dd2[2], **ceu(dd2[2], quem=(LA, LU), xs=(950, 1650)), "titulo": "lá em cima, os dois voam juntinhos entre as nuvens"},
    {"seg": dd2[3], **R.dividida({"cenario": PARQUE, "camera": {"x": 1000, "y": 540, "zoom": 1.2, "zoom_fim": 1.28},
                                  "atores": {PA: pa(1000, ("dance", 0.0, "sapinho"), turn=0.2)}},
                                 {"cenario": PARQUE, "camera": {"x": 1700, "y": 580, "zoom": 1.4, "zoom_fim": 1.48},
                                  "atores": {LU: a(1700, ("dance", 0.25, "sapinho"), ("ofegante", round(dd2[3] * 0.62, 2)),
                                                            turn=-0.2)}}, layout="diagonal"),
     "titulo": "o sapinho do papai — o Luisinho imita"},
    {"seg": 0.0, "cenario": PARQUE, "camera": corpo(1400), "titulo": "e lá vai o Luisinho de novo",
     "atores": joga(1600, [0.2], lado=-1, dd=dd2[4], depois="beijo")},
]
R.partes["refrao#3"] = refrao(3)


# ───────── final: convite + tchau ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": CASA, "camera": BU(1300), "cantam": [LU], "callout": [call(0.2, "SEU PAPAI TE JOGA PRO ALTO?", "verde")],
     "atores": {LU: a(880, ("apontar_camera", 0.1), turn=0.3), PA: pa(1720, ("sorriso", 0.3), turn=-0.3)}},
    {"linhas": 1, "cenario": "danca_raios_verde", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"],
     "cantam": [LU],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {PA: g(640, ("bacana", 0.2), turn=0.2, expr="joy")}},
    R.dividida({"cenario": CASA, "camera": {"x": 1000, "y": 520, "zoom": 1.3, "zoom_fim": 1.38},
                "atores": {PA: pa(1000, ("wave", 0.1), turn=0.2)}},
               {"cenario": COZ, "camera": {"x": 1650, "y": 520, "zoom": 1.3, "zoom_fim": 1.38},
                "atores": {MA: a(1650, ("wave", 0.3), turn=-0.2, expr="joy")}},
               linhas=1, layout="diagonal", callout=[call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")]),
    {"linhas": 1, "cenario": "danca_raios_vermelho", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [LU],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {LA: g(560, ("point", 0.2), ("zum", max(0.6, round(d[3] - 1.4, 2))), turn=0.2) | {"depth": 1.0}}},
]
(f0, f1, _), = R.tempos("final#2", [{"linhas": 1}])
dfim = round(f1 - f0, 2)
R.partes["final#2"] = [
    {"linhas": 1, "seg": round(min(3.2, dfim - 1.0), 2), "cenario": CASA, "camera": corpo(1300), "fx": ["notas"], "cantam": [LU],
     "callout": [call(0.1, "SEGURA, PAPAI!", "verde"), call(1.7, "TCHAU!", "amarelo")],
     "atores": joga(1200, [0.1], dd=3.2, depois="wave")},
    {"seg": 0.0, "cenario": CASA, "camera": cab(1300), "flash": True, "cantam": [LU],
     "callout": [call(0.2, "ZUM, ZUM!", "amarelo")], "titulo": "o último zum do Luisinho",
     "atores": {LU: a(1300, ("zum", 0.1), ("sorriso", 1.0))}},
]


# ── vida no cenário: uma nuvem no céu do quintal e do parque (07/12: só o que é desta história) ──
def _ambiente(sb, dd, j):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    if cen in (CASA, PARQUE) and not any(k.startswith("nv") for k in ob):
        x0 = (300, 1700, 900, 2100)[j % 4]
        x1 = (x0 + 1100) % 2400 + 100
        ob["nv0"] = obj("nuvem", x0, 240, 0.3, dd, z=0, fixo={"cara": 1.0}, lin={"x": (x0, x0 + 260)})
        ob["nv1"] = obj("nuvem", x1, 330, 0.24, dd, z=0, lin={"x": (x1, x1 + 180)})
    if not ob:
        sb.pop("objetos", None)


for chave, planos in R.partes.items():
    k_info = chave if chave in R.info else f"{chave}#1"
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(k_info, planos))):
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), j)

R.salvar("Roteiro de 42 'Segura, Papai!' (take 'Segura, Papai!', 2:56, Style batida nova, nota 4,8; letra na receita dos "
         "Fofolucos): o PAPAI (personagem novo, aprovado 11/12) joga o Luisinho pro alto e pega no colo (ações novas "
         "`jogar_pro_alto` e `pegar`); 1º verso = o papai herói: conserta a bicicleta (item novo `chave_inglesa`), dança o "
         "sapinho, queima a pipoca (panelão, canal novo `queimada`), ronca igual um leão (juba) e abraça; refrão com corte "
         "pro céu; ponte com `musculo`, `aviao`, me gira e abraço; 2º verso no parque: o Luisinho tenta jogar o papai "
         "(ação nova `forca`) e cai que nem sapo. Gerado por scripts/roteiros/ep42_segura_papai.py.")

"""Roteiro verso a verso do canal FOFOLUCOS — 17 "Monstrinho Não Quer Dormir!" (take inteiro, 2:32, 136 BPM, Fá maior,
batida nova de suingueira, nota 4,9; NÃO é "Dança": alterna com a 16) →
canais/fofolucos/musicas/17_monstrinho_nao_quer_dormir/roteiro.json.

HORA DE DORMIR NO QUARTO DO ZUZU (cenário novo `mon_quarto_zuzu`: parede lilás de bolinhas, janela com a lua, pôster de
estrela, prateleira de bloquinhos, tapete redondo). O quarto é SEMPRE o mesmo: a CAMA (`cama`, canal novo `pula`: o colchão
afunda quando ele pula) fica em x 1850 com o cobertor na frente (`lencol`) e o ABAJUR (prop novo `abajur`, `liga`) do lado
direito, em x 2330 — o passe `_ambiente` põe os dois em todo plano do quarto em que a câmera alcança. Quem está NA cama fica
atrás do cobertor (z 3); quem está no chão fica na frente (z 6).
O Zuzu veste o PIJAMA (canal novo `pijama`: azul-céu de listras), escova os dentinhos no banheiro da Vila e, na cama, pede
tudo: copo d'água (item novo `copo_agua`), o URSINHO (`ursinho`), a luz acesa, só mais um pouquinho e mais uma HISTORINHA
(`livrinho`). A LUA de carinha (`lua`, sem raios) sobe no céu da noite (`mon_noite_lua`: a noite da Vila sem a lua pintada,
para não ficarem duas) e fica de olho; no fim fecha os olhinhos.
Ponte = comandos de ninar (bocejar — ação nova —, espreguiçar, deitar de ladinho… e pular de um salto!).
2º verso = a VIRADA: a turma vem ajudar, canta baixinho, conta carneirinho (o `carneirinho` pulando a `cerquinha` na tela
dividida: o que eles imaginam) — e quem DORME NO CHÃO é a turma (ação nova `dormir`, `sentado`, + o "Zzz", prop novo `zzz`);
o Zuzu acha graça, cobre todo mundo com o cobertor, boceja e dorme juntinho.
Continuidade (07/12: a história anda, nada de outros vídeos): refrão 1 = o Zuzu sozinho pulando na cama · refrão 2 = o
SONHO (a turma e os carneirinhos pulando no céu de noite) · intervalo 2 = ele acorda no meio da noite e pula na cama; a turma
acorda · refrão 3 = todo mundo pulando no quarto · fim = todos dormem de verdade e a lua fecha os olhinhos: boa noite.
Bíblia: canais/fofolucos/BIBLIA_VISUAL.md — closes do Zuzu em BUSTO (o chifre alto corta a boca no CABEÇA); ~650 de x entre
vizinhos no corpo todo; nunca monstrinho na frente de fundo da mesma cor; nunca "monstro". Objetos animados: 1,8–3,0/plano.
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/fo17_monstrinho_nao_quer_dormir.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import GCAM, Roteiro, busto, call, corpo  # noqa: E402

R = Roteiro("fofolucos/ep17-monstrinho-nao-quer-dormir", "17_monstrinho_nao_quer_dormir", "zuzu")
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
QZ, NL, BAN = "mon_quarto_zuzu", "mon_noite_lua", "mon_banheiro"
CAMA_X, ABAJ_X = 1850, 2330      # o quarto do Zuzu é sempre o mesmo
BEAT = 60.0 / 136.0
PULA = "pulinho"


def dur(T):
    return [round(t1 - t0, 2) for t0, t1, _ in T]


def A(do, t=0.0, dur_="resto", **kw):
    d = {"t": round(t, 2), "do": do, "dur": dur_}
    if do == "jump":
        d = {"t": round(t, 2), "do": "jump", "dur": 0.8, "height": kw.pop("height", 140)}
    d.update(kw)
    return d


def ator(x, *acoes, turn=0.0, pij=False, keys=None, z=6, **kw):
    """ator no chão (z 6: na frente do cobertor da cama); `pij` = de pijama; `keys` = (t, canal, valor) em degrau."""
    out = {"x": x, "turn": turn, "z": z, "acoes": list(acoes), **kw}
    ks = [{"t": 0.0, "pose": {"pijama": 1.0}, "ease": "step"}] if pij else []
    ks += [{"t": round(t, 2), "pose": {c: v}, "ease": "step"} for t, c, v in (keys or ())]
    if ks:
        out["keys"] = sorted(ks, key=lambda k: k["t"])
    return out


def na_cama(*acoes, x=CAMA_X, pij=True, **kw):
    """na cama do Zuzu: entre a cabeceira (z 1) e o cobertor (z 5)."""
    return ator(x, *acoes, pij=pij, y=930, depth=0.8, z=3, **kw)


def g(x, *acoes, **kw):          # fundos gráficos: chão mais baixo, maiores
    return ator(x, *acoes, y=1010, depth=0.85, **kw)


def dan(style, t=0.0):
    return A("dance", t, style=style)


def saltos(d, t0=0.0, h=150):
    """pula, pula na caminha: um salto a cada dois tempos."""
    ts, t = [], t0
    while t + 0.8 <= d:
        ts.append(round(t, 2))
        t += 2 * BEAT
    return ts, [A("jump", t, height=h) for t in ts]


def obj(id_, x, y, depth, d, z=1, fixo=None, lin=None, pts=None, degrau=None, linear=None):
    """objeto com keys: `fixo` desde o começo; `lin` = canal que anda reto até o fim; `pts` = (t, valor) suaves;
    `degrau` = (t, canal, valor) de uma vez; `linear` = (t, canal, valor) em linha reta."""
    d = max(0.6, d)
    ks = [{"t": 0.0, "pose": dict(fixo or {}), "ease": "step"}]
    for c, (v0, v1) in (lin or {}).items():
        ks[0]["pose"][c] = float(v0)
        ks.append({"t": round(d - 0.06, 2), "pose": {c: float(v1)}, "ease": "linear"})
    for c, vs in (pts or {}).items():
        ks += [{"t": round(t, 2), "pose": {c: float(v)}, "ease": "out"} for t, v in vs if 0 < t < d]
    for t, c, v in (degrau or ()):
        if 0 <= t < d:
            ks.append({"t": round(t, 2), "pose": {c: float(v)}, "ease": "step"})
    for t, c, v in (linear or ()):
        if 0 <= t < d:
            ks.append({"t": round(t, 2), "pose": {c: float(v)}, "ease": "linear"})
    return {"id": id_, "x": x, "y": y, "z": z, "depth": depth, "keys": sorted(ks, key=lambda k: k["t"])}


def quieto(id_, x, y, depth, z=1, **pose):
    o = {"id": id_, "x": x, "y": y, "z": z, "depth": depth}
    if pose:
        o["pose"] = {k: float(v) for k, v in pose.items()}
    return o


def pelucia(d, pulos=(), reage=None, key=""):
    """o ursinho do Zuzu sentadinho no lado esquerdo da cama: quica quando o colchão afunda."""
    pts = [(t + 0.18, 0.6) for t in pulos] + [(t + 0.42, 0.0) for t in pulos]
    if reage is not None:
        pts += [(reage + 0.1, 0.25), (reage + 0.35, 0.0)]
    return {f"ur{key}": obj("pelucia", CAMA_X - 190, 840, 0.8, d, z=4, fixo={"pulo": 0.0}, pts={"pulo": sorted(pts)})}


def cama(d, pulos=None, reage=None, balanca=None, urso=False, key=""):
    """a cama + o cobertor. `pulos` = instantes dos saltos (o colchão afunda na saída e na volta, o cobertor amarrota);
    `reage` = t em que quem está na cama se mexe (o colchão e o cobertor mexem um pouquinho); `balanca` = t0 de quem dança
    em cima da cama (o colchão afunda em cada tempo); `urso` = o ursinho solto na cama, quicando; nada = parados."""
    u = pelucia(d, pulos or (), reage, key) if urso else {}
    if balanca is not None:
        ts = [balanca + i * BEAT for i in range(int((d - balanca) / BEAT))]
        return {f"cm{key}": obj("cama", CAMA_X, 930, 0.8, d, z=1, fixo={"pula": 0.0},
                                pts={"pula": [(t, 0.3) for t in ts] + [(t + BEAT / 2, 0.0) for t in ts]}),
                f"lc{key}": obj("lencol", CAMA_X, 935, 0.76, d, z=5, fixo={"arrumado": 1.0},
                                pts={"arrumado": [(t, 0.75) for t in ts[::2]] + [(t + BEAT, 1.0) for t in ts[::2]]})}
    if pulos:
        pc, pl = [], []
        for t in pulos:
            pc += [(t + 0.05, 0.6), (t + 0.3, -0.1), (t + 0.76, 1.0), (t + 0.86, 0.0)]
            pl += [(t + 0.05, 0.55), (t + 0.4, 0.85), (t + 0.76, 0.35), (t + 0.86, 0.9)]
        return {f"cm{key}": obj("cama", CAMA_X, 930, 0.8, d, z=1, fixo={"pula": 0.0}, pts={"pula": pc}),
                f"lc{key}": obj("lencol", CAMA_X, 935, 0.76, d, z=5, fixo={"arrumado": 1.0}, pts={"arrumado": pl}), **u}
    if reage is not None:
        return {f"cm{key}": obj("cama", CAMA_X, 930, 0.8, d, z=1, fixo={"pula": 0.0},
                                pts={"pula": [(reage, 0.25), (reage + 0.35, 0.0)]}),
                f"lc{key}": obj("lencol", CAMA_X, 935, 0.76, d, z=5, fixo={"arrumado": 1.0},
                                pts={"arrumado": [(reage, 0.7), (reage + 0.5, 1.0)]}), **u}
    return {f"cm{key}": quieto("cama", CAMA_X, 930, 0.8, z=1), f"lc{key}": quieto("lencol", CAMA_X, 935, 0.76, z=5)}


def abajur(d, liga=1.0, muda=None, key=""):
    """o abajur do Zuzu (sempre ao lado direito da cama); `muda` = [(t, liga)]."""
    if muda:
        return {f"ab{key}": obj("abajur", ABAJ_X, 935, 0.72, d, z=2, fixo={"liga": liga}, degrau=[(t, "liga", v) for t, v in muda])}
    return {f"ab{key}": quieto("abajur", ABAJ_X, 935, 0.72, z=2, liga=liga)}


def cobertor(x, d=None, abre=None, key="cb"):
    """cobertor no chão, na frente de quem dorme sentadinho (z 3); `abre` = t em que o Zuzu estica o cobertor."""
    if abre is not None:
        return {key: obj("lencol", x, 985, 0.9, d, z=5, fixo={"arrumado": 0.0}, pts={"arrumado": [(abre, 1.0)]})}
    return {key: quieto("lencol", x, 985, 0.9, z=5)}


def zzz(d, x, y, depth=0.8, lado=1.0, key="z"):
    return {key: obj("zzz", x, y, depth, d, z=8, fixo={"lado": lado}, lin={"fase": (0.0, round(d / 1.7, 2))})}


def lua(d, x, y, depth, lid=(0.0, 0.0), sobe=None, fala=None, key="lu"):
    """a lua de carinha (sem raios): `lid` (início, fim); `sobe` = (y0, y1); `fala` = [(t, boca)]. Centro = y − 632·depth."""
    lin = {"lid": lid} if lid[0] != lid[1] else {}
    if sobe:
        lin["y"] = sobe
    pis = [] if (lid[0] != lid[1]) else [(round(d * 0.5, 2), "lid", 1.0), (round(d * 0.5 + 0.12, 2), "lid", lid[0])]   # pisca
    return {key: obj("lua", x, sobe[0] if sobe else y, depth, d, z=0, fixo={"lid": lid[0], "brilho": 0.0}, lin=lin or None,
                     pts={"boca": fala} if fala else None, degrau=pis)}


def carneiro(d, x0, x1, xf=None, y=930, depth=0.5, key="cn", z=5):
    """carneirinho que corre de x0 a x1 e PULA (arco) quando passa por xf (a cerquinha) — por cima dela."""
    xf = (x0 + x1) / 2 if xf is None else xf
    tf = d * (xf - x0) / (x1 - x0)
    return {key: obj("carneirinho", x0, y, depth, d, z=z, fixo={"lado": 1.0 if x1 > x0 else -1.0, "pulo": 0.0, "altura": 1.4},
                     lin={"x": (x0, x1)},
                     linear=[(max(0.0, tf - 0.32), "pulo", 0.0), (tf, "pulo", 0.5), (tf + 0.32, "pulo", 1.0)],
                     degrau=[(tf + 0.34, "pulo", 0.0)])}


def cerca(x, y=930, depth=0.6, key="ce"):
    return {key: quieto("cerquinha", x, y, depth, z=3)}


def em(t0, versos, *alvos, default=0.4):
    return R.tp(t0, versos, *alvos, default=default)


# ───────── abertura: hora de dormir? não quero, não! ─────────
T = R.tempos("intro#1", [{"linhas": 1}, {"linhas": 1}, {"linhas": 1}, {"seg": 2.6}, {"seg": 0.0}])
d = dur(T)
tr0 = em(T[0][0], T[0][2], "rawr", default=round(d[0] * 0.7, 2))
ts4, sal4 = saltos(d[3], 0.1)
R.partes["intro#1"] = [
    R.dividida({"cenario": NL, "camera": {"x": 1300, "y": 420, "zoom": 1.5, "zoom_fim": 1.6}, "cantam": [ZU],
                "objetos": lua(d[0], 1300, 760, 0.55, lid=(1.0, 0.0), fala=[(0.4, 0.8), (0.9, 0.1), (1.4, 0.7), (1.9, 0.0)])},
               {"cenario": QZ, "camera": {"x": 1250, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "atores": {ZU: ator(1250, A("look_around", 0.2), A("rawr", tr0, 0.9), turn=-0.2)}},
               linhas=1, layout="diagonal",
               callout=[call(0.2, "HORA DE DORMIR?", "azul"), call(tr0, "RAWR!", "vermelho")]),
    {"linhas": 1, "cenario": QZ, "camera": busto(1700), "cantam": [ZU],
     "callout": [call(0.1, "NÃO QUERO, NÃO!", "laranja")],
     "objetos": cama(d[1], reage=round(d[1] * 0.55, 2), urso=True),
     "atores": {ZU: na_cama(A("careta", 0.05), A("lingua", round(d[1] * 0.55, 2)), pij=False, x=1900, turn=0.15)}},
    {"linhas": 1, "cenario": "mon_xadrez_verde", "camera": GCAM, "flash": True, "cantam": [ZU],
     "callout": [call(0.1, "FOFOLUCOS! RAWR!", "roxo")],
     "atores": {ZU: g(330, A("rawr", 0.3), turn=0.2), MI: g(770, A("rawr", 0.38)), TE: g(1210, A("rawr", 0.46)),
                BI: g(1650, A("rawr", 0.54), turn=-0.2)}},
    {"seg": 2.6, "cenario": QZ, "camera": corpo(1640), "cantam": [ZU],
     "titulo": "de noite, no quarto do Zuzu: ele pula na cama e não quer saber de dormir",
     "objetos": cama(d[3], pulos=ts4, urso=True),
     "atores": {ZU: na_cama(*sal4, pij=False)}},
    {"seg": 0.0, "cenario": NL, "camera": {"x": 1250, "y": 470, "zoom": 1.25, "zoom_fim": 1.4}, "cantam": [ZU],
     "titulo": "lá fora a lua já está no céu… e de olho na janela do Zuzu",
     "objetos": {**lua(d[4], 1250, 820, 0.5, lid=(0.0, 0.45)),
                 **{"na": obj("nuvem", 500, 340, 0.3, d[4], z=0, fixo={"cara": 0.0}, lin={"x": (500, 760)}),
                  "nb": obj("nuvem", 1900, 400, 0.3, d[4], z=0, fixo={"cara": 0.0}, lin={"x": (1900, 1680)}),
                  "nc": obj("nuvem", 2350, 330, 0.25, d[4], z=0, fixo={"cara": 0.0}, lin={"x": (2350, 2150)})}}},
]


# ───────── 1º verso: pijama, dentinhos, cama… e os pedidos ─────────
T = R.tempos("verso#1", [{"linhas": 1}] * 8)
d = dur(T)
tpj = em(T[1][0], T[1][2], "pijama", default=round(d[1] * 0.55, 2))
tpu = em(T[3][0], T[3][2], "pulou", default=round(d[3] * 0.3, 2))
ts_v4, sal_v4 = saltos(d[3], tpu, h=170)
R.partes["verso#1"] = [
    {"linhas": 1, "cenario": NL, "camera": {"x": 1250, "y": 520, "zoom": 1.0, "zoom_fim": 1.12}, "cantam": [ZU],
     "callout": [call(0.3, "A LUA JÁ SUBIU NO CÉU…", "azul")],
     "objetos": lua(d[0], 1250, 704, 0.45, sobe=(704, 534))},
    {"linhas": 1, "cenario": QZ, "camera": corpo(1200), "cantam": [ZU], "fx": ["estrelas"],
     "callout": [call(0.3, "O ZUZU VESTIU O PIJAMA!", "azul")],
     "atores": {ZU: ator(1150, A("turn", round(tpj - 0.35, 2), 0.5, to=-0.35), A("cheguei", round(tpj + 0.2, 2)), turn=0.2,
                         keys=[(0.0, "pijama", 0.0), (tpj, "pijama", 1.0)])}},
    {"linhas": 1, "cenario": BAN, "camera": busto(700), "cantam": [ZU],
     "callout": [call(0.3, "ESCOVOU OS SEUS DENTINHOS", "verde")],
     "atores": {ZU: ator(700, A("escovar_dentes", 0.15, lado="frente"), pij=True, turn=-0.25)}},
    {"linhas": 1, "cenario": QZ, "camera": corpo(1640), "cantam": [ZU], "fx": ["estrelas"],
     "callout": [call(0.3, "E PULOU EM CIMA DA CAMA!", "laranja")],
     "objetos": cama(d[3], pulos=ts_v4, urso=True),
     "atores": {ZU: na_cama(*sal_v4)}},
    {"linhas": 1, "cenario": QZ, "camera": busto(CAMA_X), "cantam": [ZU],
     "callout": [call(0.2, "EU QUERO UM COPO D'ÁGUA!", "azul")],
     "objetos": cama(d[4], reage=0.2, urso=True),
     "atores": {ZU: na_cama(A("beber", 0.2, item="copo_agua"), x=1965, turn=-0.15)}},
    {"linhas": 1, "cenario": QZ, "camera": busto(1980), "cantam": [ZU],
     "callout": [call(0.2, "EU QUERO O MEU URSINHO!", "rosa")],
     "objetos": cama(d[5], reage=round(d[5] * 0.45, 2)),
     "atores": {ZU: na_cama(A("segurar", 0.1, item="ursinho"), A("abraco", round(d[5] * 0.45, 2)), turn=0.15)}},
    {"linhas": 1, "cenario": QZ, "camera": corpo(1640), "cantam": [ZU],
     "callout": [call(0.2, "DEIXA A LUZ ACESA!", "amarelo")],
     "objetos": {**cama(d[6], reage=round(d[6] * 0.22, 2), urso=True), **abajur(d[6], muda=[(round(d[6] * 0.2, 2), 0.0), (round(d[6] * 0.62, 2), 1.0)])},
     "atores": {ZU: na_cama(A("shock_reaction", round(d[6] * 0.22, 2), 0.6), A("point", round(d[6] * 0.5, 2)), x=1965, turn=0.3)}},
    {"linhas": 1, "cenario": QZ, "camera": busto(CAMA_X), "cantam": [ZU],
     "callout": [call(0.2, "SÓ MAIS UM POUQUINHO!", "roxo")],
     "objetos": cama(d[7], reage=0.15, urso=True),
     "atores": {ZU: na_cama(A("fofinho", 0.1))}},
]


# ───────── refrão: monstrinho não quer dormir! pula, pula na caminha! rawr! só mais uma historinha! ─────────
# 1 = o Zuzu sozinho no quarto · 2 = o SONHO (a turma e os carneirinhos pulando no céu) · 3 = todo mundo no quarto
def refrao1():
    T = R.tempos("refrao#1", [{"linhas": 1}] * 8)
    d = dur(T)
    tr = [em(T[i][0], T[i][2], "rawr", default=0.15) for i in range(8)]
    s = [saltos(dd, 0.05) for dd in d]
    return [
        {"linhas": 1, "cenario": QZ, "camera": corpo(1640), "cantam": [ZU], "fx": ["estrelas"],
         "callout": [call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")],
         "objetos": cama(d[0], pulos=s[0][0], urso=True), "atores": {ZU: na_cama(*s[0][1], x=1965)}},
        {"linhas": 1, "cenario": QZ, "camera": busto(1560, 520), "cantam": [ZU],
         "callout": [call(0.1, "PULA, PULA NA CAMINHA!", "azul")],
         "objetos": cama(d[1], pulos=s[1][0], urso=True), "atores": {ZU: na_cama(*s[1][1], turn=0.2)}},
        R.dividida({"cenario": NL, "camera": {"x": 1300, "y": 420, "zoom": 1.5, "zoom_fim": 1.58},
                    "objetos": lua(d[2], 1300, 760, 0.55, lid=(0.0, 0.5), fala=[(0.3, 0.6), (0.8, 0.0)])},
                   {"cenario": QZ, "camera": {"x": CAMA_X, "y": 560, "zoom": 1.3, "zoom_fim": 1.38},
                    "objetos": cama(d[2], pulos=s[2][0], key="d", urso=True), "atores": {ZU: na_cama(*s[2][1], turn=-0.2)}},
                   linhas=1, layout="diagonal", callout=[call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")]),
        {"linhas": 1, "cenario": QZ, "camera": busto(1700), "cantam": [ZU], "tremor": [tr[3]],
         "callout": [call(tr[3], "RAWR! SÓ MAIS UMA HISTORINHA!", "vermelho")],
         "objetos": cama(d[3], reage=tr[3]),
         "atores": {ZU: na_cama(A("rawr", tr[3], 0.6), A("segurar", round(tr[3] + 0.6, 2), item="livrinho", pose="alto"), turn=0.25)}},
        {"linhas": 1, "cenario": QZ, "camera": corpo(1150), "cantam": [ZU], "fx": ["estrelas"],
         "callout": [call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")],
         "atores": {ZU: ator(1000, dan("balanco"), pij=True, segura="ursinho", turn=0.25)}},
        {"linhas": 1, "cenario": QZ, "camera": corpo(1640, 1500), "cantam": [ZU],
         "callout": [call(0.1, "PULA, PULA NA CAMINHA!", "azul")],
         "objetos": cama(d[5], pulos=s[5][0], urso=True), "atores": {ZU: na_cama(*s[5][1], turn=-0.25)}},
        {"linhas": 1, "cenario": QZ, "camera": busto(1300), "cantam": [ZU],
         "callout": [call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")],
         "atores": {ZU: ator(1300, dan("cabeca"), pij=True, turn=-0.1)}},
        {"linhas": 1, "cenario": QZ, "camera": corpo(1640), "cantam": [ZU], "tremor": [tr[7]],
         "callout": [call(tr[7], "RAWR! SÓ MAIS UMA HISTORINHA!", "vermelho")],
         "objetos": {**cama(d[7], reage=tr[7], urso=True), **abajur(d[7], liga=0.0, muda=[(round(tr[7], 2), 1.0)])},
         "atores": {ZU: na_cama(A("rawr", tr[7], 0.6), A("bounce", round(tr[7] + 0.7, 2)))}},
    ]


def refrao2():
    """o SONHO: a noite da Vila, a turma e os carneirinhos pulando a cerquinha."""
    T = R.tempos("refrao#2", [{"linhas": 1}] * 8)
    d = dur(T)
    tr = [em(T[i][0], T[i][2], "rawr", default=0.15) for i in range(8)]
    return [
        R.dividida({"cenario": QZ, "camera": {"x": 1150, "y": 600, "zoom": 1.35, "zoom_fim": 1.42},
                    "objetos": {**zzz(d[0], 1240, 600, key="zd"), **cobertor(1150)},
                    "atores": {ZU: ator(1150, A("dormir", 0.0, sentado=1), pij=True, turn=0.1, z=3)}},
                   {"cenario": NL, "camera": {"x": 1150, "y": 600, "zoom": 1.35, "zoom_fim": 1.42},
                    "objetos": carneiro(d[0], 500, 1800, key="c0", z=1, depth=0.4, y=880),
                    "atores": {ZU: ator(1150, dan(PULA), pij=True, turn=0.2)}},
                   linhas=1, layout="vertical", callout=[call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")]),
        {"linhas": 1, "cenario": NL, "camera": corpo(1200), "cantam": [ZU], "fx": ["estrelas"],
         "callout": [call(0.1, "PULA, PULA NA CAMINHA!", "azul")],
         "objetos": {**cerca(1250), **carneiro(d[1], 650, 1850, 1250, key="c1")},
         "atores": {ZU: ator(500, dan(PULA), pij=True, turn=0.3), TE: ator(2000, dan(PULA, 0.1), turn=-0.3)}},
        {"linhas": 1, "cenario": NL, "camera": corpo(1300), "cantam": [MI], "fx": ["estrelas"],
         "callout": [call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")],
         "objetos": {**cerca(1300, key="ce2"), **carneiro(d[2], 1950, 650, 1300, key="c2")},
         "atores": {MI: ator(550, dan("festa"), turn=0.3), NH: ator(2050, dan("festa", 0.1), turn=-0.3)}},
        {"linhas": 1, "cenario": NL, "camera": busto(1300), "cantam": [BI], "tremor": [tr[3]],
         "callout": [call(tr[3], "RAWR! SÓ MAIS UMA HISTORINHA!", "vermelho")],
         "objetos": carneiro(d[3], 500, 2100, depth=0.35, y=860, key="c3", z=1),
         "atores": {BI: ator(1300, A("rawr", tr[3], 0.6), A("laugh", round(tr[3] + 0.7, 2)), turn=0.1)}},
        {"linhas": 1, "cenario": NL, "camera": {"x": 1300, "y": 480, "zoom": 1.3, "zoom_fim": 1.42}, "cantam": [GO],
         "callout": [call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")],
         "objetos": {**lua(d[4], 1000, 700, 0.45, fala=[(0.2, 0.7), (0.7, 0.0)]),
                     **carneiro(d[4], 700, 2000, depth=0.4, y=900, key="c4", z=1)},
         "atores": {GO: ator(1700, dan(PULA), turn=-0.3)}},
        {"linhas": 1, "cenario": NL, "camera": corpo(1300, 1450), "cantam": [ZU], "fx": ["estrelas"],
         "callout": [call(0.1, "PULA, PULA NA CAMINHA!", "azul")],
         "objetos": {**cerca(1450, key="ce5"), **carneiro(d[5], 900, 2000, 1450, key="c5")},
         "atores": {ZU: ator(650, A("jump", 0.1, height=180), dan(PULA, 0.9), pij=True, turn=0.3),
                    BI: ator(2250, dan(PULA, 0.1), turn=-0.3)}},
        {"linhas": 1, "cenario": NL, "camera": corpo(1300), "cantam": [TE],
         "callout": [call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")],
         "objetos": {**carneiro(d[6], 300, 1100, key="c6", depth=0.4, y=900, z=1),
                     **carneiro(d[6], 1500, 2300, key="c7", depth=0.4, y=900, z=1)},
         "atores": {TE: ator(900, dan("roda"), turn=0.2), MI: ator(1700, dan("roda", 0.1), turn=-0.2)}},
        {"linhas": 1, "cenario": NL, "camera": busto(1250), "cantam": [ZU], "tremor": [tr[7]],
         "callout": [call(tr[7], "RAWR! SÓ MAIS UMA HISTORINHA!", "vermelho")],
         "objetos": lua(d[7], 1700, 640, 0.35, lid=(0.0, 0.4), key="l7"),
         "atores": {ZU: ator(1150, A("rawr", tr[7], 0.6), A("segurar", round(tr[7] + 0.6, 2), item="livrinho", pose="alto"),
                             pij=True, turn=-0.1)}},
    ]


def refrao3():
    """todo mundo acordado no quarto do Zuzu: na cama e no tapete."""
    T = R.tempos("refrao#3", [{"linhas": 1}] * 8)
    d = dur(T)
    tr = [em(T[i][0], T[i][2], "rawr", default=0.15) for i in range(8)]
    s = [saltos(dd, 0.05) for dd in d]
    return [
        {"linhas": 1, "cenario": QZ, "camera": corpo(1400), "cantam": [ZU], "fx": ["estrelas"],
         "callout": [call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")],
         "objetos": cama(d[0], pulos=s[0][0]),
         "atores": {ZU: na_cama(*s[0][1]), MI: ator(600, dan(PULA, 0.06), turn=0.3), TE: ator(1200, dan(PULA, 0.12), turn=0.2)}},
        {"linhas": 1, "cenario": QZ, "camera": busto(1350), "cantam": [NH],
         "callout": [call(0.1, "PULA, PULA NA CAMINHA!", "azul")],
         "atores": {NH: ator(950, dan(PULA), turn=0.25), GO: ator(1750, dan(PULA, 0.12), turn=-0.25)}},
        R.dividida({"cenario": QZ, "camera": {"x": CAMA_X, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                    "objetos": cama(d[2], pulos=s[2][0], key="d"), "atores": {ZU: na_cama(*s[2][1])}},
                   {"cenario": NL, "camera": {"x": 1300, "y": 420, "zoom": 1.5, "zoom_fim": 1.58},
                    "objetos": lua(d[2], 1300, 760, 0.55, fala=[(0.2, 1.0), (0.9, 0.2)])},
                   linhas=1, layout="diagonal", callout=[call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")]),
        {"linhas": 1, "cenario": QZ, "camera": corpo(1250), "cantam": [GO], "tremor": [tr[3]],
         "callout": [call(tr[3], "RAWR! SÓ MAIS UMA HISTORINHA!", "vermelho")],
         "objetos": cama(d[3], reage=round(tr[3] + 0.1, 2)),
         "atores": {GO: ator(550, A("rawr", tr[3], 0.6), A("laugh", round(tr[3] + 0.7, 2)), turn=0.3),
                    BI: ator(1200, A("rawr", round(tr[3] + 0.05, 2), 0.6), A("bounce", round(tr[3] + 0.7, 2)), turn=0.0),
                    NH: na_cama(A("rawr", round(tr[3] + 0.1, 2), 0.6), A("laugh", round(tr[3] + 0.75, 2)), pij=False, turn=-0.3)}},
        {"linhas": 1, "cenario": QZ, "camera": corpo(1450), "cantam": [MI], "fx": ["estrelas"],
         "callout": [call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")],
         "objetos": cama(d[4], pulos=s[4][0], urso=True),
         "atores": {MI: na_cama(*s[4][1], pij=False), ZU: ator(800, dan(PULA, 0.06), pij=True, turn=0.3),
                    BI: ator(1400, dan(PULA, 0.12), turn=0.1)}},
        {"linhas": 1, "cenario": QZ, "camera": busto(CAMA_X, 520), "cantam": [TE],
         "callout": [call(0.1, "PULA, PULA NA CAMINHA!", "azul")],
         "objetos": cama(d[5], pulos=s[5][0], urso=True), "atores": {TE: na_cama(*s[5][1], pij=False, turn=0.15)}},
        {"linhas": 1, "cenario": QZ, "camera": corpo(1150), "cantam": [ZU],
         "callout": [call(0.1, "MONSTRINHO NÃO QUER DORMIR!", "laranja")],
         "objetos": cama(d[6], balanca=0.16),
         "atores": {ZU: ator(500, dan("festa"), pij=True, turn=0.3), NH: ator(1150, dan("festa", 0.08)),
                    GO: na_cama(dan("festa", 0.16), pij=False, turn=-0.3)}},
        {"linhas": 1, "cenario": QZ, "camera": corpo(1350), "cantam": [MI], "tremor": [tr[7]],
         "callout": [call(tr[7], "RAWR! SÓ MAIS UMA HISTORINHA!", "vermelho")],
         "atores": {MI: ator(1300, A("rawr", tr[7], 0.6), A("segurar", round(tr[7] + 0.6, 2), item="livrinho", pose="alto"), turn=0.0),
                    ZU: ator(650, A("rawr", round(tr[7] + 0.08, 2), 0.6), A("bocejar", round(tr[7] + 0.8, 2)), pij=True, turn=0.3),
                    BI: ator(1950, A("rawr", round(tr[7] + 0.12, 2), 0.6), A("bocejar", round(tr[7] + 0.9, 2)), turn=-0.3)}},
    ]


R.partes["refrao#1"] = refrao1()
R.partes["refrao#2"] = refrao2()
R.partes["refrao#3"] = refrao3()


# ───────── bordão + intervalo 1: a turma ouve o pula-pula e vem ajudar ─────────
T = R.tempos("intervalo#1", [{"linhas": 1}, {"linhas": 1}, {"seg": 4.2}, {"seg": 0.0}])
d = dur(T)
ts_b2, sal_b2 = saltos(d[1], 0.05)
R.partes["intervalo#1"] = [
    {"linhas": 1, "cenario": "mon_raios_roxo", "camera": GCAM, "flash": True, "cantam": [ZU],
     "callout": [call(0.1, "FOFOLUCOS! RAWR!", "laranja")],
     "atores": {ZU: g(560, A("rawr", 0.2), pij=True, turn=0.2), MI: g(1360, A("rawr", 0.3), turn=-0.2)}},
    R.dividida({"cenario": QZ, "camera": {"x": CAMA_X, "y": 600, "zoom": 1.4, "zoom_fim": 1.48}, "cantam": [ZU],
                "objetos": cama(d[1], pulos=ts_b2, key="d", urso=True), "atores": {ZU: na_cama(*sal_b2)}},
               {"cenario": NL, "camera": {"x": 1300, "y": 600, "zoom": 1.4, "zoom_fim": 1.48},
                "atores": {GO: ator(1300, A("look_around", 0.1), A("tocar", round(d[1] * 0.55, 2), parte="cabeca"), turn=-0.2)}},
               linhas=1, layout="diagonal", callout=[call(0.1, "FOFOLUCOS!", "roxo")]),
    {"seg": 4.2, "cenario": NL, "camera": corpo(1000, 1500), "cantam": [GO],
     "titulo": "a turma ouve o pula-pula no quarto do Zuzu e vem ajudar, de mansinho, pela noite",
     "objetos": lua(d[2], 2050, 600, 0.35, key="lt"),
     "atores": {GO: ator(500, A("sneak", 0.0, round(d[2] - 0.2, 2), to_x=1650.0), turn=0.4),
                BI: ator(-100, A("sneak", 0.25, round(d[2] - 0.45, 2), to_x=1000.0), turn=0.4),
                TE: ator(-700, A("sneak", 0.5, round(d[2] - 0.7, 2), to_x=350.0), turn=0.4)}},
    {"seg": 0.0, "cenario": QZ, "camera": corpo(1400), "cantam": [ZU],
     "titulo": "chegaram! o Zuzu leva um susto na cama — e a Mimi e o Nhoque entram rindo",
     "objetos": cama(d[3], reage=0.4),
     "atores": {ZU: na_cama(A("shock_reaction", 0.4, 0.8), A("wave", round(d[3] * 0.55, 2)), turn=-0.3),
                NH: ator(300, A("walk", 0.0, round(d[3] * 0.6, 2), to_x=1150.0), A("laugh", round(d[3] * 0.7, 2)), turn=0.4),
                MI: ator(-400, A("walk", 0.15, round(d[3] * 0.6, 2), to_x=500.0), A("wave", round(d[3] * 0.65, 2)), turn=0.4)}},
]


# ───────── ponte: os comandos de ninar… e o pulo ─────────
T = R.tempos("ponte#1", [{"linhas": 1}] * 4)
d = dur(T)
R.partes["ponte#1"] = [
    {"linhas": 1, "cenario": QZ, "camera": busto(1300), "cantam": [ZU], "callout": [call(0.1, "BOCEJA BEM GRANDE!", "azul")],
     "atores": {ZU: ator(1300, A("bocejar", 0.1), pij=True, turn=0.1)}},
    {"linhas": 1, "cenario": QZ, "camera": corpo(1250), "cantam": [ZU], "callout": [call(0.1, "ESPREGUIÇA PRO ALTO!", "verde")],
     "atores": {MI: ator(600, A("espreguicar", 0.0), turn=0.3), ZU: ator(1250, A("espreguicar", 0.1), pij=True),
                NH: ator(1900, A("espreguicar", 0.2), turn=-0.3)}},
    {"linhas": 1, "cenario": QZ, "camera": corpo(1150), "cantam": [ZU], "callout": [call(0.1, "DEITA DE LADINHO…", "roxo")],
     "objetos": {**zzz(d[2], 960, 610, key="zp"), **zzz(d[2], 1530, 610, lado=-1.0, key="zq")},
     "atores": {ZU: ator(850, A("dormir", 0.0, sentado=1, lado=1.0), pij=True, turn=0.15),
                TE: ator(1650, A("dormir", 0.1, sentado=1, lado=-1.0), turn=-0.2)}},
    {"linhas": 1, "cenario": QZ, "camera": corpo(1250), "cantam": [ZU], "flash": True, "fx": ["estrelas"],
     "callout": [call(0.1, "E PULA DE UM SALTO!", "laranja")],
     "atores": {GO: ator(600, A("jump", 0.1, height=190), turn=0.3), ZU: ator(1250, A("jump", 0.15, height=210), pij=True),
                BI: ator(1900, A("jump", 0.2, height=190), turn=-0.3)}},
]


# ───────── 2º verso: a VIRADA — quem dorme é a turma ─────────
T = R.tempos("verso#2", [{"linhas": 1}] * 8)
d = dur(T)
tcobre = em(T[5][0], T[5][2], "cobriu", default=0.3)
R.partes["verso#2"] = [
    {"linhas": 1, "cenario": QZ, "camera": corpo(1300), "cantam": [GO], "callout": [call(0.3, "A TURMA VEIO PRA AJUDAR,", "verde")],
     "objetos": cama(d[0], reage=round(d[0] * 0.5, 2)),
     "atores": {ZU: na_cama(A("bacana", round(d[0] * 0.5, 2)), turn=-0.3),
                GO: ator(500, A("point", 0.2), turn=0.3), BI: ator(1150, A("wave", 0.3), turn=0.25)}},
    {"linhas": 1, "cenario": QZ, "camera": corpo(1150), "cantam": [MI], "fx": ["notas"],
     "callout": [call(0.3, "CANTOU UMA CANÇÃO BAIXINHA,", "rosa")],
     "atores": {MI: ator(500, dan("balanco"), turn=0.3), NH: ator(1150, dan("balanco", 0.2)), TE: ator(1800, dan("balanco", 0.4), turn=-0.3)}},
    R.dividida({"cenario": QZ, "camera": {"x": 1300, "y": 600, "zoom": 1.35, "zoom_fim": 1.42}, "cantam": [TE],
                "atores": {TE: ator(950, A("pensar", 0.1), A("point", round(d[2] * 0.45, 2)), turn=0.25),
                           BI: ator(1700, A("pensar", 0.3), turn=-0.25)}},
               {"cenario": NL, "camera": {"x": 1300, "y": 600, "zoom": 1.35, "zoom_fim": 1.42},
                "objetos": {**cerca(1300, key="cv"), **carneiro(round(d[2] * 0.55, 2), 600, 2000, 1300, key="v1"),
                            **carneiro(d[2], 300, 2000, 1300, key="v2")}},
               linhas=1, layout="vertical", callout=[call(0.3, "CONTOU CADA CARNEIRINHO…", "azul")]),
    {"linhas": 1, "cenario": QZ, "camera": corpo(1200), "cantam": [ZU], "escurece": [0.0, 0.2],
     "callout": [call(0.3, "E DORMIU NO CHÃO A TURMINHA!", "roxo")],
     "objetos": {**zzz(d[3], 640, 640, lado=-1.0, key="za"), **zzz(d[3], 1820, 640, key="zb")},
     "atores": {BI: ator(600, A("dormir", 0.0, sentado=1, lado=1.0), turn=0.2),
                TE: ator(1200, A("dormir", 0.2, sentado=1, lado=-1.0)),
                MI: ator(1800, A("dormir", 0.4, sentado=1, lado=1.0), turn=-0.2)}},
    {"linhas": 1, "cenario": QZ, "camera": busto(CAMA_X), "cantam": [ZU], "escurece": [0.2, 0.2],
     "callout": [call(0.3, "O ZUZU ACHOU GRAÇA,", "laranja")],
     "objetos": cama(d[4], reage=round(d[4] * 0.35, 2)),
     "atores": {ZU: na_cama(A("look_around", 0.0), A("laugh", round(d[4] * 0.35, 2)), turn=-0.3)}},
    {"linhas": 1, "cenario": QZ, "camera": corpo(1200), "cantam": [ZU], "escurece": [0.2, 0.25],
     "callout": [call(0.3, "COBRIU CADA AMIGUINHO,", "azul")],
     "objetos": {**cobertor(875, d[5], abre=round(tcobre + 0.6, 2), key="cb1"), **zzz(d[5], 600, 640, lado=-1.0, key="zc")},
     "atores": {ZU: ator(1800, A("puxar", round(tcobre, 2)), A("sorriso", round(tcobre + 0.9, 2)), pij=True, turn=-0.3),
                GO: ator(600, A("dormir", 0.0, sentado=1, lado=1.0), turn=0.2, z=3),
                NH: ator(1150, A("dormir", 0.0, sentado=1, lado=-1.0), z=3)}},
    {"linhas": 1, "cenario": QZ, "camera": busto(1300), "cantam": [ZU], "escurece": [0.25, 0.3],
     "callout": [call(0.3, "BOCEJOU BEM GRANDE…", "roxo")],
     "atores": {ZU: ator(1300, A("bocejar", 0.1), pij=True, turn=0.1)}},
    {"linhas": 1, "cenario": QZ, "camera": corpo(1400), "cantam": [ZU], "escurece": [0.3, 0.42],
     "callout": [call(0.3, "E DORMIU JUNTINHO!", "rosa")],
     "objetos": {**cobertor(760, key="cb1"), **cobertor(1800, key="cb2"), **zzz(d[7], 1300, 600, key="zj"),
                 **abajur(d[7], muda=[(round(d[7] * 0.55, 2), 0.0)])},
     "atores": {MI: ator(500, A("dormir", 0.0, sentado=1, lado=1.0), turn=0.2, z=3),
                BI: ator(1020, A("dormir", 0.0, sentado=1, lado=1.0), z=3),
                ZU: ator(1540, A("dormir", 0.2, sentado=1, lado=-1.0), pij=True, z=3),
                TE: ator(2060, A("dormir", 0.0, sentado=1, lado=-1.0), turn=-0.2, z=3)}},
]


# ───────── intervalo 2 (instrumental): ele acorda no meio da noite… e pula na cama ─────────
b2, _ = R.bloco("intervalo#2")
D2 = b2["e"] - b2["s"]
dd2 = [round(D2 * 0.34, 2), round(D2 * 0.3, 2)]
dd2.append(round(D2 - sum(dd2), 2))
ts_x3, sal_x3 = saltos(dd2[2], 0.3, h=170)
R.partes["intervalo#2"] = [
    {"seg": dd2[0], "cenario": QZ, "camera": busto(1325), "cantam": [ZU], "escurece": [0.42, 0.42],
     "titulo": "no meio da noite o Zuzu abre um olhinho… e olha pra cama",
     "objetos": {**zzz(dd2[0], 1040, 600, lado=-1.0, key="zi"), **cobertor(1325)},
     "atores": {ZU: ator(1700, A("dormir", 0.0, dur_=0.4, sentado=1), A("acordar", 0.4), A("look_around", round(dd2[0] * 0.6, 2)),
                         pij=True, z=3),
                BI: ator(950, A("dormir", 0.0, sentado=1, lado=1.0), turn=0.2, z=3)}},
    {"seg": dd2[1], "cenario": QZ, "camera": corpo(1500, 1640), "cantam": [ZU], "escurece": [0.42, 0.4],
     "titulo": "vai de mansinho até a cama, na ponta do pé",
     "atores": {ZU: ator(1000, A("sneak", 0.0, round(dd2[1] - 0.2, 2), to_x=1550.0), pij=True, turn=0.4)}},
    {"seg": 0.0, "cenario": QZ, "camera": corpo(1500), "cantam": [ZU], "escurece": [0.4, 0.0],
     "titulo": "e PULA na cama! a turma acorda, acende a luz e ri",
     "objetos": {**cama(dd2[2], pulos=ts_x3, urso=True), **abajur(dd2[2], liga=0.0, muda=[(round(dd2[2] * 0.45, 2), 1.0)])},
     "atores": {ZU: na_cama(*sal_x3),
                GO: ator(550, A("acordar", 0.3), A("laugh", round(dd2[2] * 0.55, 2)), turn=0.3),
                NH: ator(1200, A("acordar", 0.45), A("jump", round(dd2[2] * 0.6, 2), height=150), turn=0.2)}},
]


# ───────── final: convite + boa noite ─────────
T = R.tempos("final#1", [{"linhas": 1}] * 4 + [{"seg": 0.0}])
d = dur(T)
R.partes["final#1"] = [
    {"linhas": 1, "cenario": QZ, "camera": busto(1300), "cantam": [ZU], "callout": [call(0.2, "E VOCÊ? DORME CEDINHO?", "azul")],
     "atores": {ZU: ator(1300, A("apontar_camera", 0.1), A("bocejar", round(d[0] * 0.55, 2)), pij=True, expr="joy", segura="ursinho")}},
    {"linhas": 1, "cenario": "mon_brilho_rosa", "camera": GCAM, "callout": [call(0.2, "DÁ UM JOINHA!", "azul")], "fx": ["estrelas"],
     "cantam": [ZU],
     "objetos": {"joinha": {"x": 1380, "y": 900, "z": 3, "depth": 1.3, "keys": [{"t": 0.0, "pose": {"escala": 0.0}},
                                                                              {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"}]}},
     "atores": {ZU: g(640, A("bacana", 0.2), pij=True, turn=0.2) | {"depth": 1.0}}},
    R.dividida({"cenario": QZ, "camera": {"x": 1300, "y": 600, "zoom": 1.35, "zoom_fim": 1.42}, "cantam": [MI],
                "atores": {MI: ator(1300, A("point", 0.1), turn=0.2, segura="livrinho")}},
               {"cenario": NL, "camera": {"x": 1300, "y": 600, "zoom": 1.35, "zoom_fim": 1.42},
                "atores": {GO: ator(1300, A("wave", 0.2), turn=-0.2)}},
               linhas=1, layout="vertical", callout=[call(0.3, "CHAMA O PAPAI E A MAMÃE!", "verde")]),
    {"linhas": 1, "cenario": "mon_raios_azul", "camera": GCAM, "callout": [call(0.5, "INSCREVA-SE!", "vermelho")], "fx": ["coracoes"],
     "cantam": [ZU],
     "objetos": {"botao": {"id": "botao_inscrever", "x": 1260, "y": 760, "z": 3, "depth": 1.2,
                           "keys": [{"t": 0.0, "pose": {"escala": 0.0, "aperta": 0.0}}, {"t": 0.4, "pose": {"escala": 1.0}, "ease": "back"},
                                    {"t": 1.6, "pose": {"aperta": 1.0}, "ease": "out"}, {"t": 1.9, "pose": {"aperta": 0.0}, "ease": "in"}]}},
     "atores": {ZU: g(560, A("point", 0.2), A("rawr", max(0.6, round(d[3] - 1.4, 2))), pij=True, turn=0.2) | {"depth": 1.0}}},
    {"seg": 0.0, "cenario": QZ, "camera": corpo(1250, 1450), "cantam": [ZU], "escurece": [0.0, 0.15],
     "titulo": "agora sim: a turma boceja e senta no cobertor; o Zuzu vai pra cama com o ursinho",
     "objetos": cobertor(850, key="cb1"),
     "atores": {MI: ator(600, A("bocejar", 0.1), A("sit", round(d[4] * 0.6, 2)), turn=0.2, z=3),
                BI: ator(1100, A("bocejar", 0.3), A("sit", round(d[4] * 0.7, 2)), turn=0.1, z=3),
                ZU: ator(1700, A("walk", 0.2, round(d[4] * 0.7, 2), to_x=2050.0), pij=True, turn=0.4, segura="ursinho")}},
]
T = R.tempos("final#2", [{"linhas": 1}])
d = dur(T)
R.partes["final#2"] = [
    R.dividida({"cenario": QZ, "camera": {"x": CAMA_X, "y": 600, "zoom": 1.3, "zoom_fim": 1.4}, "cantam": [ZU],
                "objetos": {**cama(d[0], reage=0.0, key="f"), **abajur(d[0], key="f", muda=[(round(d[0] * 0.55, 2), 0.0)]),
                            **zzz(d[0], 1950, 520, key="zf")},
                "atores": {ZU: na_cama(A("wave", 0.0), A("rawr", round(d[0] * 0.3, 2), 0.6), A("dormir", round(d[0] * 0.5, 2), lado=1.0),
                                       segura="ursinho")}},
               {"cenario": NL, "camera": {"x": 1300, "y": 420, "zoom": 1.5, "zoom_fim": 1.6},
                "objetos": lua(d[0], 1300, 760, 0.55, lid=(0.0, 1.0))},
               linhas=1, layout="diagonal", callout=[call(0.1, "FOFOLUCOS! BOA NOITE! RAWR!", "roxo")]),
]


# ── o quarto é sempre o mesmo (cama + abajur onde a câmera alcança) e o céu da noite tem nuvens passando ──
def _faixa(cam):
    z = float(cam.get("zoom", 1.0))
    xs = [float(cam.get("x", 1300)), float(cam.get("x_fim", cam.get("x", 1300)))]
    return min(xs) - 960 / z, max(xs) + 960 / z


def _ambiente(sb, dd, j, escuro):
    cen = sb.get("cenario") or ""
    ob = sb.setdefault("objetos", {})
    ids = {o.get("id") for o in ob.values()}
    cam = sb.get("camera") or {}
    if cen == QZ and isinstance(cam, dict):
        lo, hi = _faixa(cam)
        if "cama" not in ids and lo - 320 < CAMA_X < hi + 320:
            ob.update(cama(dd, key="_a"))
        if "abajur" not in ids and lo - 110 < ABAJ_X < hi + 110:
            ob.update(abajur(dd, liga=0.0 if escuro else 1.0, key="_a"))
    if cen == NL:
        vivos = sum(1 for o in ob.values() if len(o.get("keys", [])) > 1)
        for i, x0 in enumerate(((300, 1700, 900, 2100)[j % 4], (1500, 600, 2000, 1100)[j % 4])[:max(0, 2 - vivos)]):
            ob.setdefault(f"nv{i}", obj("nuvem", x0, 330 + 60 * i, 0.3, dd, z=0, fixo={"cara": 0.0}, lin={"x": (x0, x0 + 220)}))
    if not ob:
        sb.pop("objetos", None)


for chave, planos in R.partes.items():
    k_info = chave if chave in R.info else f"{chave}#1"
    for j, (p_, (t0, t1, _)) in enumerate(zip(planos, R.tempos(k_info, planos))):
        esc = max(p_.get("escurece") or [0.0]) >= 0.3
        for sb in [p_] + list((p_.get("tela_dividida") or {}).get("paineis", [])):
            _ambiente(sb, round(t1 - t0, 2), j, esc)

R.salvar("Roteiro do canal Fofolucos — 17 'Monstrinho Não Quer Dormir!' (take inteiro, 2:32, batida nova de suingueira, nota "
         "4,9; não-Dança): hora de dormir no QUARTO DO ZUZU (cenário novo `mon_quarto_zuzu`, sempre igual: cama em 1850, abajur "
         "em 2330) com a CAMA que afunda (canal novo `pula`) e o ABAJUR (prop novo); PIJAMA (canal novo), copo d'água, URSINHO "
         "e LIVRINHO (itens novos); a LUA de carinha no céu sem lua pintada (`mon_noite_lua`); bocejar/dormir (ações novas) e o "
         "Zzz (prop novo); a virada: a turma vem ajudar, conta carneirinho e quem dorme no chão é ela — o Zuzu cobre todo mundo "
         "e dorme juntinho; refrão 2 = o sonho; no fim a lua fecha os olhinhos. "
         "Gerado por scripts/roteiros/fo17_monstrinho_nao_quer_dormir.py.")

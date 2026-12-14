"""Roteiro PRÓPRIO do Short 41 "Isso é Flor?" (12/12, mesmo jeito dos Shorts 17–40).

O LUISINHO SEM ÓCULOS no JARDIM DA VOVÓ, recontando as confusões do clipe em um plano por frase: "isso é flor? não é,
não!" no GUARDA-CHUVA colorido, no VESTIDO FLORIDO da vovó e no CARACOL (que se esconde no casco); "que confusão!" — os
óculos estavam EM CIMA DA CABEÇA dele (oculos_cabeca → oculos_grau); de óculos, a flor DE VERDADE (canteiro). Convite:
a Laurinha confere o laço ("já perdeu alguma coisa?"), a vovó dá o joinha, a mamãe chega; o vovô do nariz vermelho
dança no instrumental. Quem canta é só o Luisinho; uma da dupla por plano; pés no chão; joinha e botão ACIMA da cabeça.

Base: `toonstudio short laurinha/ep41-isso-e-flor --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh41_isso_e_flor.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep41-isso-e-flor-short" / "episode.json"
JARDIM, CASA = "plano_jardim", "plano_casa_frente"
MA, VO, VZ = "mamae", "vovo", "vovozinho"
CX = 1300.0
LA, LU = "laurinha", "luisinho"
CABECA = {"oculos_cabeca": 1.0, "oculos_grau": 0.0}
GRAU = {"oculos_cabeca": 0.0, "oculos_grau": 1.0}


def cam(*keys):
    out = []
    for i, k in enumerate(keys):
        t, x, z = k[:3]
        y = k[3] if len(k) > 3 else 544.0
        out.append({"t": round(t, 3), "x": x, "y": y, "zoom": z, **({"ease": "inout"} if i else {})})
    return out


def per(x, turn=0.15, y=990, depth=1.0, acts=(), keys=(), expr="happy", z=3, **st):
    d = {"start": {"x": x, "y": y, "turn": turn, "expr": expr, "z": z, "depth": depth, **st}, "exposure": 1,
         "actions": [dict(a) for a in acts]}
    if keys:
        d["keys"] = list(keys)
    return d


def A(do, t, dur, **kw):
    return {"do": do, "t": round(t, 3), "dur": round(max(0.3, dur), 3), **kw}


def k(t, ease=None, **pose):
    d = {"t": round(max(0.0, t), 3), "pose": pose}
    if ease:
        d["ease"] = ease
    return d


def call(t, text, color):
    return [{"t": round(t, 2), "text": text, "dur": 1.3, "color": color, "y": 170}]


def lu(x, acts, oc=GRAU, muda=(), **kw):
    """o Luisinho: óculos na cabeça (CABECA, a criança vê e ele não) ou no rosto (GRAU)."""
    return per(x, acts=acts, keys=[k(0, "step", **oc), *muda], **kw)


def gchuva(d, x=CX + 190, depth=0.55, key="gc"):
    return {key: {"start": {"x": x, "y": 1000, "z": 2, "depth": depth}, "exposure": 1,
                  "keys": [k(0, "step", fase=0.0, balanca=0.0), k(d - 0.04, "linear", fase=round(d * 0.5, 2))]}}


def caracol(d, x=CX + 200, depth=0.5, esconde=None, x1=None, key="cr"):
    ks = [k(0, "step", esconde=0.0, anda=0.0, x=x), k(d - 0.04, "linear", anda=round(d * 0.6, 2), x=x1 if x1 else x + 40)]
    if esconde is not None:
        ks += [k(esconde, "out", esconde=0.0), k(esconde + 0.35, "out", esconde=1.0)]
    return {key: {"start": {"x": x, "y": 1005, "z": 4, "depth": depth}, "exposure": 1, "keys": sorted(ks, key=lambda q: q["t"])}}


def canteiro(d, x=CX, depth=0.6, key="ct"):
    """o canteiro de flores ATRÁS da linha dos pés."""
    return {key: {"start": {"x": x, "y": 960, "z": 1, "depth": depth}, "exposure": 1,
                  "keys": [k(0, "step", vento=0.0), k(d - 0.04, "linear", vento=round(d, 1))]}}


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 13, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)                                   # noqa: E731
    D = [s["duration"] for s in sc]
    P = {}
    BA = lambda t, d: A("dance", t, d, style="bate_asas")                        # noqa: E731
    FLOR = lambda t=0.1: call(t, "ISSO É FLOR? NÃO É, NÃO!", "amarelo")          # noqa: E731

    # 1 "Isso é flor? Não é, não! / Bate as asas, sai do chão!" — sem óculos, ele pousa no GUARDA-CHUVA colorido
    tb = loc(0, 1.94)
    P[0] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={LU: lu(CX - 110, [A("enxergar_mal", 0.0, tb - 0.05), BA(tb, D[0] - tb - 0.05)], oc=CABECA, turn=0.3)},
                props=gchuva(D[0]), sing=LU, calls=FLOR() + call(tb, "BATE AS ASAS, SAI DO CHÃO!", "azul"))
    # 2 "Isso é flor? Não é, não! / Zum, zum! Que confusão!" — no VESTIDO FLORIDO da vovó (e ela ri)
    tz = loc(1, 5.34)
    P[1] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={LU: lu(CX - 160, [A("enxergar_mal", 0.0, tz - 0.05), A("zum", tz, D[1] - tz - 0.05)], oc=CABECA, turn=0.35),
                       VO: per(CX + 125, turn=-0.3, depth=1.3, expr="joy", acts=[A("laugh", tz + 0.3, D[1] - tz - 0.35)],
                               keys=[k(0, "step", vestido=1.0)])},
                props={}, sing=LU, calls=FLOR() + call(tz, "ZUM, ZUM! QUE CONFUSÃO!", "rosa"))
    # 3 "Isso é flor? Não é, não! / Bate as asas, sai do chão!" — no CARACOL, que se esconde no casco
    tn, tb = loc(2, 8.14), loc(2, 8.82)
    P[2] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)),
                chars={LU: lu(CX - 110, [A("enxergar_mal", 0.0, tb - 0.05), BA(tb, D[2] - tb - 0.05)], oc=CABECA, turn=0.3)},
                props=caracol(D[2], esconde=tn), sing=LU, calls=FLOR() + call(tb, "BATE AS ASAS, SAI DO CHÃO!", "azul"))
    # 4 "Isso é flor? Não é, não! / Zum, zum! Que confusão!" — close: os óculos estavam NA CABEÇA! ele puxa pro rosto
    to, tz = loc(3, 11.40), loc(3, 12.24)
    P[3] = dict(bg=JARDIM, cam=cam((0, CX, 1.95, 580), (D[3], CX, 2.05, 580)),
                chars={LU: lu(CX, [A("look_around", 0.0, to - 0.05), A("zum", tz, 1.2), A("laugh", tz + 1.25, D[3] - tz - 1.3)],
                              oc=CABECA, muda=[k(to, "out", oculos_cabeca=0.0, oculos_grau=1.0)])},
                props={}, sing=LU, calls=FLOR() + call(tz, "ZUM, ZUM! QUE CONFUSÃO!", "rosa"))
    # 5 (instrumental) — de óculos, agora sim: a flor DE VERDADE
    P[4] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={LU: lu(CX, [A("cheguei", 0.2, 1.0), A("sorriso", 1.25, D[4] - 1.3)])},
                props=canteiro(D[4]), sing=None, fx=["coracoes"], calls=call(0.2, "ISSO É FLOR? É, SIM!", "verde"))
    # 6 "E você?" — close: o Luisinho, de óculos, pergunta pra criança
    P[5] = dict(bg=JARDIM, cam=cam((0, CX, 1.95, 580), (D[5], CX, 2.05, 580)),
                chars={LU: lu(CX, [A("apontar_camera", 0.1, D[5] - 0.15)])}, props={}, sing=LU, calls=call(0.2, "E VOCÊ?", "roxo"))
    # 7 "Já perdeu alguma coisa?" — a Laurinha confere se o laço está no lugar… e ri
    P[6] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[6], CX, 1.9)),
                chars={LA: per(CX, acts=[A("ajeitar_laco", 0.1, 1.4), A("laugh", 1.55, D[6] - 1.6)])}, props={}, sing=None,
                calls=call(0.1, "JÁ PERDEU ALGUMA COISA?", "roxo"))
    # 8 "Dá um joinha!" — a vovó de vestido florido com o JOINHA acima da cabeça
    P[7] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)),
                chars={VO: per(CX, depth=1.3, expr="joy", acts=[A("bacana", 0.1, D[7] - 0.15)], keys=[k(0, "step", vestido=1.0)])},
                props={"joinha": {"start": {"x": CX, "y": 250, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=None, fx=["estrelas"], calls=[])
    # 9 "Chama o papai e a mamãe" — a mamãe chega acenando; o Luisinho aponta
    P[8] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)),
                chars={LU: lu(CX - 140, [A("point", 0.3, D[8] - 0.35)], turn=0.3, y=930),
                       MA: per(CX + 380, -0.3, y=930, depth=1.3, acts=[A("walk", 0.0, 0.8, to_x=CX + 110), A("wave", 0.85, D[8] - 0.9)])},
                props={}, sing=LU, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 10 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e o Luisinho faz o ZUM
    tc, z1, z2 = loc(9, 26.92), loc(9, 28.40), loc(9, 30.12)
    P[9] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={LU: lu(CX, [A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[9] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 300, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0),
                                          k(z2, "out", aperta=1.0), k(z2 + 0.25, "in", aperta=0.0)]}},
                sing=LU, fx=["coracoes"], calls=[])
    # 11 (instrumental) — o vovô do nariz vermelho dança embaixo do guarda-chuva
    P[10] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)),
                 chars={VZ: per(CX - 90, turn=0.2, depth=1.3, expr="joy", acts=[A("dance", 0.0, D[10] - 0.05, style="bate_asas")],
                                keys=[k(0, "step", nariz_vermelho=1.0)])},
                 props=gchuva(D[10], x=CX + 160, key="gc2"), sing=None, fx=["estrelas"], calls=[])
    # 12 "Isso é flor? Tchau! Zum, zum!" — o caracol passeia; o Luisinho dá TCHAU e faz o ZUM
    tt, tz = loc(11, 34.18), loc(11, 34.68)
    P[11] = dict(bg=JARDIM, cam=cam((0, CX, 1.808), (D[11], CX, 1.9)),
                 chars={LU: lu(CX - 110, [A("sorriso", 0.1, tt - 0.15), A("wave", tt, tz - tt - 0.02), A("zum", tz, D[11] - tz - 0.05)],
                               turn=0.25)},
                 props=caracol(D[11], x=CX + 190, x1=CX + 250, key="cr2"), sing=LU, calls=call(tt, "TCHAU!", "amarelo"))
    # 13 "zum!" — o último ZUM, de óculos, na flor de verdade
    tz = max(0.05, loc(12, 36.12) - 0.1)
    P[12] = dict(bg=JARDIM, cam=cam((0, CX, 1.95, 580), (D[12], CX, 2.05, 580)),
                 chars={LU: lu(CX, [A("zum", tz, 1.0), A("sorriso", tz + 1.05, D[12] - tz - 1.1)])},
                 props=canteiro(D[12], key="ct2"), sing=LU, fx=["coracoes"], calls=call(tz, "ZUM, ZUM!", "amarelo"))

    for i, s in enumerate(sc):
        p = P[i]
        s["background"] = p["bg"]
        s.pop("panels", None)
        s.pop("layout", None)
        s["camera"] = {"keys": p["cam"], "beat": s.get("camera", {}).get("beat", {"pulse": 0.0, "bar_zoom": 0.04, "sway": 6, "bounce": 0})}
        s["characters"] = p["chars"]
        s["props"] = p["props"]
        s["fx"] = p.get("fx", [])
        s["callouts"] = p["calls"]
        quem = p["sing"]
        s["sing"] = [{**x, "who": quem} for x in s.get("sing", [])] if quem else []
    ELENCO = {"gc": "guarda_chuva", "gc2": "guarda_chuva", "cr": "caracol", "cr2": "caracol", "ct": "canteiro", "ct2": "canteiro"}
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
        for nome in (s.get("characters") or {}):
            if nome not in e["cast"]:
                e["cast"][nome] = {"character": nome}
    for nome in [n for n, c in e["cast"].items() if c.get("character") in ("bia", "davi", "nina", "mateo")]:
        del e["cast"][nome]                              # a turma chibi não é do canal
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


if __name__ == "__main__":
    main()

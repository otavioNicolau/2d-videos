"""Roteiro PRÓPRIO do Short 42 "Segura, Papai!" (12/12, mesmo jeito dos Shorts 17–41).

O PAPAI (verde, bigode; adulto 1,3× as crianças) no quintal de casa: "segura, papai! lá vou eu!" — a criança no BRAÇO dele
(do lado da frente, nunca na frente do rosto) e ele JOGA PRO ALTO (`jogar_pro_alto` + `pegar`); "me joga pro alto, até o
céu!" — corte pro CÉU, subindo entre as nuvens; "me pegou!" — ele cai do alto direto no colo. Convite com o papai E a
mamãe; no fim, o papai cansado de tanto jogar (ofegante) e o Luisinho pedindo mais. Uma da dupla por plano; pés no chão;
joinha e botão ACIMA da cabeça, sem texto por cima.

Base: `toonstudio short laurinha/ep42-segura-papai --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/sh42_segura_papai.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "laurinha" / "ep42-segura-papai-short" / "episode.json"
CASA, CEU = "plano_casa_frente", "plano_ceu"
PA, MA = "papai", "mamae"
CX = 1300.0
LA, LU = "laurinha", "luisinho"
F = 0.85                           # plano com o papai: todo mundo encolhe junto pra caber (o vertical não abre a câmera)
CHAO = 930                         # o chão da frente da casa no vertical
ADULTO = round(1.3 * F, 3)         # adultos 1,3× as crianças (canal.json, 11/12)
KID = F
LADO = round(250 * F)                         # a criança no BRAÇO do papai, do lado da frente…
COLO = round(95 * F)                          # …com os pés nessa altura acima do chão
ALT = round(455 * F)                          # altura do pulo quando ele joga pro alto


def cam(*keys):
    out = []
    for i, k in enumerate(keys):
        t, x, z = k[:3]
        y = k[3] if len(k) > 3 else 544.0
        out.append({"t": round(t, 3), "x": x, "y": y, "zoom": z, **({"ease": "inout"} if i else {})})
    return out


def per(x, turn=0.15, y=CHAO, depth=1.0, acts=(), keys=(), expr="happy", z=3, **st):
    d = {"start": {"x": x, "y": y, "turn": turn, "expr": expr, "z": z, "depth": depth, **st}, "exposure": 1,
         "actions": [dict(a) for a in acts]}
    if keys:
        d["keys"] = list(keys)
    return d


def pa(x, acts=(), turn=0.25, **kw):
    kw.setdefault("expr", "joy")
    return per(x, turn=turn, depth=ADULTO, acts=acts, **kw)


def A(do, t, dur, **kw):
    return {"do": do, "t": round(t, 3), "dur": round(max(0.3, dur), 3), **kw}


def k(t, ease=None, **pose):
    d = {"t": round(max(0.0, t), 3), "pose": pose}
    if ease:
        d["ease"] = ease
    return d


def call(t, text, color):
    return [{"t": round(t, 2), "text": text, "dur": 1.3, "color": color, "y": 170}]


def joga(xp, t, d, quem=LU, voo=1.1, depois=()):
    """o papai em `xp` joga `quem` (no braço dele, à direita) pro alto em `t` e pega de volta."""
    p = pa(xp, acts=[A("jogar_pro_alto", t, 0.9), A("pegar", t + 0.9, d - t - 0.95, pega=round(voo - 0.7, 2))])
    c = per(xp + LADO, turn=-0.3, depth=KID, y=CHAO - COLO, z=5, expr="joy", acts=[A("jump", t, voo, height=ALT), *depois])
    return {PA: p, quem: c}


def nuvens(d, key="nv"):
    """as nuvens do céu passando pra BAIXO (quem sobe é a criança)."""
    out = {}
    for i, (x, y, dep, z, cara) in enumerate(((CX - 200, 250, 0.45, 1, 1.0), (CX + 210, 560, 0.5, 1, 1.0), (CX + 180, 1150, 0.3, 6, 0.0))):
        out[f"{key}{i}"] = {"start": {"x": x, "y": y, "z": z, "depth": dep}, "exposure": 1,
                            "keys": [k(0, "step", cara=cara, y=y - 180), k(d - 0.04, "linear", y=y + 480)]}
    return out


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 10, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)                                   # noqa: E731
    D = [s["duration"] for s in sc]
    P = {}
    XP = CX - 110                                                               # o papai um pouco à esquerda, a criança no braço

    # 1 "Segura, papai! Lá vou eu!" — o Luisinho no braço do papai… e ele JOGA PRO ALTO
    tj = loc(0, 2.32) - 0.15
    P[0] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[0], CX, 1.808)),
                chars=joga(XP, tj, D[0], depois=()), props={}, sing=LU, calls=call(0.25, "SEGURA, PAPAI!", "verde"))
    # 2 "Me joga pro alto, até o céu!" — a Laurinha sobe pelo CÉU, passando as nuvens
    P[1] = dict(bg=CEU, cam=cam((0, CX, 1.808), (D[1], CX, 1.808)),
                chars={LA: per(CX - 40, turn=0.1, y=1700, z=4, expr="joy", acts=[A("fly", 0.1, D[1] * 0.75, to_x=CX + 20, to_y=990)])},
                props=nuvens(D[1]), sing=LA, fx=["estrelas"], calls=call(loc(1, 5.48), "ATÉ O CÉU!", "azul"))
    # 3 "Segura, papai! Lá vou eu!" — agora a Laurinha no braço do papai, pro alto
    tj = loc(2, 9.38) - 0.15
    P[2] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[2], CX, 1.808)),
                chars=joga(XP, tj, D[2], quem=LA), props={}, sing=LA, calls=call(0.25, "SEGURA, PAPAI!", "verde"))
    # 4 "Zum, zum! Me pegou! Valeu!" — o Luisinho cai do alto direto no colo; abraço
    tp = loc(3, 12.10)
    P[3] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[3], CX, 1.808)),
                chars={PA: pa(XP, acts=[A("pegar", 0.0, D[3] - 0.05, pega=round(tp, 2))]),
                       LU: per(XP + LADO, turn=-0.3, depth=KID, y=-300, z=5, acts=[A("abraco", tp + 0.5, D[3] - tp - 0.55)],
                               keys=[k(0, "step"), k(tp, "in", y=float(CHAO - COLO)), k(tp + 0.12, "out", squash=0.8),
                                     k(tp + 0.35, "back", squash=1.0)])},
                props={}, sing=LU, calls=call(0.05, "ZUM, ZUM!", "amarelo") + call(tp + 0.1, "ME PEGOU!", "verde"))
    # 5 "Seu papai te joga pro alto?" — close: o Luisinho pergunta pra criança
    P[4] = dict(bg=CASA, cam=cam((0, CX, 1.95, 580), (D[4], CX, 2.05, 580)),
                chars={LU: per(CX, acts=[A("apontar_camera", 0.1, D[4] - 0.15)])}, props={}, sing=LU,
                calls=call(0.1, "E O SEU PAPAI?", "verde"))
    # 6 "Dá um joinha!" — o papai com o JOINHA acima da cabeça
    P[5] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[5], CX, 1.808)), chars={PA: pa(CX, acts=[A("bacana", 0.1, D[5] - 0.15)], turn=0.15)},
                props={"joinha": {"start": {"x": CX, "y": 190, "z": 4, "depth": 0.6}, "exposure": 1,
                                  "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}, sing=None, fx=["estrelas"], calls=[])
    # 7 "Chama o papai e a mamãe" — os dois acenando na porta de casa
    P[6] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)),
                chars={PA: pa(CX - 135, acts=[A("wave", 0.15, D[6] - 0.2)], turn=0.3),
                       MA: per(CX + 135, -0.3, depth=ADULTO, acts=[A("wave", 0.3, D[6] - 0.35)])},
                props={}, sing=None, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 8 "Pra se inscrever no canal! Zum, zum!" — o botão é clicado e a Laurinha faz o ZUM
    tc, z1 = loc(7, 21.54), loc(7, 23.18)
    P[7] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)),
                chars={LA: per(CX, acts=[A("point", 0.2, z1 - 0.35), A("zum", z1 - 0.1, D[7] - z1 + 0.05)])},
                props={"botao": {"start": {"x": CX, "y": 260, "z": 4, "depth": 0.55}, "exposure": 1,
                                 "keys": [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0), k(tc, "out", aperta=1.0),
                                          k(tc + 0.3, "in", aperta=0.0), k(z1, "out", aperta=1.0), k(z1 + 0.3, "in", aperta=0.0)]}},
                sing=LA, fx=["coracoes"], calls=[])
    # 9 "Segura, papai! Tchau! Zum, zum!" — mais um pro alto; de volta no braço, TCHAU e o ZUM
    tt, tz = loc(8, 26.22), loc(8, 26.64)
    P[8] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[8], CX, 1.808)),
                chars=joga(XP, 0.1, D[8], depois=(A("wave", tt, tz - tt - 0.02), A("zum", tz, D[8] - tz - 0.05))),
                props={}, sing=LU, calls=call(tt, "TCHAU!", "amarelo"))
    # 10 (fim instrumental) — o papai cansado de tanto jogar (ofegante)… e o Luisinho pede MAIS
    P[9] = dict(bg=CASA, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={PA: pa(CX - 120, acts=[A("ofegante", 0.1, D[9] - 0.15)], turn=0.3, expr="neutral"),
                       LU: per(CX + 150, turn=-0.3, depth=KID, acts=[A("bounce", 0.2, 1.6), A("laugh", 1.9, D[9] - 1.95)])},
                props={}, sing=None, calls=call(0.6, "DE NOVO, PAPAI!", "verde"))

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
    for s in sc:
        for nome in (s.get("props") or {}):
            if nome not in e["cast"] and nome.startswith("nv"):
                e["cast"][nome] = {"character": "nuvem"}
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

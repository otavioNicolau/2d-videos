"""Roteiro PRÓPRIO do Short 14 "Dança do Esqueletinho!" (02/12, mesmo jeito dos Shorts da Fofolucos 09–13).

A FESTA DO PIJAMA: cada frase um monstrinho de PIJAMA DE OSSINHOS (canais `ossinhos`/`brilho_osso`) dança a dança do
esqueletinho (estilo `esqueleto`) — no escuro (`mon_pijama_escuro`) os ossinhos brilham, com a luz acesa (`mon_pijama`)
aparece o pijama; o "rawr! treme todo, tremidinho!" de pertinho; no fim o Zuzu espia de trás do sofá e o Gogo brilhando
fecha com o RAWR. Monstrinhos inteiros no quadro; sem texto por cima do joinha/botão; nunca "monstro".

Base: `toonstudio short fofolucos/ep14-danca-do-esqueletinho --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/shfo14_danca_do_esqueletinho.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "fofolucos" / "ep14-danca-do-esqueletinho-short" / "episode.json"
PIJ, ESC, SOMB, COZ, VILA = "mon_pijama", "mon_pijama_escuro", "mon_sombras", "mon_cozinha", "mon_vila"
CX = 1300.0
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"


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




def botao(d, aperta=(), z=4):
    ks = [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0)]
    for t in aperta:
        ks += [k(t, "out", aperta=1.0), k(t + 0.3, "in", aperta=0.0)]
    return {"botao": {"start": {"x": CX, "y": 300, "z": z, "depth": 0.55}, "exposure": 1, "keys": ks}}


def joinha():
    return {"joinha": {"start": {"x": CX, "y": 330, "z": 4, "depth": 0.6}, "exposure": 1,
                       "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}


def fecha(e, sc, P, ELENCO):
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
            if nome not in e["cast"] and nome in ELENCO:
                e["cast"][nome] = {"character": ELENCO[nome]}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short)")


def preparo(n_planos):
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == n_planos, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    return e, sc, (lambda i, tg: round(tg - ini[i], 3)), [s["duration"] for s in sc]

def esq(x, acts, glow=False, **kw):
    """monstrinho de PIJAMA DE OSSINHOS (no escuro os ossinhos brilham)."""
    return per(x, acts=acts, ossinhos=1.0, brilho_osso=1.0 if glow else 0.0, **kw)


def lanterna(d, x, key="lt"):
    return {key: {"start": {"x": x, "y": 1000, "z": 4, "depth": 0.4}, "exposure": 1,
                  "keys": [k(0, "step", liga=1.0, dir=0.45), k(d - 0.04, "linear", dir=0.52)]}}


def pipocas(d):
    return {f"pp{j}": {"start": {"x": x, "y": 520, "z": 5, "depth": 0.35}, "exposure": 1,
                       "keys": [k(0, "step", cara=1.0, tam=1.0, gira=0.0, pulo=0.0), k(0.3 + 0.6 * j, "out", pulo=1.0),
                                k(0.7 + 0.6 * j, "in", pulo=0.0), k(d - 0.04, "linear", gira=1.0)]}
            for j, x in enumerate((CX - 220, CX + 220))}


def sofa(d):
    return {"sofa": {"start": {"x": CX, "y": 1000, "z": 4, "depth": 0.42}, "exposure": 1, "keys": [k(0, "step")]}}


def main() -> None:
    e, sc, loc, D = preparo(15)
    P = {}
    E = lambda t, d: A("dance", t, d, style="esqueleto")                       # noqa: E731
    # 1 "Dança do esqueletinho!" — no escuro, o GOGO de ossinhos brilhando
    P[0] = dict(bg=ESC, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)), chars={GO: esq(CX, [E(0.0, D[0] - 0.05)], glow=True)},
                props={}, sing=GO, fx=["estrelas"], calls=call(loc(0, 0.133), "DANÇA DO ESQUELETINHO!", "verde"))
    # 2 "Balança, balança o ossinho!" — luz acesa: o BILU de pijama balança os braços soltinhos
    P[1] = dict(bg=PIJ, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)), chars={BI: esq(CX, [A("dance", 0.0, D[1] - 0.05, style="pendulo")])},
                props={}, sing=BI, calls=call(0.1, "BALANÇA O OSSINHO!", "rosa"))
    # 3 "Dança do esqueletinho!" — a MIMI brilhando no escuro
    P[2] = dict(bg=ESC, cam=cam((0, CX, 1.808), (D[2], CX, 1.9)), chars={MI: esq(CX, [E(0.0, D[2] - 0.05)], glow=True)},
                props={}, sing=MI, fx=["estrelas"], calls=call(0.1, "DANÇA DO ESQUELETINHO!", "verde"))
    # 4 "Rawr! Treme todo, tremidinho!" — o ZUZU de pijama: RAWR… e treme todo
    tr = max(0.05, loc(3, 10.333))
    P[3] = dict(bg=PIJ, cam=cam((0, CX, 1.95, 580), (D[3], CX, 2.05, 580)),
                chars={ZU: esq(CX, [A("rawr", tr, 1.0), A("dance", tr + 1.05, D[3] - tr - 1.1, style="treme")])},
                props={}, sing=ZU, calls=call(tr, "RAWR! TREME TODO!", "vermelho"))
    # 5 "Dança do esqueletinho!" — o NHOQUE na luz da lanterna
    P[4] = dict(bg=SOMB, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)), chars={NH: esq(CX - 60, [E(0.0, D[4] - 0.05)], glow=True, turn=0.2)},
                props=lanterna(D[4], CX + 220), sing=NH, calls=call(0.1, "DANÇA DO ESQUELETINHO!", "verde"))
    # 6 "Balança, balança o ossinho!" — close no TECO brilhando
    P[5] = dict(bg=ESC, cam=cam((0, CX, 1.95, 580), (D[5], CX, 2.05, 580)),
                chars={TE: esq(CX, [A("dance", 0.0, D[5] - 0.05, style="pendulo")], glow=True)}, props={}, sing=TE,
                calls=call(0.1, "BALANÇA, BALANÇA O OSSINHO!", "rosa"))
    # 7 "Dança do esqueletinho!" — na cozinha, o Gogo de pijama e a pipoca da festa
    P[6] = dict(bg=COZ, cam=cam((0, CX, 1.808), (D[6], CX, 1.9)), chars={GO: esq(CX, [E(0.0, D[6] - 0.05)])},
                props=pipocas(D[6]), sing=GO, calls=call(0.1, "DANÇA DO ESQUELETINHO!", "verde"))
    # 8 "Rawr! Treme todo, tremidinho!" — o BILU brilhando: RAWR e treme
    tr = max(0.05, loc(7, 24.133))
    P[7] = dict(bg=ESC, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={BI: esq(CX, [A("rawr", tr, 1.0), A("dance", tr + 1.05, D[7] - tr - 1.1, style="treme")], glow=True)},
                props={}, sing=BI, fx=["estrelas"], calls=call(tr, "RAWR! TREME TODO, TREMIDINHO!", "roxo"))
    # 9 "E você? Balança o ossinho?" — close no Gogo falando com a criança… e balança
    tb = loc(8, 30.053)
    P[8] = dict(bg=PIJ, cam=cam((0, CX, 1.95, 580), (D[8], CX, 2.05, 580)),
                chars={GO: esq(CX, [A("apontar_camera", 0.1, tb - 0.15), A("dance", tb, D[8] - tb - 0.05, style="pendulo")])},
                props={}, sing=GO, calls=call(0.1, "E VOCÊ?", "rosa"))
    # 10 "Dá um joinha!" — o Nhoque de pijama com o JOINHA acima da cabeça
    P[9] = dict(bg=PIJ, cam=cam((0, CX, 1.808), (D[9], CX, 1.808)), chars={NH: esq(CX, [A("bacana", 0.1, D[9] - 0.15)])},
                props=joinha(), sing=NH, fx=["estrelas"], calls=[])
    # 11 "Chama o papai e a mamãe" — na Vila o Teco aponta e a Mimi de pijama acena
    P[10] = dict(bg=VILA, cam=cam((0, CX, 1.808), (D[10], CX, 1.808)),
                 chars={TE: per(CX - 130, 0.3, acts=[A("point", 0.2, D[10] - 0.25)]), MI: esq(CX + 140, [A("wave", 0.3, D[10] - 0.35)], turn=-0.3)},
                 props={}, sing=TE, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 12 "Pra se inscrever no canal! Rawr!" — o botão é clicado e o Gogo faz o RAWR
    tc, tr = loc(11, 37.6), D[11] - 1.1
    P[11] = dict(bg=PIJ, cam=cam((0, CX, 1.808), (D[11], CX, 1.9)),
                 chars={GO: esq(CX, [A("point", 0.2, tr - 0.3), A("rawr", tr, D[11] - tr - 0.05)])},
                 props=botao(D[11], aperta=(tc,)), sing=GO, fx=["coracoes"], calls=[])
    # 13 (instrumental) — no escuro, o Zuzu espia de trás do sofá… e ri do Gogo brilhando
    P[12] = dict(bg=ESC, cam=cam((0, CX, 1.808), (D[12], CX, 1.9)),
                 chars={ZU: per(CX, y=1000, z=2, depth=0.85, expr="scared", acts=[A("look_around", 0.1, 1.6), A("laugh", 1.8, D[12] - 1.85)])},
                 props=sofa(D[12]), sing=None, calls=call(0.2, "QUEM ESTÁ AÍ?", "laranja"))
    # 14 "Fofolucos! Tchau! Rawr!" — o Teco, o Gogo e a Mimi de pijama dão TCHAU
    tt = loc(13, 43.593)
    P[13] = dict(bg=PIJ, cam=cam((0, CX, 1.808), (D[13], CX, 1.9)),
                 chars={TE: esq(CX - 185, [A("wave", 0.1, D[13] - 0.15)], turn=0.3, y=960, depth=0.72, z=2),
                        GO: esq(CX, [A("wave", max(0.05, tt), D[13] - tt - 0.05)], depth=0.88),
                        MI: esq(CX + 185, [A("wave", 0.2, D[13] - 0.25)], turn=-0.3, y=960, depth=0.72, z=2)},
                 props={}, sing=GO, calls=call(0.05, "FOFOLUCOS! TCHAU!", "roxo"))
    # 15 "Rawr!" — o GOGO brilhando no escuro fecha com o RAWR
    tr = max(0.1, loc(14, 45.593))
    P[14] = dict(bg=ESC, cam=cam((0, CX, 1.95, 580), (D[14], CX, 2.05, 580)),
                 chars={GO: esq(CX, [A("rawr", tr, D[14] - tr - 0.05)], glow=True)}, props={}, sing=None, fx=["estrelas"],
                 calls=call(tr, "RAWR!", "vermelho"))
    fecha(e, sc, P, {"lt": "lanterna", "pp0": "pipoca", "pp1": "pipoca", "sofa": "sofa"})


if __name__ == "__main__":
    main()

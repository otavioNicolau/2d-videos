"""Roteiro PRÓPRIO do Short 11 "Dança da Múmia!" (02/12, mesmo jeito dos Shorts da Fofolucos 09–10).

FESTA À FANTASIA na Vila: o GOGO, enrolado no papel higiênico (canal `mumia`), faz a DANÇA DA MÚMIA — braço esticado pra
frente, anda durinho, RAWR; o NHOQUE imita; a MIMI pega o ROLO DE PAPEL e roda até virar múmia também; no fim o papel
prende no chão e o Gogo RODA feito pião e desenrola todinho (`mumia` 1→0). Festa, Vila, escola; monstrinhos inteiros no
quadro; sem texto por cima do joinha/botão; nunca "monstro".

Base: `toonstudio short fofolucos/ep11-danca-da-mumia --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/shfo11_danca_da_mumia.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "fofolucos" / "ep11-danca-da-mumia-short" / "episode.json"
FESTA, VILA, ESCOLA = "mon_festa", "mon_vila", "mon_escola"
CX = 1300.0
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
MAO = {"hand_n_x": -110, "hand_n_y": 20, "hand_n_bend": 0.5, "paw_n": 1}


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

def mu(v0, v1=None, t1=None):
    """a fantasia de papel (canal `mumia`): fixa em v0, ou indo de v0 a v1 até t1."""
    if v1 is None:
        return {"mumia": float(v0)}, ()
    return {"mumia": float(v0)}, (k(0, "step", mumia=float(v0)), k(t1, "inout", mumia=float(v1)))


def mumia(x, acts, v0=1.0, v1=None, t1=None, rolo=False, **kw):
    st, ks = mu(v0, v1, t1)
    if rolo:
        st.update({"holding": "rolo_papel", **MAO})
    return per(x, acts=acts, keys=ks, **st, **kw)


def baloes(d, j=0):
    return {f"bal{i}": {"start": {"x": (CX - 230, CX + 230)[(i + j) % 2], "y": 380 + 60 * i, "z": 0, "sem_contorno": 1.0, "depth": 0.4}, "exposure": 1,
                        "keys": [k(0, "step", cor=float((i + j) % 4), enche=1.0, balanco=0.0), k(d - 0.03, "linear", balanco=round(d, 1))]}
            for i in range(2)}


def main() -> None:
    e, sc, loc, D = preparo(12)
    P = {}
    M = lambda t, d: A("dance", t, d, style="mumia")
    # 1 "Dança da múmia!" — na festa à fantasia, o GOGO enrolado no papel faz a dança
    P[0] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)),
                chars={GO: mumia(CX, [M(0.0, D[0] - 0.05)])}, props=baloes(D[0]), sing=GO,
                calls=call(loc(0, 1.273), "DANÇA DA MÚMIA!", "roxo"))
    # 2 "Braço esticado, pra frente!" — o NHOQUE imita: braço esticado pra frente
    P[1] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={NH: per(CX, -0.1, acts=[M(0.0, D[1] - 0.05)])}, props=baloes(D[1], 1), sing=NH,
                calls=call(loc(1, 2.953), "BRAÇO ESTICADO!", "laranja"))
    # 3 "Dança da múmia! / Rawr! Anda durinho, gente!" — na Vila, o Gogo-múmia dá o RAWR e anda durinho
    tr = loc(2, 6.293)
    P[2] = dict(bg=VILA, cam=cam((0, CX, 1.808), (D[2], CX, 1.808)),
                chars={GO: mumia(CX - 90, [M(0.0, tr - 0.05), A("rawr", tr, 0.5), A("walk", tr + 0.5, D[2] - tr - 0.55, to_x=CX + 90)], turn=0.3)},
                props={}, sing=GO, calls=call(tr, "RAWR!", "vermelho") + call(loc(2, 6.753), "ANDA DURINHO!", "verde"))
    # 4 "Dança da múmia! / Braço esticado, pra frente!" — a MIMI pega o ROLO DE PAPEL e roda… vai virando múmia
    P[3] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[3], CX, 1.9)),
                chars={MI: mumia(CX, [A("dance", 0.0, D[3] - 0.05, style="roda")], v0=0.0, v1=0.85, t1=D[3] - 0.1, rolo=True)},
                props=baloes(D[3]), sing=MI, calls=call(0.2, "ROLO DE PAPEL!", "rosa"))
    # 5 "Dança da múmia! / Rawr! Anda durinho, gente!" — a Mimi-múmia dança… e RAWR!
    tr = loc(4, 13.822)
    P[4] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={MI: mumia(CX, [M(0.0, tr - 0.05), A("rawr", tr, D[4] - tr - 0.05)])},
                props=baloes(D[4], 1), sing=MI, calls=call(loc(4, 11.833), "DANÇA DA MÚMIA!", "roxo") + call(tr, "RAWR!", "vermelho"))
    # 6 "E você? Dança de múmia?" — close no Teco falando com a criança… e faz a dança
    td = loc(5, 17.193)
    P[5] = dict(bg=ESCOLA, cam=cam((0, CX, 1.95, 580), (D[5], CX, 2.05, 580)),
                chars={TE: per(CX, acts=[A("apontar_camera", 0.1, td - 0.15), M(td, D[5] - td - 0.05)])}, props={}, sing=TE,
                calls=call(0.1, "E VOCÊ?", "rosa"))
    # 7 "Dá um joinha!" — o Nhoque com o JOINHA acima da cabeça
    P[6] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[6], CX, 1.808)), chars={NH: per(CX, acts=[A("bacana", 0.1, D[6] - 0.15)])},
                props=joinha(), sing=NH, fx=["estrelas"], calls=[])
    # 8 "Chama o papai e a mamãe" — na Vila o Bilu aponta e a Mimi-múmia acena
    P[7] = dict(bg=VILA, cam=cam((0, CX, 1.808), (D[7], CX, 1.808)),
                chars={BI: per(CX - 130, 0.3, acts=[A("point", 0.2, D[7] - 0.25)]),
                       MI: mumia(CX + 140, [A("wave", 0.3, D[7] - 0.35)], turn=-0.3)},
                props={}, sing=BI, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 9 "Pra se inscrever no canal! Rawr!" — o botão é clicado e o Gogo-múmia faz o RAWR
    tc, tr = loc(8, 23.993), loc(8, 24.753)
    P[8] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[8], CX, 1.9)),
                chars={GO: mumia(CX, [A("point", 0.2, tr - 0.3), A("rawr", tr, D[8] - tr - 0.05)])},
                props=botao(D[8], aperta=(tc,)), sing=GO, fx=["coracoes"], calls=[])
    # 10 (instrumental) — o papel prende no chão: o Gogo RODA feito pião e DESENROLA todinho
    P[9] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[9], CX, 1.9)),
                chars={GO: mumia(CX, [A("dance", 0.0, D[9] - 0.05, style="roda")], v0=1.0, v1=0.0, t1=D[9] - 0.2)},
                props=baloes(D[9]), sing=None, fx=["estrelas"], calls=call(0.3, "RODA, RODA!", "laranja"))
    # 11 "Fofolucos! Tchau!" — o Teco, a Mimi-múmia e o Nhoque dão TCHAU
    tt = loc(10, 30.853)
    P[10] = dict(bg=FESTA, cam=cam((0, CX, 1.808), (D[10], CX, 1.9)),
                 chars={TE: per(CX - 185, 0.3, y=960, depth=0.72, z=2, acts=[A("wave", tt - 0.3, D[10] - tt + 0.25)]),
                        MI: mumia(CX, [M(0.0, tt - 0.05), A("wave", tt, D[10] - tt - 0.05)]),
                        NH: per(CX + 185, -0.3, y=960, depth=0.72, z=2, acts=[A("wave", tt - 0.2, D[10] - tt + 0.15)])},
                 props={}, sing=MI, calls=call(loc(10, 28.993), "FOFOLUCOS!", "roxo") + call(tt, "TCHAU!", "amarelo"))
    # 12 "Rawr!" — o Gogo, já sem papel, dá o RAWR final com o rolo na mão
    tr = max(0.1, loc(11, 32.513))
    P[11] = dict(bg=FESTA, cam=cam((0, CX, 1.9), (D[11], CX, 2.05)),
                 chars={GO: mumia(CX, [A("rawr", tr, 1.4), A("dance", tr + 1.45, D[11] - tr - 1.5, style="mumia")], v0=0.0, rolo=True)},
                 props=baloes(D[11], 1), sing=None, fx=["estrelas"], calls=call(tr, "RAWR!", "vermelho"))
    fecha(e, sc, P, {"bal0": "balao", "bal1": "balao"})


if __name__ == "__main__":
    main()

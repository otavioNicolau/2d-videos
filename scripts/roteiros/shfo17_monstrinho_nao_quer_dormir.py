"""Roteiro PRÓPRIO do Short 17 "Monstrinho Não Quer Dormir!" (12/12, mesmo jeito dos Shorts da Fofolucos 09–16).

O QUARTO DO ZUZU (sempre o mesmo: a CAMA com o cobertor na frente e o ABAJUR aceso do lado) no 3º refrão do clipe: TODO
MUNDO PULANDO no quarto. O Zuzu de PIJAMA pula na cama (o colchão afunda, o ursinho quica); a turma pula no tapete;
"rawr! só mais uma historinha!" com o LIVRINHO pra cima. Convite no próprio quarto (sem fundo gráfico); no fim a turma
boceja e dorme sentadinha (Zzz) e o Zuzu, na cama, faz o último "rawr" baixinho e DORME: boa noite. Closes do Zuzu em
BUSTO (o chifre alto corta no CABEÇA); quem está na cama fica atrás do cobertor; nunca "monstro".

Base: `toonstudio short fofolucos/ep17-monstrinho-nao-quer-dormir --partes "refrao#3" --ate fim` (tempos, áudio, legendas).
Rodar: PYTHONPATH=. .venv/bin/python scripts/roteiros/shfo17_monstrinho_nao_quer_dormir.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EP = ROOT / "projects" / "fofolucos" / "ep17-monstrinho-nao-quer-dormir-short" / "episode.json"
QZ = "mon_quarto_zuzu"                  # só o quarto da história (convites também, sem fundo gráfico)
CX = 1300.0
BI, TE, GO, MI, ZU, NH = "bilu", "teco", "gogo", "mimi", "zuzu", "nhoque"
BEAT = 60.0 / 136.0
CHAO = 990
CAMA_Y = 965                            # a cama e o cobertor (o Zuzu NA cama fica entre os dois: z 1 < 3 < 5)


def cam(*keys):
    out = []
    for i, k in enumerate(keys):
        t, x, z = k[:3]
        y = k[3] if len(k) > 3 else 544.0
        out.append({"t": round(t, 3), "x": x, "y": y, "zoom": z, **({"ease": "inout"} if i else {})})
    return out


def per(x, turn=0.15, y=CHAO, depth=1.0, acts=(), keys=(), expr="happy", z=6, **st):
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


def call(t, text, color, dur=1.3):
    return [{"t": round(t, 2), "text": text, "dur": dur, "color": color, "y": 170}]


PIJ = [k(0, "step", pijama=1.0)]


def zuzu(x=CX, acts=(), cama=False, **kw):
    """o Zuzu de PIJAMA; `cama` = em cima da cama (atrás do cobertor)."""
    if cama:
        kw.update(y=CAMA_Y - 110, depth=0.85, z=3)          # em pé no colchão: o corpo aparece acima do cobertor
    return per(x, acts=acts, keys=PIJ, **kw)


def P_(id_, x, y, depth, z, ks=None, **fixo):
    return {"start": {"x": x, "y": y, "z": z, "sem_contorno": 1.0, "depth": depth, **fixo}, "exposure": 1,
            **({"keys": sorted(ks, key=lambda q: q["t"])} if ks else {})}


def cama(d, x=CX, pulos=(), urso=False, abajur=True, key=""):
    """a cama + o cobertor (+ o ursinho quicando e o abajur aceso do lado); `pulos` = instantes dos saltos."""
    pc, pl, pu = [k(0, "step", pula=0.0)], [k(0, "step", arrumado=1.0)], [k(0, "step", pulo=0.0)]
    for t in pulos:
        pc += [k(t + 0.05, "out", pula=0.6), k(t + 0.3, "out", pula=-0.1), k(t + 0.76, "out", pula=1.0), k(t + 0.86, "out", pula=0.0)]
        pl += [k(t + 0.05, "out", arrumado=0.55), k(t + 0.4, "out", arrumado=0.85), k(t + 0.76, "out", arrumado=0.35),
               k(t + 0.86, "out", arrumado=0.9)]
        pu += [k(t + 0.18, "out", pulo=0.6), k(t + 0.42, "out", pulo=0.0)]
    out = {f"cm{key}": P_("cama", x, CAMA_Y, 0.8, 1, pc), f"lc{key}": P_("lencol", x, CAMA_Y + 5, 0.76, 5, pl)}
    if urso:
        out[f"ur{key}"] = P_("pelucia", x - 150, CAMA_Y - 90, 0.8, 4, pu)
    if abajur:
        out[f"ab{key}"] = P_("abajur", x + 270, CAMA_Y + 5, 0.72, 2, liga=1.0)
    return out


def zzz(d, x, y, lado=1.0, key="z"):
    return {key: P_("zzz", x, y, 0.8, 8, [k(0, "step", lado=lado, fase=0.0), k(d - 0.04, "linear", fase=round(d / 1.7, 2))])}


def pulos(t0, t1, passo=2 * BEAT):
    ts, t = [], t0
    while t + 0.9 <= t1:                                 # o último pulo termina dentro do plano (colchão incluso)
        ts.append(round(t, 3))
        t += passo
    return ts


def botao(d, aperta=(), y=300):
    ks = [k(0, escala=0.0, aperta=0.0), k(0.4, "back", escala=1.0)]
    for t in aperta:
        ks += [k(t, "out", aperta=1.0), k(t + 0.3, "in", aperta=0.0)]
    return {"botao": {"start": {"x": CX, "y": y, "z": 9, "depth": 0.55}, "exposure": 1, "keys": ks}}


def joinha():
    return {"joinha": {"start": {"x": CX, "y": 330, "z": 9, "depth": 0.6}, "exposure": 1,
                       "keys": [k(0, escala=0.0), k(0.3, "back", escala=1.0)]}}


def main() -> None:
    e = json.loads(EP.read_text())
    sc = e["scenes"]
    assert len(sc) == 15, f"base do Short mudou ({len(sc)} planos) — refazer os tempos deste roteiro"
    ini, t = [], 0.0
    for s in sc:
        ini.append(t)
        t += s["duration"]
    loc = lambda i, tg: round(tg - ini[i], 3)                                   # noqa: E731
    D = [s["duration"] for s in sc]
    P = {}
    NAO = lambda t=0.1: call(t, "MONSTRINHO NÃO QUER DORMIR!", "roxo")          # noqa: E731
    PULA = lambda t: call(t, "PULA, PULA NA CAMINHA!", "azul")                  # noqa: E731
    HIST = lambda t: call(t, "RAWR! SÓ MAIS UMA HISTORINHA!", "vermelho")       # noqa: E731

    def pula_cama(d, quem_k=None):
        """o Zuzu pulando na cama: um pulo a cada 2 tempos."""
        ts = pulos(0.05, d)
        return [A("jump", t, 0.8, height=150) for t in ts], ts

    # 1 "Monstrinho não quer dormir!" — o Zuzu de pijama PULANDO NA CAMA (o ursinho quica)
    acts, ts = pula_cama(D[0])
    P[0] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[0], CX, 1.9)), chars={ZU: zuzu(acts=acts, cama=True)},
                props=cama(D[0], pulos=ts, urso=True), sing=ZU, calls=NAO(loc(0, 0.25)))
    # 2 "Pula, pula na caminha!" — a Mimi pula no tapete, na frente da cama
    ts = pulos(0.05, D[1])
    P[1] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[1], CX, 1.9)),
                chars={MI: per(CX, acts=[A("jump", t, 0.8, height=150) for t in ts])}, props=cama(D[1], key="1"), sing=MI,
                fx=["estrelas"], calls=PULA(0.05))
    # 3 "Monstrinho não quer dormir!" — de pertinho (busto): o Zuzu dança o pulinho, nada de sono
    P[2] = dict(bg=QZ, cam=cam((0, CX, 1.95, 580), (D[2], CX, 2.05, 580)),
                chars={ZU: zuzu(acts=[A("dance", 0.0, D[2] - 0.05, style="pulinho")])}, props={}, sing=ZU, calls=NAO(loc(2, 3.79)))
    # 4 "Rawr! Só mais uma historinha!" — a Mimi: RAWR e o LIVRINHO pra cima
    tr = max(0.05, loc(3, 5.33))
    P[3] = dict(bg=QZ, cam=cam((0, CX, 1.95, 580), (D[3], CX, 2.05, 580)),
                chars={MI: per(CX, acts=[A("rawr", tr, 0.6), A("segurar", tr + 0.62, D[3] - tr - 0.67, item="livrinho", pose="alto")])},
                props={}, sing=MI, calls=HIST(tr))
    # 5 "Monstrinho não quer dormir!" — o Zuzu pula na cama de novo, o Bilu pula no tapete do lado
    acts, ts = pula_cama(D[4])
    P[4] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[4], CX, 1.9)),
                chars={ZU: zuzu(CX + 60, acts=acts, cama=True),
                       BI: per(CX - 150, 0.3, depth=0.85, acts=[A("jump", t + 0.2, 0.8, height=140) for t in ts])},
                props=cama(D[4], x=CX + 60, pulos=ts, urso=True, key="4"), sing=ZU, calls=NAO(loc(4, 7.33)))
    # 6 "Pula, pula na caminha!" — o Teco pula no tapete
    ts = pulos(0.05, D[5])
    P[5] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[5], CX, 1.9)),
                chars={TE: per(CX, acts=[A("jump", t, 0.8, height=150) for t in ts])}, props=cama(D[5], key="5"), sing=TE,
                fx=["estrelas"], calls=PULA(loc(5, 8.89)))
    # 7 "Monstrinho não quer dormir!" — o Gogo e o Nhoque dançam o pulinho no tapete
    P[6] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[6], CX, 1.9)),
                chars={GO: per(CX - 135, 0.3, depth=0.85, acts=[A("dance", 0.0, D[6] - 0.05, style="pulinho")]),
                       NH: per(CX + 135, -0.3, depth=0.85, acts=[A("dance", 0.1, D[6] - 0.15, style="pulinho")])},
                props=cama(D[6], key="6"), sing=GO, calls=NAO(loc(6, 10.93)))
    # 8 "Rawr! Só mais uma historinha!" — o Zuzu na cama: RAWR e o LIVRINHO pra cima
    tr = max(0.05, loc(7, 12.43))
    P[7] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[7], CX, 1.9)),
                chars={ZU: zuzu(acts=[A("rawr", tr, 0.6), A("segurar", tr + 0.62, D[7] - tr - 0.67, item="livrinho", pose="alto")],
                                cama=True)},
                props=cama(D[7], key="7"), sing=ZU, calls=HIST(tr))
    # 9 "E você? Dorme cedinho?" — o Zuzu fala com a criança… e boceja
    tb = loc(8, 16.35)
    P[8] = dict(bg=QZ, cam=cam((0, CX, 1.95, 580), (D[8], CX, 2.05, 580)),
                chars={ZU: zuzu(acts=[A("apontar_camera", 0.1, tb - 0.15), A("bocejar", tb, D[8] - tb - 0.05)])}, props={},
                sing=ZU, calls=call(0.1, "E VOCÊ? DORME CEDINHO?", "rosa"))
    # 10 "Dá um joinha!" — o Zuzu de pijama com o JOINHA acima da cabeça
    P[9] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[9], CX, 1.808)), chars={ZU: zuzu(acts=[A("bacana", 0.1, D[9] - 0.15)])},
                props=joinha(), sing=ZU, fx=["estrelas"], calls=[])
    # 11 "Chama o papai e a mamãe" — a Mimi aponta e o Gogo acena
    P[10] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[10], CX, 1.808)),
                 chars={MI: per(CX - 135, 0.3, depth=0.85, acts=[A("point", 0.2, D[10] - 0.25)]),
                        GO: per(CX + 135, -0.3, depth=0.85, acts=[A("wave", 0.3, D[10] - 0.35)])},
                 props={}, sing=MI, calls=call(0.2, "CHAMA O PAPAI E A MAMÃE!", "verde"))
    # 12 "Pra se inscrever no canal! Rawr!" — o botão é clicado e o Bilu faz o RAWR
    tc, tr = loc(11, 22.93), loc(11, 24.25)
    P[11] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[11], CX, 1.808)),
                 chars={BI: per(CX, acts=[A("point", 0.2, tr - 0.3), A("rawr", tr, D[11] - tr - 0.05)])},
                 props=botao(D[11], aperta=(max(0.6, tc), tr)), sing=BI, fx=["coracoes"], calls=[])
    # 13 (instrumental) — a turma boceja… e dorme sentadinha no tapete (Zzz)
    d12 = D[12]
    P[12] = dict(bg=QZ, cam=cam((0, CX, 1.808), (d12, CX, 1.9)),
                 chars={MI: per(CX - 140, 0.3, depth=0.85, acts=[A("bocejar", 0.1, 1.0), A("dormir", 1.15, d12 - 1.2, sentado=1, lado=1.0)]),
                        BI: per(CX + 140, -0.3, depth=0.85, acts=[A("bocejar", 0.3, 1.0), A("dormir", 1.35, d12 - 1.4, sentado=1, lado=-1.0)])},
                 props={**zzz(d12, CX - 90, 640, key="za"), **zzz(d12, CX + 190, 640, lado=-1.0, key="zb")}, sing=None,
                 calls=call(0.3, "QUE SONINHO…", "roxo"))
    # 14 "Fofolucos!" — o Zuzu, de pijama e com o ursinho, acena… e boceja
    tf = loc(13, 28.02)
    P[13] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[13], CX, 1.9)),
                 chars={ZU: zuzu(acts=[A("wave", tf, 1.3), A("bocejar", tf + 1.35, D[13] - tf - 1.4)], holding="ursinho",
                                 hand_n_x=-110, hand_n_y=20, hand_n_bend=0.5, paw_n=1)},
                 props=cama(D[13], abajur=True, key="13"), sing=ZU, calls=call(tf, "FOFOLUCOS!", "roxo"))
    # 15 "Boa noite! Rawr!" — na cama, o último RAWR baixinho… e ele DORME (Zzz)
    tr = loc(14, 31.24)
    P[14] = dict(bg=QZ, cam=cam((0, CX, 1.808), (D[14], CX, 1.95, 580)),
                 chars={ZU: zuzu(acts=[A("rawr", tr, 0.6), A("dormir", tr + 0.65, D[14] - tr - 0.7, lado=1.0)], cama=True)},
                 props={**cama(D[14], key="14"), **zzz(D[14], CX + 40, 600, key="zf")}, sing=ZU,
                 calls=call(0.05, "BOA NOITE!", "roxo", dur=round(tr - 0.1, 2)) + call(tr, "RAWR!", "vermelho"))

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
    TIPO = {"cm": "cama", "lc": "lencol", "ur": "pelucia", "ab": "abajur", "z": "zzz"}
    usados = {n for s in sc for n in list(s["characters"]) + list(s.get("props") or {})}
    e["cast"] = {n: c for n, c in e["cast"].items() if n in usados}           # a base trazia gente de fora (dupla da Laurinha)
    for n in usados:
        if n not in e["cast"]:
            if n in (BI, TE, GO, MI, ZU, NH):
                e["cast"][n] = {"character": n}
            elif n in ("joinha",):
                e["cast"][n] = {"character": "joinha"}
            elif n == "botao":
                e["cast"][n] = {"character": "botao_inscrever"}
            else:
                e["cast"][n] = {"character": next((v for p_, v in TIPO.items() if n.startswith(p_)), n)}
    e["approval"]["storyboard"] = False
    EP.write_text(json.dumps(e, ensure_ascii=False, indent=2))
    print(f"{EP.relative_to(ROOT)}: {len(sc)} planos reescritos (roteiro próprio do Short) · elenco: {sorted(e['cast'])}")


if __name__ == "__main__":
    main()

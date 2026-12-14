"""Ações de ATUAÇÃO (ilustram a letra): segurar, beber, comer, espreguiçar, abrir a janela, pentear, guardar…

Princípio (análise da referência, ADR-0016): o personagem quase parado, com UM gesto claro por verso, de frente para a
câmera; o movimento do clipe vem do corte a cada verso e do objeto em cena. Sem pulos e sem giro do corpo.
Coordenadas das mãos como no resto da biblioteca: x positivo = para a frente do personagem; y negativo = para cima.
"""
from __future__ import annotations

from ..characters.base import expression
from .library import ActionResult, action

REST = {"hand_n_x": -55, "hand_n_y": 75, "hand_n_bend": 0.3, "paw_n": 0, "hand_f_x": 55, "hand_f_y": 75, "hand_f_bend": -0.3,
        "paw_f": 0}
HOLD_SIDE = {"hand_n_x": -110, "hand_n_y": 20, "hand_n_bend": 0.5, "paw_n": 1}       # objeto ao lado do corpo, bem visível
AT_MOUTH = {"hand_n_x": 50, "hand_n_y": -95, "hand_n_bend": 0.7, "paw_n": 1}


def _d(a, default):
    return float(a.get("dur", default))


@action("segurar", "acting", "Pega/mostra um objeto na mão (copo_leite, banana, pente, garrafinha, carrinho, sombrinha…).",
        {"item": "objeto", "pose": "lado|alto"})
def segurar(char, st, a):
    pose = dict(HOLD_SIDE)
    if a.get("pose") == "alto":
        pose.update({"hand_n_x": -70, "hand_n_y": -40})
    return ActionResult(keys=[(0.0, {"holding": a.get("item", "")}, "step"), (0.0, {}, "step"),
                              (0.25, pose, "back")], dur=0.3, ex=1)


@action("beber", "acting", "Leva o copo à boca, bebe e fica com bigodinho de leite (com `item` = limonada/suco: bebe pelo "
        "canudinho, sem bigode).", {"dur": "s", "item": "copo_leite|limonada|suco"})
def beber(char, st, a):
    d = _d(a, 1.6)
    item = a.get("item", "copo_leite")
    if item != "copo_leite":                                   # 27: limonada de canudinho → sorriso de volta
        return ActionResult(keys=[
            (0.0, {"holding": item, **HOLD_SIDE}, "step"),
            (0.3, {**AT_MOUTH, "lid": 0.6, "mouth": "B"}, "inout"),
            (d * 0.75, {"lid": 0.8}, "inout"),
            (d, {**HOLD_SIDE, "lid": 0.0, "mouth": "X", **expression("joy")}, "back")], dur=d, ex=1)
    return ActionResult(keys=[
        (0.0, {"holding": "copo_leite", **HOLD_SIDE}, "step"),
        (0.3, {**AT_MOUTH, "head_tilt": -0.12, "lid": 0.55, "mouth": "B"}, "inout"),
        (d * 0.75, {"head_tilt": -0.18, "lid": 0.7}, "inout"),
        (d * 0.8, {"holding": "copo_vazio", "bigode": 1.0}, "step"),
        (d, {**HOLD_SIDE, "head_tilt": 0.0, "lid": 0.0, "mouth": "X", **expression("joy")}, "back")], dur=d, ex=1)


@action("comer", "acting", "Morde a banana duas vezes e mastiga feliz.", {"dur": "s", "item": "banana"})
def comer(char, st, a):
    d = _d(a, 1.8)
    item = a.get("item", "banana")
    keys = [(0.0, {"holding": item, **HOLD_SIDE}, "step"),
            (0.25, {**AT_MOUTH, "mouth": "D"}, "inout"),
            (0.4, {"mouth": "X", "holding": {"banana": "banana_mordida", "pao_queijo": "pao_queijo_mordido", "biscoito": "biscoito_mordido"}.get(item, item)}, "step"),
            (0.6, {**HOLD_SIDE}, "inout")]
    t = 0.6
    while t < d - 0.15:                                    # mastiga
        t += 0.15
        keys.append((t, {"mouth": "B" if int(t / 0.15) % 2 else "X", "head_dy": 3 if int(t / 0.15) % 2 else 0}, "step"))
    keys.append((d, {"mouth": "X", "head_dy": 0, **expression("joy")}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("espreguicar", "acting", "Acordando: braços para cima, bocejo de olhos fechados, depois sorriso.", {"dur": "s"})
def espreguicar(char, st, a):
    d = _d(a, 1.6)
    return ActionResult(keys=[
        (0.0, {}, "step"),
        (0.35, {"hand_n_x": -125, "hand_n_y": -125, "hand_n_bend": 0.4, "paw_n": 3, "hand_f_x": 125, "hand_f_y": -125,
                "hand_f_bend": -0.4, "paw_f": 3, "lid": 1.0, "mouth": "D", "squash": 1.05, "head_tilt": 0.1}, "inout"),
        (d * 0.65, {"head_tilt": -0.1, "squash": 1.06}, "inout"),
        (d, {**REST, "lid": 0.0, "mouth": "X", "squash": 1.0, "head_tilt": 0.0, **expression("joy")}, "back")], dur=d, ex=1)


@action("acordar", "acting", "Abre os olhos devagar (pisca) e sorri.", {"dur": "s"})
def acordar(char, st, a):
    d = _d(a, 1.0)
    return ActionResult(keys=[(0.0, {"lid": 1.0, "mouth": "X"}, "step"), (d * 0.4, {"lid": 0.45}, "inout"),
                              (d * 0.55, {"lid": 1.0}, "step"), (d * 0.7, {"lid": 0.0, "brow_y": 0.8}, "out"),
                              (d, {**expression("happy")}, "inout")], dur=d, ex=1)


@action("empurrar", "acting", "Empurra para a frente com as duas mãos (abrir a janela, a porta).", {"dur": "s"})
def empurrar(char, st, a):
    d = _d(a, 0.9)
    return ActionResult(keys=[
        (0.0, {}, "step"),
        (0.2, {"hand_n_x": 30, "hand_n_y": 20, "hand_f_x": 30, "hand_f_y": 20, "lean": -0.05}, "inout"),     # antecipa
        (0.4, {"hand_n_x": 125, "hand_n_y": -50, "hand_n_bend": 0.1, "paw_n": 3, "hand_f_x": 125, "hand_f_y": -50,
               "hand_f_bend": -0.1, "paw_f": 3, "lean": 0.12}, "back"),
        (d, {"lean": 0.04, **expression("joy")}, "inout")], dur=d, ex=1)


@action("ajeitar_laco", "acting", "Mão na cabeça ajeitando o laço, com carinha satisfeita.", {"dur": "s"})
def ajeitar_laco(char, st, a):
    d = _d(a, 1.4)
    keys = [(0.0, {}, "step"), (0.3, {"hand_n_x": -80, "hand_n_y": -160, "hand_n_bend": 0.6, "paw_n": 1, "head_tilt": 0.12,
                                       "eyes_happy": 1.0}, "inout")]
    t = 0.3
    while t < d - 0.3:
        t += 0.2
        keys.append((t, {"hand_n_x": -80 + (12 if int(t / 0.2) % 2 else -8)}, "inout"))
    keys.append((d, {**REST, "head_tilt": 0.0, "eyes_happy": 0.0, **expression("joy")}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("bacana", "acting", "Pose 'bacana!': mão na cintura, outra com polegar para cima, olhinhos felizes.", {"dur": "s"})
def bacana(char, st, a):
    d = _d(a, 1.2)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.25, {"hand_f_x": 110, "hand_f_y": -70, "hand_f_bend": -0.4, "paw_f": 1, "hand_n_x": 10,
                                      "hand_n_y": 40, "hand_n_bend": 0.9, "paw_n": 1, "eyes_happy": 1.0, "mouth": "D",
                                      "head_tilt": -0.1}, "back"),
                              (d, {"head_tilt": -0.06}, "inout")], dur=d, ex=1)


@action("pentear", "acting", "Penteia o topete/cabeça com o pente (o topete balança).", {"dur": "s"})
def pentear(char, st, a):
    d = _d(a, 1.6)
    keys = [(0.0, {"holding": "pente"}, "step"), (0.25, {"hand_n_x": -95, "hand_n_y": -150, "hand_n_bend": 0.5, "paw_n": 1}, "inout")]
    t = 0.25
    while t < d - 0.25:
        t += 0.22
        on = int(t / 0.22) % 2
        keys.append((t, {"hand_n_x": -70 if on else -110, "hand_n_y": -165 if on else -140, "hair_bounce": 1.0 if on else -1.0},
                     "inout"))
    keys.append((d, {"hand_n_x": -105, "hand_n_y": 35, "hair_bounce": 0.0, **expression("joy")}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("puxar", "acting", "Puxa algo com as duas mãos (arrumar o lençol).", {"dur": "s"})
def puxar(char, st, a):
    d = _d(a, 1.2)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.3, {"hand_n_x": 60, "hand_n_y": 110, "hand_f_x": 60, "hand_f_y": 110, "paw_n": 1, "paw_f": 1,
                                     "lean": 0.12}, "inout"),
                              (d * 0.8, {"hand_n_x": 20, "hand_n_y": 10, "hand_f_x": 20, "hand_f_y": 10, "lean": -0.05}, "inout"),
                              (d, {**REST, "lean": 0.0, **expression("happy")}, "back")], dur=d, ex=1)


@action("guardar", "acting", "Abaixa e solta o objeto da mão (guardar o carrinho na caixa).", {"dur": "s"})
def guardar(char, st, a):
    d = _d(a, 1.0)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.35, {"hand_n_x": 90, "hand_n_y": 95, "hand_n_bend": 0.2, "lean": 0.15}, "inout"),
                              (0.5, {"holding": "", "paw_n": 3}, "step"),
                              (d, {**REST, "lean": 0.0, **expression("happy")}, "back")], dur=d, ex=1)


@action("enfiar", "acting", "AGACHA e ENFIA o objeto debaixo da cama (Laurinha 43): abaixa com o braço lá embaixo, dá o "
        "empurrão pra dentro, solta e levanta rindo. Mais legível que `guardar` (que é só um gesto curto).", {"dur": "s"})
def enfiar(char, st, a):
    d = max(1.0, _d(a, 1.3))
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.25, {"squash": 0.9, "body_y": 18, "lean": 0.22, "hand_n_x": 110, "hand_n_y": 115, "hand_n_bend": 0.2,
                                      "hand_f_x": 55, "hand_f_y": 70, "hand_f_bend": -0.3, "mouth": "B", "brow_y": -0.3}, "inout"),
                              (0.45, {"hand_n_x": 165, "hand_n_y": 120, "lean": 0.28}, "back"),          # o empurrão pra dentro
                              (0.5, {"holding": "", "paw_n": 3}, "step"),
                              (d * 0.72, {"squash": 0.92, "body_y": 14, "lean": 0.2}, "inout"),          # segura a pose agachada
                              (d, {**REST, "squash": 1.0, "body_y": 0, "lean": 0.0, "brow_y": 0.0, **expression("joy")}, "back")],
                        dur=d, ex=1)


@action("por_mochila", "acting", "Põe a mochila nas costas (alças) e fica pronto.", {"dur": "s"})
def por_mochila(char, st, a):
    d = _d(a, 1.0)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.3, {"hand_n_x": -20, "hand_n_y": -60, "hand_f_x": 20, "hand_f_y": -60, "paw_n": 1, "paw_f": 1}, "inout"),
                              (0.5, {"mochila": 1.0}, "step"),
                              (d, {"hand_n_x": -20, "hand_n_y": 0, "hand_f_x": 20, "hand_f_y": 0, **expression("joy")}, "back")],
                        dur=d, ex=1)


@action("pensar", "acting", "Mão no queixo, olhando para cima, curioso.", {"dur": "s"})
def pensar(char, st, a):
    d = _d(a, 1.4)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.3, {"hand_n_x": 45, "hand_n_y": -70, "hand_n_bend": 0.8, "paw_n": 1, "head_tilt": 0.07,
                                     "look_y": -0.75, "look_x": 0.85, "brow_y": 0.9, "mouth": "F"}, "inout"),
                              (d, {"head_tilt": 0.1}, "inout")], dur=d, ex=1)   # 20/11: cabeça menos torta + olhar claro (não fica vesgo)


@action("cheguei", "acting", "Pose de chegada 'Cheguei!': braços abertos para cima, sorrisão.", {"dur": "s"})
def cheguei(char, st, a):
    d = _d(a, 1.0)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.12, {"hand_n_x": 0, "hand_n_y": 40, "hand_f_x": 0, "hand_f_y": 40, "squash": 0.96}, "out"),
                              (0.32, {"hand_n_x": -135, "hand_n_y": -135, "hand_n_bend": 0.5, "paw_n": 3, "hand_f_x": 135,
                                      "hand_f_y": -135, "hand_f_bend": -0.5, "paw_f": 3, "squash": 1.03, **expression("joy"),
                                      "mouth": "D"}, "back"),
                              (d, {"squash": 1.0}, "inout")], dur=d, ex=1)


@action("apontar_camera", "acting", "Aponta para quem está assistindo (\"Bora, turminha!\").", {"dur": "s"})
def apontar_camera(char, st, a):
    d = _d(a, 1.0)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.2, {"hand_f_x": 70, "hand_f_y": -30, "hand_f_bend": -0.1, "paw_f": 2, "lean": 0.06,
                                     **expression("joy"), "mouth": "D"}, "back"),
                              (d, {"lean": 0.02}, "inout")], dur=d, ex=1)


@action("lavar_maos", "acting", "Esfrega as mãos na frente do corpo (lavando com espuma), carinha feliz.", {"dur": "s"})
def lavar_maos(char, st, a):
    d = _d(a, 1.6)
    keys = [(0.0, {}, "step"), (0.25, {"hand_n_x": 30, "hand_n_y": 30, "hand_f_x": 30, "hand_f_y": 30, "hand_n_bend": 0.9,
                                        "hand_f_bend": -0.9, "paw_n": 1, "paw_f": 1, "eyes_happy": 1.0, "head_tilt": 0.1}, "inout")]
    t, k = 0.25, 0
    while t < d - 0.15:
        t += 0.14
        k += 1
        keys.append((t, {"hand_n_x": 30 + (16 if k % 2 else -12), "hand_f_x": 30 + (-12 if k % 2 else 16),
                         "hand_n_y": 30 + (6 if k % 2 else -4), "hand_f_y": 30 + (-4 if k % 2 else 6)}, "inout"))
    keys.append((d, {**REST, "eyes_happy": 0.0, "head_tilt": 0.0, **expression("joy")}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("ofegante", "acting", "Chegou correndo: respira rápido, suadinha, mãos nos joelhos.", {"dur": "s"})
def ofegante(char, st, a):
    d = _d(a, 1.4)
    keys = [(0.0, {"suor": 1.0, "hand_n_x": 30, "hand_n_y": 100, "hand_f_x": 30, "hand_f_y": 100, "lean": 0.12,
                   "mouth": "D", "lid": 0.35}, "step")]
    t, k = 0.0, 0
    while t < d - 0.1:
        t += 0.18
        k += 1
        keys.append((t, {"body_y": 6 if k % 2 else 0, "mouth": "D" if k % 2 else "C"}, "inout"))
    keys.append((d, {"lean": 0.0, "body_y": 0, "lid": 0.0, **REST}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("entregar", "acting", "Estende o braço e entrega o objeto (solta da mão no fim).", {"dur": "s", "item": "objeto"})
def entregar(char, st, a):
    d = _d(a, 1.2)
    item = a.get("item")
    k0 = {"holding": item} if item else {}
    return ActionResult(keys=[(0.0, k0, "step"),
                              (0.35, {"hand_n_x": 140, "hand_n_y": 40, "hand_n_bend": 0.1, "lean": 0.1, **expression("joy")}, "back"),
                              (d * 0.8, {"holding": ""}, "step"),
                              (d, {**REST, "lean": 0.0}, "inout")], dur=d, ex=1)


@action("receber", "acting", "Recebe algo com olhos brilhando (encantado) e segura.", {"dur": "s", "item": "objeto"})
def receber(char, st, a):
    d = _d(a, 1.2)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.3, {"hand_n_x": 100, "hand_n_y": 40, "paw_n": 3, "eye_scale": 1.35, "pupil": 1.6, "mouth": "D",
                                     "brow_y": 0.9}, "out"),
                              (0.5, {"holding": a.get("item", "")}, "step"),
                              (d, {"hand_n_x": -110, "hand_n_y": 20, "paw_n": 1, **expression("joy")}, "inout")], dur=d, ex=1)


@action("abraco", "acting", "Abraço coletivo: braços abertos para os lados, olhinhos felizes, cabeça inclinada.", {"dur": "s"})
def abraco(char, st, a):
    d = _d(a, 1.5)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.3, {"hand_n_x": -140, "hand_n_y": -10, "hand_n_bend": 0.3, "paw_n": 3, "hand_f_x": 140,
                                     "hand_f_y": -10, "hand_f_bend": -0.3, "paw_f": 3, "eyes_happy": 1.0, "head_tilt": 0.15,
                                     "mouth": "D"}, "back"),
                              (d, {"head_tilt": 0.2}, "inout")], dur=d, ex=1)


# ───────────────────────── 03 Sorriso Brilhante: escovação ─────────────────────────

@action("escovar_dentes", "acting", "Escova os dentes no espelho (espuma aparece). lado: frente | tras (bochecha) | lingua.",
        {"dur": "s", "lado": "frente|tras|lingua"})
def escovar_dentes(char, st, a):
    d = _d(a, 1.6)
    lado = a.get("lado", "frente")
    base = {"frente": {"hand_n_x": 115, "hand_n_y": -82, "eyes_happy": 1.0},
            "tras": {"hand_n_x": 135, "hand_n_y": -88, "head_tilt": -0.14, "eyes_happy": 1.0},
            "lingua": {"hand_n_x": 112, "hand_n_y": -76, "mouth": "D", "jaw": 0.4, "brow_y": 0.8}}[lado]
    keys = [(0.0, {"holding": "escova_pasta"}, "step"), (0.25, {**base, "hand_n_bend": 0.7, "paw_n": 1, "espuma": 0.4}, "inout")]
    t, k = 0.25, 0
    while t < d - 0.2:
        t += 0.12
        k += 1
        dx = (14 if k % 2 else -14) if lado != "lingua" else 0
        dy = 0 if lado != "lingua" else (10 if k % 2 else -10)
        keys.append((t, {"hand_n_x": base["hand_n_x"] + dx, "hand_n_y": base["hand_n_y"] + dy, "espuma": min(1.0, 0.4 + t),
                         "body_y": 2 if k % 2 else 0}, "inout"))
    keys.append((d, {"body_y": 0}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("cuspir", "acting", "Inclina para a pia e cospe a espuma (Ptuí!); volta sorrindo, boca limpinha.", {"dur": "s"})
def cuspir(char, st, a):
    d = _d(a, 1.2)
    return ActionResult(keys=[(0.0, {"cuspe": 0.0}, "step"),
                              (0.25, {"lean": 0.16, "head_dy": 10, "mouth": "F", "hand_n_x": -90, "hand_n_y": 30, "lid": 0.4}, "inout"),
                              (0.3, {"cuspe": 0.02}, "step"),
                              (0.75, {"cuspe": 0.97, "espuma": 0.0}, "in"),
                              (0.8, {"cuspe": 0.0}, "step"),
                              (d, {"lean": 0.0, "head_dy": 0, "lid": 0.0, **expression("joy")}, "inout")], dur=d, ex=1)


_ESTATUA = {"perna": {"foot_f_y": -60, "foot_f_bend": 0.8, "hand_n_x": -150, "hand_n_y": -20, "hand_f_x": 150, "hand_f_y": -60,
                      "paw_n": 3, "paw_f": 3, "lean": 0.08, "mouth": "C"},
            "bracos": {"hand_n_x": -130, "hand_n_y": -140, "hand_f_x": 130, "hand_f_y": -140, "paw_n": 3, "paw_f": 3,
                       "mouth": "D", "squash": 1.03},
            "escova": {"hand_n_x": 115, "hand_n_y": -82, "hand_n_bend": 0.7, "paw_n": 1, "hand_f_x": 120, "hand_f_y": -80,
                       "paw_f": 3, "head_tilt": 0.12, "eye_scale": 1.25, "mouth": "E"}}


@action("estatua", "acting", "'Parou! Congelou!': congela numa pose engraçada; só os olhinhos mexem de um lado para o outro.",
        {"dur": "s", "pose": "perna|bracos|escova"})
def estatua(char, st, a):
    d = _d(a, 2.0)
    keys = [(0.0, {**_ESTATUA[a.get("pose", "perna")], "look_x": 0.0, "body_y": 0, "body_x": 0}, "step")]
    t, k = 0.0, 0
    while t < d - 0.35:                                        # olhinhos: direita, esquerda (pausa em cada lado)
        t += 0.4
        k += 1
        keys.append((t, {"look_x": 1.0 if k % 2 else -1.0}, "out"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("careta", "acting", "CARETA DE AZEDO (27): morde o limão (se tiver `item`), espreme os olhos, entorta a boca, arrepia as "
        "antenas e o corpo treme; com `volta` 1 sorri no fim.", {"dur": "s", "item": "limao|''", "volta": "0/1"})
def careta(char, st, a):
    d = _d(a, 1.8)
    item = a.get("item", "")
    keys, t0 = [], 0.0
    if item:
        keys += [(0.0, {"holding": item, **HOLD_SIDE}, "step"),
                 (0.25, {**AT_MOUTH, "mouth": "D"}, "inout"),
                 (0.4, {"mouth": "X", "holding": {"limao": "limao_mordido"}.get(item, item)}, "step"),
                 (0.55, {**HOLD_SIDE}, "inout")]
        t0 = 0.55
    fim = d - 0.45 if a.get("volta") else d
    keys.append((t0 + 0.08, {**expression("azedo"), "squash": 0.93, "head_tilt": 0.12, "hand_f_x": 95, "hand_f_y": -40,
                             "hand_f_bend": -0.6, "paw_f": 3}, "back"))
    t, k = t0 + 0.08, 0
    while t < fim - 0.1:                                      # treme de azedo
        t += 0.09
        k += 1
        keys.append((t, {"body_x": 6 if k % 2 else -6, "head_tilt": 0.14 if k % 2 else 0.06}, "step"))
    if a.get("volta"):
        keys.append((d, {"body_x": 0, "head_tilt": 0.0, "squash": 1.0, **expression("joy")}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


_PARTES = {   # 28 "Do Pé à Cabeça": onde as mãos tocam (alcance limitado pela cabeça grande: "cabeça" = mãos dos lados dela)
    "pe": {"body_y": 75, "squash": 0.88, "lean": 0.45, "hand_n_x": -95, "hand_n_y": 170, "hand_f_x": 95, "hand_f_y": 170,
           "hand_n_bend": 0.0, "hand_f_bend": 0.0, "foot_n_bend": 0.7, "foot_f_bend": 0.7, "paw_n": 3, "paw_f": 3},
    "joelho": {"body_y": 45, "squash": 0.92, "lean": 0.15, "hand_n_x": -75, "hand_n_y": 125, "hand_f_x": 75, "hand_f_y": 125,
               "foot_n_bend": 0.55, "foot_f_bend": 0.55, "paw_n": 3, "paw_f": 3},
    "barriga": {"hand_n_x": 20, "hand_n_y": 55, "hand_f_x": -20, "hand_f_y": 55, "paw_n": 3, "paw_f": 3},
    "ombro": {"hand_n_x": -55, "hand_n_y": 0, "hand_f_x": 55, "hand_f_y": 0, "hand_n_bend": -0.8, "hand_f_bend": 0.8,
              "paw_n": 3, "paw_f": 3, "body_y": -6},
    "cabeca": {"hand_n_x": -75, "hand_n_y": -235, "hand_f_x": 75, "hand_f_y": -235, "hand_n_bend": 0.8, "hand_f_bend": -0.8,
               "paw_n": 3, "paw_f": 3},
}
_NEUTRO_PARTES = {"body_y": 0, "squash": 1.0, "lean": 0.0, "foot_n_bend": 0.0, "foot_f_bend": 0.0}


@action("tocar", "acting", "MÃO NA PARTE DO CORPO (28): `parte` pe|joelho|barriga|ombro|cabeca — vai até lá na batida e dá "
        "tapinhas no ritmo; `partes` 'pe,joelho,…' sobe parte a parte dividindo o tempo.", {"dur": "s", "parte": "pe", "partes": ""})
def tocar(char, st, a):
    d = _d(a, 1.6)
    partes = [p for p in (a.get("partes") or a.get("parte", "pe")).split(",") if p in _PARTES]
    passo = d / max(1, len(partes))
    keys = [(0.0, {}, "step")]
    for i, p in enumerate(partes):
        t0 = i * passo
        alvo = {**_NEUTRO_PARTES, **_PARTES[p], **expression("happy")}
        keys.append((t0 + min(0.25, passo * 0.4), alvo, "back"))
        t, k = t0 + 0.25, 0
        while t < t0 + passo - 0.2:                          # tapinhas: a mão desce e sobe um pouquinho
            t += 0.2
            k += 1
            keys.append((round(t, 3), {"hand_n_y": alvo["hand_n_y"] + (8 if k % 2 else 0),
                                       "hand_f_y": alvo["hand_f_y"] + (8 if k % 2 else 0)}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("beijo", "acting", "Manda um BEIJO para a câmera: mão na boca (biquinho), joga o beijo com o braço esticado, olhinhos "
        "fechados de alegria.", {"dur": "s"})
def beijo(char, st, a):
    d = _d(a, 1.4)
    return ActionResult(keys=[
        (0.0, {}, "step"),
        (0.3, {**AT_MOUTH, "mouth": "F", "lid": 0.5}, "inout"),
        (0.55, {"hand_n_x": 150, "hand_n_y": -70, "hand_n_bend": 0.1, "paw_n": 3, "mouth": "B", **expression("joy")}, "back"),
        (d, {"head_tilt": 0.12}, "inout")], dur=d, ex=1)


@action("rawr", "acting", "\"RAWR!\" de monstrinho (Fofolucos): agacha um tiquinho, sobe com as GARRAS para cima, dentes à "
        "mostra e sobrancelha brava, treme de leve e volta sorrindo (assustador-divertido).", {"dur": "s"})
def rawr(char, st, a):
    d = _d(a, 1.4)
    garras = {"hand_n_x": -125, "hand_n_y": -115, "hand_n_bend": 0.6, "paw_n": 3, "hand_f_x": 125, "hand_f_y": -115,
              "hand_f_bend": -0.6, "paw_f": 3}
    keys = [(0.0, {}, "step"),
            (0.18, {"body_y": 14, "squash": 0.94, "hand_n_x": -70, "hand_n_y": 40, "hand_f_x": 70, "hand_f_y": 40}, "inout"),
            (0.36, {**garras, "body_y": -10, "squash": 1.06, "lean": 0.08, "brow_l": 0.85, "brow_r": 0.85, "brow_y": -0.2,
                    "mouth": "D", "jaw": 0.4, "smile": 0.6, "eyes_happy": 0.0, "lid": 0.0}, "back")]
    t, k = 0.36, 0
    while t < d - 0.45:                                   # tremidinha de monstro
        t += 0.08
        k += 1
        keys.append((round(t, 3), {"body_x": 5 if k % 2 else -5}, "step"))
    keys.append((d, {"body_x": 0, "body_y": 0, "squash": 1.0, "lean": 0.0, "jaw": 0.0, "mouth": "X", **expression("joy")}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("fofinho", "acting", "CARINHA FOFINHO (Fofolucos 02, o contrário do RAWR): mãozinhas juntinhas embaixo do queixo, "
        "olhão brilhando, bochecha corada, cabeça inclinando de um lado para o outro devagarinho.", {"dur": "s"})
def fofinho(char, st, a):
    d = _d(a, 1.6)
    junto = {"hand_n_x": 15, "hand_n_y": 20, "hand_n_bend": 0.9, "paw_n": 3, "hand_f_x": -15, "hand_f_y": 20,
             "hand_f_bend": -0.9, "paw_f": 3}
    keys = [(0.0, {}, "step"),
            (0.3, {**junto, **expression("fofinho"), "mouth": "X", "body_y": 6, "squash": 0.97, "lean": 0.0,
                   "brow_l": -0.25, "brow_r": -0.25}, "back")]
    t, k = 0.3, 0
    while t < d - 0.35:                                   # balancinho fofo da cabeça
        t += 0.45
        k += 1
        keys.append((round(min(t, d - 0.1), 3), {"head_tilt": 0.12 if k % 2 else -0.12}, "inout"))
    keys.append((d, {"head_tilt": 0.0, "body_y": 0, "squash": 1.0}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("cosquinha", "acting", "SENTINDO COSQUINHA (Fofolucos 03): rindo sem parar (olhinhos apertados, boca aberta), "
        "mãozinhas na barriga, o corpo se contorce de um lado para o outro e quica — não aguenta!", {"dur": "s"})
def cosquinha(char, st, a):
    d = _d(a, 1.6)
    barriga = {"hand_n_x": 25, "hand_n_y": 50, "hand_n_bend": 0.7, "paw_n": 3, "hand_f_x": -25, "hand_f_y": 50,
               "hand_f_bend": -0.7, "paw_f": 3}
    keys = [(0.0, {}, "step"),
            (0.15, {**barriga, **expression("laughing"), "mouth": "D", "jaw": 0.6, "body_y": 10, "squash": 0.93}, "back")]
    t, k = 0.15, 0
    while t < d - 0.3:                                    # contorce: lado a lado + quique, cabeça balançando
        t += 0.13
        k += 1
        lado = 1 if k % 2 else -1
        keys.append((round(min(t, d - 0.12), 3), {"body_x": 9 * lado, "lean": 0.1 * lado, "head_tilt": -0.1 * lado,
                                                   "body_y": 4 if k % 2 else 14, "squash": 1.03 if k % 2 else 0.94,
                                                   "jaw": 0.45 if k % 3 else 0.7}, "inout"))
    keys.append((d, {"body_x": 0, "lean": 0.0, "head_tilt": 0.0, "body_y": 0, "squash": 1.0, "jaw": 0.0, "mouth": "X",
                     **expression("joy")}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("tampar_nariz", "acting", "Tampa o nariz com a mão da frente (bafinho!), olhinhos apertados, cabeça para trás.",
        {"dur": "s"})
def tampar_nariz(char, st, a):
    d = _d(a, 1.2)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.25, {"hand_n_x": 30, "hand_n_y": -108, "hand_n_bend": 0.9, "paw_n": 1, "lid": 0.6, "mouth": "F",
                                      "head_tilt": -0.1, "lean": -0.06, "brow_y": 0.8}, "back"),
                              (d, {"head_tilt": -0.12}, "inout")], dur=d, ex=1)


@action("fechar_torneira", "acting", "Estica o braço e gira a torneira (fecha), depois sorri.", {"dur": "s"})
def fechar_torneira(char, st, a):
    d = _d(a, 1.2)
    return ActionResult(keys=[(0.0, {}, "step"),
                              (0.3, {"hand_n_x": 130, "hand_n_y": -20, "hand_n_bend": 0.2, "paw_n": 1, "lean": 0.08}, "inout"),
                              (0.5, {"hand_n_x": 122, "hand_n_y": -28}, "inout"),
                              (0.7, {"hand_n_x": 132, "hand_n_y": -16}, "inout"),
                              (d, {**REST, "lean": 0.0, **expression("joy")}, "inout")], dur=d, ex=1)


@action("sorriso", "acting", "Mostra o sorriso brilhante para a câmera: boca aberta feliz e brilho 'tim-tim' piscando.",
        {"dur": "s"})
def sorriso(char, st, a):
    d = _d(a, 1.4)
    keys = [(0.0, {"brilho": 0.0}, "step"),
            (0.2, {"mouth": "D", "smile": 1.0, "eyes_happy": 1.0, "head_tilt": 0.08, "hand_f_x": 110, "hand_f_y": -70,
                   "hand_f_bend": -0.4, "paw_f": 1}, "back"),
            (0.35, {"brilho": 1.0}, "back")]
    t = 0.35
    while t < d - 0.3:
        t += 0.3
        keys.append((t, {"brilho": 0.55 if int(t / 0.3) % 2 else 1.0}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("lingua", "acting", "MOSTRA A LÍNGUA (Laurinha 36, brincadeira de espelho): língua rosa para fora, olhinho apertado de "
        "arteiro e a cabeça balança de um lado para o outro.", {"dur": "s"})
def lingua(char, st, a):
    d = _d(a, 1.4)
    keys = [(0.0, {"lingua": 0.0}, "step"),
            (0.2, {"lingua": 1.0, "eyes_happy": 0.7, "head_tilt": 0.1, "brow_y": 0.4, "hand_n_x": -60, "hand_f_x": 60}, "back")]
    t = 0.2
    while t < d - 0.5:
        t += 0.3
        keys.append((t, {"head_tilt": -0.1 if int(t / 0.3) % 2 else 0.1}, "inout"))
    keys.append((d, {"lingua": 0.0, "eyes_happy": 0.0, "head_tilt": 0.0, "brow_y": 0.0, **REST}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("bafo", "acting", "Acordou com bafinho: boceja e sai uma nuvenzinha verde da boca.", {"dur": "s"})
def bafo(char, st, a):
    d = _d(a, 1.4)
    return ActionResult(keys=[(0.0, {"bafinho": 0.0}, "step"),
                              (0.25, {"mouth": "D", "jaw": 0.5, "lid": 0.5, "hand_f_x": 40, "hand_f_y": -40, "paw_f": 1}, "inout"),
                              (0.3, {"bafinho": 0.02}, "step"),
                              (min(d, 1.3), {"bafinho": 0.97}, "out"),
                              (d, {"mouth": "X", "jaw": 0.0, "lid": 0.0, "bafinho": 0.98, **REST}, "inout")], dur=d, ex=1)


@action("zum", "acting", "\"ZUM!\" da Laurinha e do Luisinho (pose de assinatura, como o RAWR dos Fofolucos): agacha um "
        "tiquinho (preparação), abre os bracinhos em V para o alto com as ASINHAS zumbindo, segura a pose sorrindo e "
        "volta macio.", {"dur": "s"})
def zum(char, st, a):
    d = _d(a, 1.4)
    v = {"hand_n_x": -135, "hand_n_y": -125, "hand_n_bend": 0.45, "paw_n": 3, "hand_f_x": 135, "hand_f_y": -125,
         "hand_f_bend": -0.45, "paw_f": 3}
    keys = [(0.0, {}, "step"),
            (0.2, {"body_y": 16, "squash": 0.92, "hand_n_x": -60, "hand_n_y": 50, "hand_f_x": 60, "hand_f_y": 50,
                   "lid": 0.3}, "inout"),                                  # preparação
            (0.4, {**v, "body_y": -14, "squash": 1.07, "buzz": 1.0, "mouth": "D", "jaw": 0.35, **expression("joy"),
                   "head_tilt": 0.06}, "back"),                            # pose grande
            (max(0.5, d - 0.35), {"body_y": -10, "squash": 1.03, "head_tilt": -0.04}, "inout"),   # segura
            (d, {"body_y": 0, "squash": 1.0, "buzz": 0.0, "jaw": 0.0, "mouth": "X", "head_tilt": 0.0}, "inout")]
    return ActionResult(keys=keys, dur=d, ex=1)


ESFREGA = {      # onde as mãos esfregam (n = mão da frente, f = de trás), no espaço dos bracinhos do personagem
    "orelha": ((-165, -120), (165, -120), 0.0),
    "cabeca": ((-125, -205), (125, -205), 0.0),
    "chifre": ((-115, -245), (115, -245), 0.0),
    "barriga": ((-25, 45), (25, 45), 0.0),
    "pe": ((10, 150), (-10, 150), 40.0),
}


@action("esfregar", "acting", "Esfrega com as DUAS mãos (banho, Fofolucos 10): `onde` = orelha, cabeca, chifre, barriga ou pe "
        "(agacha); as mãozinhas vão e voltam rapidinho, olhinhos fechados de gostoso… quer dizer, de contente.",
        {"onde": "orelha|cabeca|chifre|barriga|pe", "dur": "s"})
def esfregar(char, st, a):
    d = _d(a, 1.4)
    (nx, ny), (fx, fy), agacha = ESFREGA.get(a.get("onde", "cabeca"), ESFREGA["cabeca"])
    base = {"hand_n_x": nx, "hand_n_y": ny, "hand_n_bend": 0.6, "paw_n": 1, "hand_f_x": fx, "hand_f_y": fy,
            "hand_f_bend": -0.6, "paw_f": 1, "body_y": agacha, "squash": 1.0 - agacha / 600}
    keys = [(0.0, {}, "step"), (0.2, {**base, **expression("joy"), "mouth": "D"}, "out")]
    t, k = 0.2, 0
    while t < d - 0.3:
        t += 0.13
        k += 1
        s = 1 if k % 2 else -1
        keys.append((round(t, 3), {"hand_n_x": nx + 18 * s, "hand_n_y": ny - 10 * s, "hand_f_x": fx - 18 * s,
                                   "hand_f_y": fy + 10 * s, "head_tilt": 0.05 * s}, "inout"))
    keys.append((d, {**REST, "body_y": 0, "squash": 1.0, "head_tilt": 0.0}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("derreter", "acting", "DERRETE igual gosma (Fofolucos 13): `parte` = bracinho (os braços amolecem e caem, "
        "balançando), cabeca (a cabeça tomba e amassa de um lado pro outro) ou tudo (o corpo vai descendo até agachar).",
        {"parte": "bracinho|cabeca|tudo", "dur": "s"})
def derreter(char, st, a):
    d = _d(a, 1.6)
    parte = a.get("parte", "bracinho")
    keys = [(0.0, {}, "step")]
    if parte == "bracinho":
        keys.append((0.4, {"hand_n_x": -100, "hand_n_y": 125, "hand_n_bend": 0.9, "paw_n": 0, "hand_f_x": 100, "hand_f_y": 125,
                           "hand_f_bend": -0.9, "paw_f": 0, "lid": 0.4, "mouth": "D", "smile": 0.8}, "out"))
        t = 0.4
        while t < d - 0.35:
            t += 0.3
            s = 1 if int(t / 0.3) % 2 else -1
            keys.append((round(t, 3), {"hand_n_x": -100 + 14 * s, "hand_f_x": 100 + 14 * s, "head_tilt": 0.05 * s}, "inout"))
    elif parte == "cabeca":
        keys.append((0.35, {"head_tilt": 0.22, "head_dy": 18, "squash": 0.92, "lid": 0.5, "mouth": "D", "smile": 0.8}, "out"))
        t = 0.35
        while t < d - 0.4:
            t += 0.45
            s = 1 if int(t / 0.45) % 2 else -1
            keys.append((round(t, 3), {"head_tilt": 0.22 * s, "head_dy": 18}, "inout"))
    else:
        keys.append((min(d * 0.7, 1.4), {"body_y": 95, "squash": 0.75, "hand_n_x": -120, "hand_n_y": 135, "hand_n_bend": 0.9,
                                         "hand_f_x": 120, "hand_f_y": 135, "hand_f_bend": -0.9, "foot_n_bend": 0.9,
                                         "foot_f_bend": 0.9, "head_tilt": 0.15, "lid": 0.5, "mouth": "D"}, "inout"))
    keys.append((d, {**REST, "body_y": 0, "squash": 1.0, "head_tilt": 0.0, "head_dy": 0, "lid": 0.0}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("grudado", "acting", "O PÉ GRUDADO no chão (Fofolucos 13): o pé não sai — o corpo inclina e PUXA, puxa, depressa, "
        "braços abertos pra se equilibrar, carinha de esforço.", {"dur": "s"})
def grudado(char, st, a):
    d = _d(a, 2.0)
    keys = [(0.0, {}, "step"), (0.25, {"hand_n_x": -120, "hand_n_y": -20, "hand_f_x": 120, "hand_f_y": -20, "paw_n": 3, "paw_f": 3,
                                      "mouth": "E", "brow_y": 0.6}, "out")]
    t, k = 0.25, 0
    while t < d - 0.3:
        t += 0.22
        k += 1
        s = 1 if k % 2 else -1
        keys.append((round(t, 3), {"lean": 0.12 * s, "body_x": 14 * s, "foot_n_y": -18 if s > 0 else 0, "foot_n_bend": 0.4 if s > 0 else 0.1,
                                   "head_tilt": 0.06 * s}, "inout"))
    keys.append((d, {**REST, "lean": 0.0, "body_x": 0, "foot_n_y": 0, "head_tilt": 0.0, "mouth": "X", "brow_y": 0.0}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("sacudir", "acting", "SACODE o corpo inteiro igual cachorrinho saindo da água (banho, Fofolucos 10): olhos fechados, "
        "corpo e cabeça chacoalham rapidinho de um lado para o outro e para.", {"dur": "s"})
def sacudir(char, st, a):
    d = _d(a, 1.2)
    keys = [(0.0, {}, "step"), (0.12, {"lid": 1.0, "body_y": 8, "squash": 0.95, "mouth": "D"}, "out")]
    t, k = 0.12, 0
    while t < d - 0.25:
        t += 0.06
        k += 1
        s = 1 if k % 2 else -1
        keys.append((round(t, 3), {"body_x": 12 * s, "head_tilt": 0.16 * s, "rot": 0.05 * s}, "step"))
    keys.append((d, {"body_x": 0, "head_tilt": 0.0, "rot": 0.0, "lid": 0.0, "body_y": 0, "squash": 1.0, "mouth": "X",
                     **expression("joy")}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("enxergar_mal", "acting", "SEM ÓCULOS (Laurinha 41): aperta os olhinhos, inclina pra frente com a mão de viseira na "
        "testa e procura de um lado pro outro, com a boquinha torta.", {"dur": "s"})
def enxergar_mal(char, st, a):
    d = _d(a, 1.6)
    keys = [(0.0, {}, "step"),
            (0.25, {"lid": 0.62, "lean": 0.16, "body_y": 8, "hand_n_x": 40, "hand_n_y": -150, "hand_n_bend": 0.9, "paw_n": 1,
                    "brow_y": -0.5, "mouth": "F", "smile": 0.1, "head_dx": 0}, "out")]
    t, k = 0.25, 0
    while t + 0.45 < d - 0.15:              # procura: a cabeça vai de um lado pro outro, devagar
        t += 0.45
        k += 1
        keys.append((t, {"head_dx": 18 if k % 2 else -18, "look_x": 0.8 if k % 2 else -0.8, "head_tilt": 0.06 if k % 2 else -0.06},
                     "inout"))
    keys.append((d, {"head_dx": 0, "look_x": 0.0, "head_tilt": 0.0}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


# ───────────────────────── Fofolucos 17 Monstrinho Não Quer Dormir: sono ─────────────────────────

@action("bocejar", "acting", "BOCEJO grande (Fofolucos 17): a cabeça vai pra trás, olhos fechados, bocão aberto com a mão na "
        "frente, espreguiça um bracinho; volta com o olhinho pesado (meio fechado).", {"dur": "s"})
def bocejar(char, st, a):
    d = _d(a, 1.5)
    return ActionResult(keys=[
        (0.0, {}, "step"),
        (0.3, {"head_tilt": -0.14, "lid": 1.0, "mouth": "D", "jaw": 1.0, "brow_y": 0.7, "squash": 1.05,
               "hand_n_x": 40, "hand_n_y": -88, "hand_n_bend": 0.7, "paw_n": 3,
               "hand_f_x": 120, "hand_f_y": -150, "hand_f_bend": -0.4, "paw_f": 3}, "inout"),
        (d * 0.72, {"head_tilt": -0.1, "squash": 1.06}, "inout"),
        (d, {**REST, "head_tilt": 0.06, "lid": 0.62, "mouth": "X", "jaw": 0.0, "brow_y": -0.2, "squash": 1.0, "smile": 0.1},
         "inout")], dur=d, ex=1)


@action("dormir", "acting", "ADORMECE e fica dormindo (Fofolucos 17): fecha os olhos devagar, a cabeça tomba de lado e o "
        "corpinho respira devagar (sobe e desce) até o fim. `lado` 1/-1 = pra que lado a cabeça cai; `sentado` 1 = dorme "
        "sentadinho no chão.", {"dur": "s", "lado": "n", "sentado": "n"})
def dormir(char, st, a):
    d = _d(a, 3.0)
    lado = float(a.get("lado", 1.0))
    sent = float(a.get("sentado", 0.0)) > 0.5       # dorme SENTADINHO no chão (a pose do `sit` fica o tempo todo)
    SENT = {"body_y": 52, "foot_n_x": 45, "foot_f_x": 55, "foot_n_bend": 0.6, "foot_f_bend": 0.6} if sent else {}
    sq = 0.88 if sent else 0.97
    keys = [(0.0, {}, "step"),
            (min(0.5, d * 0.3), {"lid": 0.6, "head_tilt": 0.1 * lado, **SENT, "squash": sq + 0.02}, "inout"),
            (min(0.9, d * 0.5), {**REST, "lid": 1.0, "head_tilt": 0.24 * lado, "lean": 0.07 * lado, "squash": sq,
                                 "mouth": "X", "smile": 0.25, "brow_y": 0.1, **SENT}, "inout")]
    t, k = min(0.9, d * 0.5), 0
    while t + 0.9 < d:                          # respiração lenta de quem dorme (só o squash)
        t += 0.9
        k += 1
        keys.append((t, {"squash": sq + (0.025 if k % 2 else 0.0)}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


# ───────────────────────── Laurinha 42 "Segura, Papai!": jogar pro alto e pegar ─────────────────────────

@action("jogar_pro_alto", "acting", "Adulto JOGA a criança pro alto (Laurinha 42): agacha com as mãos embaixo, estica o corpo "
        "e os braços pro céu e fica olhando pra cima, feliz. Combine com o `jump` (altura grande) da criança no mesmo `t`.",
        {"dur": "s"})
def jogar_pro_alto(char, st, a):
    d = _d(a, 1.2)
    return ActionResult(keys=[
        (0.0, {}, "step"),
        (0.18, {"squash": 0.88, "body_y": 20, "hand_n_x": 60, "hand_n_y": 0, "hand_n_bend": 0.4, "paw_n": 3,
                "hand_f_x": 150, "hand_f_y": 0, "hand_f_bend": -0.4, "paw_f": 3, "brow_y": 0.5, "mouth": "B"}, "inout"),
        (0.36, {"squash": 1.08, "body_y": -6, "hand_n_x": 40, "hand_n_y": -175, "hand_n_bend": 0.2, "hand_f_x": 150,
                "hand_f_y": -175, "hand_f_bend": -0.2, "head_tilt": -0.12, "mouth": "D", **expression("joy")}, "out"),
        (min(0.6, d * 0.6), {"squash": 1.0, "body_y": 0, "hand_n_y": -150, "hand_f_y": -150}, "inout"),
        (d, {"head_tilt": -0.16, "hand_n_x": 30, "hand_f_x": 165}, "inout")], dur=d, ex=1)


@action("pegar", "acting", "Adulto PEGA a criança no colo (Laurinha 42): braços abertos esperando e, no instante `pega` "
        "(s, relativo à ação), fecha o abraço com um quiquezinho e olhinhos felizes. A criança fica no braço, do lado da "
        "FRENTE do adulto (turn), nunca na frente do rosto.", {"dur": "s", "pega": "s"})
def pegar(char, st, a):
    d = _d(a, 1.4)
    pg = min(max(float(a.get("pega", d * 0.45)), 0.25), d - 0.2)
    return ActionResult(keys=[
        (0.0, {}, "step"),
        (min(0.2, pg * 0.6), {"hand_n_x": 30, "hand_n_y": -130, "hand_n_bend": 0.3, "paw_n": 3, "hand_f_x": 170,
                              "hand_f_y": -130, "hand_f_bend": -0.3, "paw_f": 3, "head_tilt": -0.1, "mouth": "D",
                              "brow_y": 0.6}, "back"),
        # 11/12: a criança fica NO BRAÇO, do lado da frente (não na frente do rosto) → o abraço fecha para esse lado
        (pg, {"hand_n_x": 70, "hand_n_y": -40, "hand_n_bend": 0.6, "hand_f_x": 150, "hand_f_y": -40,
              "hand_f_bend": -0.6, "head_tilt": 0.1, "squash": 0.92, "body_y": 14}, "in"),
        (pg + 0.18, {"squash": 1.03, "body_y": -4, "eyes_happy": 1.0, "mouth": "D", "head_tilt": 0.12}, "out"),
        (d, {"squash": 1.0, "body_y": 0, "head_tilt": 0.08}, "inout")], dur=d, ex=1)


@action("musculo", "acting", "Faz o MÚSCULO: braços dobrados pra cima, dá duas flexionadas com cara de forte.", {"dur": "s"})
def musculo(char, st, a):
    d = _d(a, 1.4)
    up = {"hand_n_x": -92, "hand_n_y": -62, "hand_n_bend": 2.7, "paw_n": 2, "hand_f_x": 92, "hand_f_y": -62,
          "hand_f_bend": -2.7, "paw_f": 2}        # braço curto: o "L" do músculo só aparece com dobra forte (prancha 11/12)
    keys = [(0.0, {}, "step"), (0.25, {**up, "squash": 1.06, "brow_y": -0.4, "mouth": "D", "head_tilt": -0.06}, "back")]
    t, k = 0.25, 0
    while t + 0.3 < d:
        t += 0.3
        k += 1
        keys.append((t, {"squash": 1.0 if k % 2 else 1.07, "hand_n_y": -52 if k % 2 else -66,
                         "hand_f_y": -52 if k % 2 else -66, "hand_n_bend": 2.3 if k % 2 else 2.8,
                         "hand_f_bend": -2.3 if k % 2 else -2.8}, "inout"))
    keys.append((d, {"squash": 1.04, **expression("joy")}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("aviao", "acting", "Brinca de AVIÃO: braços abertos como asas e o corpo inclina de um lado pro outro.", {"dur": "s"})
def aviao(char, st, a):
    d = _d(a, 1.6)
    asas = {"hand_n_x": -150, "hand_n_y": -20, "hand_n_bend": 0.1, "paw_n": 3, "hand_f_x": 150, "hand_f_y": -20,
            "hand_f_bend": -0.1, "paw_f": 3}
    keys = [(0.0, {}, "step"), (0.25, {**asas, "mouth": "D", **expression("joy")}, "back")]
    t, k = 0.25, 0
    while t + 0.45 < d:
        t += 0.45
        k += 1
        s = 1 if k % 2 else -1
        keys.append((t, {"lean": 0.14 * s, "head_tilt": 0.1 * s, "hand_n_y": -20 + 35 * s, "hand_f_y": -20 - 35 * s},
                     "inout"))
    keys.append((d, {"lean": 0.0, "head_tilt": 0.0, "hand_n_y": -20, "hand_f_y": -20}, "inout"))
    return ActionResult(keys=keys, dur=d, ex=1)


@action("forca", "acting", "Faz FORÇA pra levantar algo pesado (o papai!): agacha, braços pra cima tremendo, olhos "
        "apertados, suor; no fim cai sentadinho (`cai` 1).", {"dur": "s", "cai": "n"})
def forca(char, st, a):
    d = _d(a, 1.8)
    cai = float(a.get("cai", 0.0)) > 0.5
    keys = [(0.0, {}, "step"),
            (0.25, {"squash": 0.9, "body_y": 16, "hand_n_x": -50, "hand_n_y": -130, "hand_n_bend": 0.5, "paw_n": 3,
                    "hand_f_x": 50, "hand_f_y": -130, "hand_f_bend": -0.5, "paw_f": 3, "lid": 0.85, "mouth": "B",
                    "brow_y": -0.6, "suor": 1.0}, "inout")]
    t, k = 0.25, 0
    fim = d - (0.45 if cai else 0.1)
    while t + 0.08 < fim:
        t += 0.08
        k += 1
        keys.append((t, {"body_x": 4 if k % 2 else -4, "squash": 0.9 if k % 2 else 0.92}, "step"))
    if cai:
        keys += [(fim + 0.2, {"body_x": 0, "body_y": 52, "squash": 0.86, "foot_n_x": 45, "foot_f_x": 55,
                              "foot_n_bend": 0.6, "foot_f_bend": 0.6, **REST, "lid": 0.0, "mouth": "D", "brow_y": 0.8}, "in"),
                 (d, {"squash": 0.88}, "out")]
    else:
        keys.append((d, {"body_x": 0}, "step"))
    return ActionResult(keys=keys, dur=d, ex=1)

"""Métrica da letra (heurística pt-BR): sílabas poéticas, tônica final e rima de cada verso.

Por que existe (11/12/2026): o Suno canta o verso 2 com a MESMA melodia do verso 1. Quando a linha do
verso 2 tem outro número de sílabas ou outra tônica final (oxítona "can-ÇÃO" × paroxítona "pi-JA-ma"),
ele espreme a frase ou desloca a última palavra e a rima cai fora da nota longa — o usuário ouviu isso
em várias músicas. Regra: linha a linha, verso 2 com as mesmas sílabas (±1) e a mesma tônica do verso 1.
"""
from __future__ import annotations

import re
import unicodedata

V = "aeiouáéíóúâêôãõàü"
ACENTO = "áéíóúâêôãõ"
DITONGO = {"ai", "ei", "oi", "ui", "au", "eu", "ou", "iu", "ão", "õe", "ãe", "ãi", "éu", "ói", "éi"}
TONICA = {1: "oxítona", 2: "paroxítona", 3: "proparoxítona"}


def _grupos(w: str) -> list[str]:
    w = re.sub(r"(q|g)u(?=[eiéí])", r"\1", w)            # que, gui: u mudo
    w = re.sub(r"(q|g)u(?=[aoáó])", r"\1w", w)          # água, quando: u semivogal
    out, i = [], 0
    while i < len(w):
        if w[i] in V:
            g, j = w[i], i + 1
            if j < len(w) and w[j] in V and (w[i] + w[j]) in DITONGO and w[j] not in ACENTO:
                g += w[j]
                j += 1
            out.append(g)
            i = j
        else:
            i += 1
    return out


def silabas(w: str) -> tuple[int, int]:
    """(nº de sílabas da palavra, tônica contada do fim: 1 oxítona, 2 paroxítona, 3 proparoxítona)."""
    gs = _grupos(w)
    n = max(1, len(gs))
    if n == 1:
        return 1, 1
    for k, g in enumerate(gs):
        if any(c in ACENTO for c in g) and not (g in ("ão", "ãe", "õe") and k < n - 1):
            return n, min(3, n - k)
    if re.search(r"(r|l|z|x|i|is|u|us|im|ins|um|uns|om|ons|ão|ãos|ões|ãe|ãi)$", w) and not re.search(r"(gui|qui)$", w):
        return n, 1
    return n, 2


def _palavras(linha: str) -> list[str]:
    t = unicodedata.normalize("NFC", linha.lower())
    t = re.sub(r"\([^)]*\)", " ", t)                    # respostinhas entre parênteses não contam
    t = re.sub(r"\brawr\b", " ", t).replace("d'", "d")
    return re.findall(rf"[a-zç{V}]+", t)


def medir(linha: str) -> tuple[int, int, str]:
    """(sílabas poéticas até a última tônica, tônica final 1/2/3, som da rima). Linha vazia → (0, 0, '')."""
    ws = _palavras(linha)
    if not ws:
        return 0, 0, ""
    tot = 0
    for k, w in enumerate(ws):
        tot += silabas(w)[0]
        if k + 1 < len(ws):                             # sinalefa: vogal átona final + vogal inicial
            nx = ws[k + 1]
            if w[-1] in "aeo" and (nx[0] in V or (nx[0] == "h" and len(nx) > 1 and nx[1] in V)):
                tot -= 1
    _, ton = silabas(ws[-1])
    ult = re.sub(r"(q|g)u(?=[eiéí])", r"\1", ws[-1])
    gs = [m.start() for m in re.finditer(rf"[{V}]+", ult)]
    rima = ult[gs[-ton]:] if len(gs) >= ton else ult
    return tot - (ton - 1), ton, rima


def versos(letra: str) -> list[list[str]]:
    """Linhas cantadas de cada seção [Verse]/[Verso], na ordem."""
    out, atual = [], None
    for raw in letra.splitlines():
        s = raw.strip()
        if not s:
            continue
        m = re.match(r"^\[([^\]]+)\]", s)
        if m:
            atual = [] if m.group(1).lower().startswith(("verse", "verso")) else None
            if atual is not None:
                out.append(atual)
        elif atual is not None:
            atual.append(s.strip('"“”'))
    return out


def comparar_versos(letra: str) -> list[str]:
    """Linhas do verso 2 (3…) que não casam com a mesma linha do verso 1: sílabas ±2 ou tônica final diferente."""
    vs = versos(letra)
    if len(vs) < 2:
        return []
    base, probs = vs[0], []
    for n, outro in enumerate(vs[1:], start=2):
        if outro == base:
            continue
        if len(outro) != len(base):
            probs.append(f"verso {n} com {len(outro)} linhas e o verso 1 com {len(base)}")
        for k, (a, b) in enumerate(zip(base, outro), start=1):
            pa, ta, _ = medir(a)
            pb, tb, _ = medir(b)
            if not (pa and pb):
                continue
            if ta != tb or abs(pa - pb) >= 2:
                probs.append(f"linha {k}: «{a}» {pa} síl. {TONICA[ta]} × «{b}» {pb} síl. {TONICA[tb]}")
    return probs

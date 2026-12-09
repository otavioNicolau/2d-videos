"""Placar de CENA: mede a riqueza visual de um roteiro (musicas/<nº>/roteiro.json) e compara com os anteriores.

Regra do canal (19/11/2026, pedido do usuário: "temos que sempre evoluir"): um roteiro novo só vai para o storyboard se
  1) passa nos mínimos de cada medida (alvos tirados das melhores, 12 e 13), e
  2) não fica abaixo da média das 3 músicas anteriores em nenhuma medida (nunca simplificar) — exceto as de FAIXA_FIXA
     (objetos animados por plano: alvo fixo 1,8–3,0, 30/11).

Uso:
  PYTHONPATH=. .venv/bin/python scripts/referencias/placar_cena.py 19            # mede, compara e registra
  PYTHONPATH=. .venv/bin/python scripts/referencias/placar_cena.py --historico   # tabela 10 → hoje
Histórico: musicas/MELHORIA_CENAS.json. Processo: musicas/PROCESSO_MELHORIA.md (trilha "cena").
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from toonstudio.core.canal import atual as _canal_atual   # multicanal (20/11/2026): TOONSTUDIO_CANAL=fofolucos …
M = _canal_atual().musicas
PJ_CANAL = _canal_atual().projetos
HIST = M / "MELHORIA_CENAS.json"
_PP = _canal_atual().raw.get("placar_principais")         # Fofolucos: sem dupla fixa → a turma toda conta como elenco
PRINCIPAIS = tuple(_PP) if _PP is not None else (tuple(_canal_atual().protagonistas) or ("laurinha", "luisinho"))

# (medida, rótulo, mínimo, máximo, como melhorar)
ITENS = [
    ("planos", "planos (cortes)", 45, 999, "quebrar planos longos: reação em close, detalhe do objeto, plano geral"),
    ("cenarios_reais", "cenários de verdade (fora o fundo de dança)", 2, 99, "só os lugares que a letra/história pede"),
    ("pct_fundo_danca", "% de planos em fundo de dança", 0, 25, "dançar DENTRO do cenário, com o objeto da história"),
    ("tipos_acao", "tipos de ação diferentes", 24, 999, "atuação que conta a letra: pensar, tropeçar, cochichar, esconder…"),
    ("pct_camera", "% de planos com câmera viva (close/zoom/movimento)", 60, 100, "close na reação, zoom na piada, plano geral na dança"),
    ("tipos_objeto", "tipos de objeto/bicho em cena", 6, 999, "objetos que a letra pede, reagindo; nada de outro vídeo"),
    ("objetos_animados_pl", "objetos animados por plano", 1.8, 3.0, "o objeto reage: pula, acende, cai, gira (alvo fixo 1,8–3,0)"),
    ("coadjuvantes", "coadjuvantes (fora Laurinha e Luisinho)", 1, 99, "quem faz sentido na história (quem mora ali, quem a letra cita)"),
    ("pct_arranjo_repetido", "% de planos com a mesma arrumação do anterior", 0, 15, "trocar lado, altura, profundidade, quem está em cena"),
    ("telas_divididas", "telas divididas (dois lugares ao mesmo tempo)", 2, 99, "dois personagens em lugares diferentes fazendo a mesma coisa; antes × depois"),
    ("sons_pl", "efeitos sonoros por plano (a partir da 19)", 0.8, 99, "cada ação com dono tem som: musicas/EFEITOS_SONOROS.md"),
]
SO_DA_19 = {"sons_pl"}
# 30/11/2026 (usuário: "sim, pode fazer os 3"): ALVO FIXO, sem comparar com a média das 3 anteriores — cada objeto animado
# é mais um nível desenhado em todos os quadros; com a regra "nunca abaixo da média" o número só subia (1,25 → 2,67) e o
# render da 38 chegou a ~4 h. Os vídeos continuam evoluindo nos outros itens (cenários, ações, tipos de objeto, história).
FAIXA_FIXA = {"objetos_animados_pl"}
# 07/12/2026 (usuário: "evite usar contexto de outros vídeos… está ficando conteúdo sem empenho, feito de qualquer jeito;
# só reutilize quando estiver no contexto da cena"): cenários, coadjuvantes, tipos de objeto e telas divididas valem só pelo
# MÍNIMO — não precisam passar a média das anteriores. Contar quantidade empurrava o roteiro a encher a cena com praia,
# polo gelado, pinguim, ventilador e bichos de outros vídeos só para o número subir. A evolução agora vem de dentro da
# história (ações, câmera, cortes, arrumação) e a lista "O QUE ENTRA EM CENA" é conferida item a item com a letra.
SO_MINIMO = {"cenarios_reais", "coadjuvantes", "tipos_objeto", "telas_divididas"}


def _efeitos_ligados() -> bool:
    sys.path.insert(0, str(ROOT))
    from toonstudio.core.config import setting
    return bool(setting("clipe", "efeitos_sonoros", True))


def medir(roteiro: dict) -> dict:
    P = [p for v in roteiro["partes"].values() for p in v]
    n = len(P)
    cen, tipos, tobj, coad = set(), set(), set(), set()
    danca = cam = anim = sons = rep = telas = 0
    prev = None
    for p in P:
        telas += bool(p.get("tela_dividida"))
        c = p.get("cenario")
        c = c if isinstance(c, str) else json.dumps(c)
        if c.startswith(("danca_", "padrao_", "mon_raios_", "mon_xadrez_", "mon_brilho_")):   # fundos gráficos (os dois canais)
            danca += 1
        else:
            cen.add(c)
        subs = [p] + list((p.get("tela_dividida") or {}).get("paineis", []))      # tela dividida: conta o que há em cada metade
        at = {w: a for sb in subs for w, a in (sb.get("atores") or {}).items()}
        for w, a in at.items():
            if w not in PRINCIPAIS:
                coad.add(w)
            for x in a.get("acoes", []):
                tipos.add(x["do"] + (":" + x.get("style", "") if x["do"] == "dance" else ""))
        ob = {f"{i}:{k}": v for i, sb in enumerate(subs) for k, v in (sb.get("objetos") or {}).items()}
        for k, v in ob.items():
            tobj.add(v.get("id", k.split(":", 1)[-1]))
            anim += bool(v.get("keys") or v.get("acoes"))          # A4: objeto que "dança" na batida (bateria) também conta
        cm = p.get("camera") or next((sb.get("camera") for sb in subs[1:] if sb.get("camera")), None)
        if (isinstance(cm, str) and cm.startswith("close")) or \
                (isinstance(cm, dict) and (abs(cm.get("zoom_fim", cm.get("zoom", 1.0)) - cm.get("zoom", 1.0)) > 0.04 or cm.get("zoom", 1.0) >= 1.3)):
            cam += 1
        sons += len(p.get("sons") or [])
        arr = (c, tuple(sorted((w, round(float(a.get("x", 0)) / 300)) for w, a in at.items())),
               tuple(sorted(v.get("id", k) for k, v in ob.items())))
        rep += arr == prev
        prev = arr
    return {"planos": n, "cenarios_reais": len(cen), "pct_fundo_danca": round(100 * danca / n), "tipos_acao": len(tipos),
            "pct_camera": round(100 * cam / n), "tipos_objeto": len(tobj | {c for c in coad}), "objetos_animados_pl": round(anim / n, 2),
            "coadjuvantes": len(coad), "pct_arranjo_repetido": round(100 * rep / n), "sons_pl": round(sons / n, 2),
            "telas_divididas": telas}


def inventario(roteiro: dict) -> dict:
    """o que entra em cena (07/12): cenário, coadjuvante e objeto → em quantos planos. Conferir cada item com a letra:
    o que não é da história desta música (veio de outro vídeo só para encher) sai do roteiro."""
    from collections import Counter
    cen, coad, obj = Counter(), Counter(), Counter()
    for v in roteiro["partes"].values():
        for p in v:
            subs = [p] + list((p.get("tela_dividida") or {}).get("paineis", []))
            cs, ws, os_ = set(), set(), set()
            for sb in subs:
                c = sb.get("cenario")
                if isinstance(c, str):
                    cs.add(c)
                ws |= {w for w in (sb.get("atores") or {}) if w not in PRINCIPAIS}
                ws |= {w for w in (sb.get("segura") or {})} if isinstance(sb.get("segura"), dict) else set()
                os_ |= {o.get("id", k) for k, o in (sb.get("objetos") or {}).items()}
                os_ |= {a["segura"] for a in (sb.get("atores") or {}).values() if a.get("segura")}
            cen.update(cs); coad.update(ws); obj.update(os_)
    return {"cenários": cen, "coadjuvantes": coad, "objetos": obj}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("musica", nargs="?")
    ap.add_argument("--historico", action="store_true")
    a = ap.parse_args()
    hist = json.loads(HIST.read_text(encoding="utf-8")) if HIST.exists() else []
    if a.historico or not a.musica:
        cols = [i[0] for i in ITENS]
        print("mús " + " ".join(c[:9].rjust(9) for c in cols))
        print("ALVO" + " ".join((f"≥{lo}" if lo > 0 else f"≤{hi}").rjust(9) for _, _, lo, hi, _ in ITENS))
        for h in hist:
            print(f"{h['musica']:<4}" + " ".join(f"{h['medidas'].get(c, '—')!s:>9}" for c in cols) + f"  {h['acertos']}")
        return
    n = a.musica.zfill(2)
    d = next(M.glob(f"{n}_*"))
    m = medir(json.loads((d / "roteiro.json").read_text(encoding="utf-8")))
    ant = [h for h in hist if h["musica"] < n][-3:]
    linhas, falhas, piorou = [], [], []
    for k, rot, lo, hi, dica in ITENS:
        v = m[k]
        if k in SO_DA_19 and (int(n) < 19 or not _efeitos_ligados()):
            linhas.append((rot, v, "—", "não conta")); continue
        ok = lo <= v <= hi
        media = round(st.mean(h["medidas"][k] for h in ant), 2) if ant else None
        menor_melhor = hi < 99
        pior = media is not None and k not in FAIXA_FIXA and k not in SO_MINIMO and ((v > media) if menor_melhor else (v < media))
        linhas.append((rot, v, media, "ok" if ok else ("ABAIXO" if v < lo else "ACIMA")))
        if not ok:
            falhas.append((rot, dica))
        if pior:
            piorou.append(f"{rot}: {v} (média das 3 anteriores: {media})")
    conta = [l for l in linhas if l[3] != "não conta"]
    acertos = f"{sum(1 for l in conta if l[3] == 'ok')}/{len(conta)}"
    reg = {"musica": n, "titulo": json.loads((d / "ficha.json").read_text(encoding="utf-8"))["titulo"], "medidas": m,
           "acertos": acertos, "piorou": piorou}
    hist = sorted([h for h in hist if h["musica"] != n] + [reg], key=lambda h: h["musica"])
    HIST.write_text(json.dumps(hist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"PLACAR DE CENA {n} {reg['titulo']} — {acertos} dentro do alvo")
    print(f"{'medida':52s} {'nosso':>7} {'média 3 ant.':>12}  resultado")
    for rot, v, media, res in linhas:
        print(f"{rot:52s} {v!s:>7} {media!s:>12}  {res}")
    print("\nO QUE ENTRA EM CENA (conferir com a letra — tirar o que não é desta história):")
    for grupo, cont in inventario(json.loads((d / "roteiro.json").read_text(encoding="utf-8"))).items():
        print(f"  {grupo}: " + ", ".join(f"{k} ({v})" for k, v in cont.most_common()))
    if piorou:
        print("\nPIOROU em relação às 3 anteriores (não pode — refazer antes do storyboard):")
        for p in piorou:
            print(" -", p)
    if falhas:
        print("\nPARA MELHORAR:")
        for rot, dica in falhas:
            print(f" - {rot}: {dica}")
    if int(n) >= 19 and (piorou or falhas):
        sys.exit(1)


if __name__ == "__main__":
    main()

"""Andamento (BPM) de TODAS as nossas músicas × o canal de referência (Animadinhos), medido do mesmo jeito.

Pedido do usuário (02/12/2026): "reanalise o andamento de todas as músicas que geramos desde o início dos canais com o
canal de referência animadinhos".

Método (igual para todas, 90 s do meio da música, parte percussiva):
- `bpm`: librosa.beat.beat_track (prior padrão);
- `bpm_tg`: o pico do tempograma (autocorrelação do envelope de ataques) entre 60 e 220 BPM;
- `metade`/`dobro`: força do pulso na metade e no dobro do andamento (0–1, relativo ao pico) — mostra se a música "anda"
  no dobro (piseiro/pisadinha a 170) ou na metade (reggaeton/latino a 95) — o erro clássico de oitava;
- `densidade`: ataques por segundo (o quanto a batida é cheia);
- `pegada`: quanto o volume pulsa no ritmo (autocorrelação do envelope no período da batida).
Nossas: o take usado no vídeo (`projects/<canal>/epNN-*/musica/original.wav`); a ficha diz o BPM pedido ao Suno.
Uso: .venv/bin/python scripts/referencias/andamento.py  →  referencias/andamento.json + tabela na tela.
"""
from __future__ import annotations

import json
import re
import statistics as st
import sys
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SR = 22050
TRECHO = 90.0


def medir(wav: Path) -> dict:
    dur = librosa.get_duration(path=str(wav))
    ini = max(0.0, dur / 2 - TRECHO / 2)
    y, _ = librosa.load(str(wav), sr=SR, mono=True, offset=ini, duration=min(TRECHO, dur))
    yp = librosa.effects.percussive(y, margin=2.0)
    env = librosa.onset.onset_strength(y=yp, sr=SR, hop_length=512)
    tempo, beats = librosa.beat.beat_track(onset_envelope=env, sr=SR, hop_length=512)
    bpm = float(np.atleast_1d(tempo)[0])
    # tempograma médio → força por BPM
    tg = librosa.feature.tempogram(onset_envelope=env, sr=SR, hop_length=512, win_length=384)
    curva = tg.mean(axis=1)
    bpms = librosa.tempo_frequencies(tg.shape[0], sr=SR, hop_length=512)
    ok = (bpms >= 60) & (bpms <= 220)
    b_ok, c_ok = bpms[ok], curva[ok]
    pico = float(b_ok[int(np.argmax(c_ok))])

    def forca(alvo):
        i = int(np.argmin(np.abs(bpms - alvo)))
        return float(curva[max(0, i - 1):i + 2].max() / c_ok.max()) if 40 <= alvo <= 400 else 0.0

    onsets = librosa.onset.onset_detect(onset_envelope=env, sr=SR, hop_length=512)
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    lag = int(round(60.0 / bpm * SR / 512))
    r = rms - rms.mean()
    peg = float(np.dot(r[:-lag], r[lag:]) / (np.dot(r, r) + 1e-9)) if 0 < lag < len(r) // 2 else 0.0
    return {"dur": round(dur, 1), "bpm": round(bpm, 1), "bpm_tg": round(pico, 1),
            "metade": round(forca(bpm / 2), 2), "dobro": round(forca(bpm * 2), 2),
            "densidade": round(len(onsets) / (len(y) / SR), 2), "pegada": round(peg, 2)}


def nossas():
    out = []
    for canal in ("laurinha", "fofolucos"):
        fichas = {}
        for d in sorted((ROOT / "canais" / canal / "musicas").glob("[0-9][0-9]_*")):
            try:
                f = json.loads((d / "ficha.json").read_text())
                fichas[int(d.name[:2])] = f
            except Exception:
                pass
        for p in sorted((ROOT / "projects" / canal).glob("ep[0-9][0-9]-*")):
            if p.name.endswith("-short"):
                continue
            wav = p / "musica" / "original.wav"
            if not wav.exists():
                continue
            n = int(re.match(r"ep(\d+)", p.name).group(1))
            f = fichas.get(n, {})
            out.append({"canal": canal, "n": n, "nome": f.get("titulo") or p.name, "wav": wav,
                        "pedido": f.get("bpm"), "ritmo": f.get("ritmo")})
    return out


def referencias():
    pasta = ROOT / "referencias" / "animadinhos" / "audio"
    vistos, out = set(), []
    for w in sorted(pasta.glob("*.wav")):
        base = w.stem.replace("_full", "")
        if base in vistos:
            continue
        full = pasta / f"{base}_full.wav"
        vistos.add(base)
        out.append({"canal": "animadinhos", "n": 0, "nome": base, "wav": full if full.exists() else w})
    return out


def main():
    dest = ROOT / "referencias" / "andamento.json"
    cache = json.loads(dest.read_text()) if dest.exists() else {}
    todas = referencias() + nossas()
    for m in todas:
        chave = str(m["wav"].relative_to(ROOT))
        if chave not in cache:
            try:
                cache[chave] = medir(m["wav"])
            except Exception as e:  # noqa: BLE001
                print("falhou:", chave, e, file=sys.stderr)
                continue
            dest.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
            print("ok:", m["canal"], m["nome"], cache[chave]["bpm"], flush=True)
        m.update(cache[chave])
        m["wav"] = chave
    (ROOT / "referencias" / "andamento_tabela.json").write_text(json.dumps(todas, ensure_ascii=False, indent=1))
    for c in ("animadinhos", "laurinha", "fofolucos"):
        xs = [m["bpm"] for m in todas if m["canal"] == c and "bpm" in m]
        if xs:
            print(f"{c}: {len(xs)} músicas · mediana {st.median(xs):.0f} BPM · faixa {min(xs):.0f}–{max(xs):.0f}")


if __name__ == "__main__":
    main()

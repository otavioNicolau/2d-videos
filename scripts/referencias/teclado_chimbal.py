"""Raio-x do TECLADO e do CHIMBAL — o que deixa a batida do canal de referência viciante.

Pedido do usuário (02/12/2026): "a batida deles é bem viciante, até agora não conseguimos chegar no nível" · "teclado e
chimbal tornam viciante". Mede, com o mesmo método, as 18 referências (Animadinhos) e as nossas (faixas separadas pelo
Demucs em referencias/<grupo>/stems/htdemucs/<nome>/{drums,other,vocals,bass}.wav; 60 s do meio):

CHIMBAL (faixa de bateria, só o agudo > 7 kHz)
- padrao: força média em cada uma das 16 posições do compasso (X forte · x médio · . fraco), alinhado nas batidas
- dens: fração das semicolcheias com golpe (0,5 = colcheias, 1,0 = semicolcheias)
- acento_contra: força no contratempo ("e") ÷ força no tempo — > 1 = o "tsss" acentuado entre os tempos
- dinamica: variação de força entre os golpes (0 = máquina chapada; alto = acentos vivos)
- swing: atraso médio das semicolcheias fracas (% de uma semicolcheia; 0 = reto)
- aberto: duração do som depois do golpe (ms) — chimbal aberto/longo × fechado/curto
- nivel: agudo do chimbal em relação à bateria inteira (dB)
TECLADO (faixa "other" = tudo que não é bateria, baixo e voz)
- contra: fração dos ataques do teclado fora do tempo (contratempo/síncope)
- ataques: ataques por tempo
- staccato: o quanto o som cai logo depois do ataque (alto = acordes curtinhos e picados)
- riff: repetição do desenho de notas a cada 1 e 2 compassos (chroma; alto = um riff que volta igualzinho = gruda)
- brilho: centro do espectro (Hz)
- nivel_vs_voz / nivel_vs_bateria (dB)
Uso: .venv/bin/python scripts/referencias/teclado_chimbal.py → referencias/teclado_chimbal.json + tabela.
"""
from __future__ import annotations

import json
import statistics as st
from pathlib import Path

import librosa
import numpy as np
import scipy.signal as sg

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "referencias"
SR = 22050
HOP = 256
TRECHO = 60.0


def _load(p: Path, ini: float, dur: float):
    y, _ = librosa.load(str(p), sr=SR, mono=True, offset=ini, duration=dur)
    return y


def _db(a, b):
    return round(float(10 * np.log10((np.mean(a ** 2) + 1e-12) / (np.mean(b ** 2) + 1e-12))), 1)


def _grade(env, beats_f, n_sub=4):
    """força do envelope em cada semicolcheia, alinhada nas batidas medidas: matriz [compassos? não: tempos × 4]."""
    linhas = []
    for a, b in zip(beats_f[:-1], beats_f[1:]):
        passo = (b - a) / n_sub
        linha = []
        for k in range(n_sub):
            c = int(round(a + k * passo))
            j = max(1, int(passo * 0.35))
            linha.append(float(env[max(0, c - j):c + j + 1].max()) if c < len(env) else 0.0)
        linhas.append(linha)
    return np.array(linhas)


def medir(pasta: Path) -> dict | None:
    dr, ot, vo = pasta / "drums.wav", pasta / "other.wav", pasta / "vocals.wav"
    if not (dr.exists() and ot.exists()):
        return None
    dur = librosa.get_duration(path=str(dr))
    ini = max(0.0, dur / 2 - TRECHO / 2) if dur > TRECHO + 5 else 0.0
    d = _load(dr, ini, TRECHO)
    o = _load(ot, ini, TRECHO)
    v = _load(vo, ini, TRECHO) if vo.exists() else None
    # batidas pela bateria inteira
    env_all = librosa.onset.onset_strength(y=d, sr=SR, hop_length=HOP)
    tempo, beats = librosa.beat.beat_track(onset_envelope=env_all, sr=SR, hop_length=HOP)
    bpm = float(np.atleast_1d(tempo)[0])
    if len(beats) < 16:
        return None
    # ── CHIMBAL: agudo da bateria
    sos = sg.butter(6, 7000, btype="highpass", fs=SR, output="sos")
    hat = sg.sosfilt(sos, d)
    env_h = librosa.onset.onset_strength(y=hat, sr=SR, hop_length=HOP)
    env_h = env_h / (np.percentile(env_h, 99) + 1e-9)
    G = _grade(env_h, beats)                               # tempos × 4
    por_pos = G.mean(axis=0)
    limiar = 0.25
    dens = float((G > limiar).mean())
    acento = float(por_pos[2] / (por_pos[0] + 1e-9))
    golpes = G[G > limiar]
    dinamica = float(golpes.std() / (golpes.mean() + 1e-9)) if len(golpes) > 8 else 0.0
    # swing: onde cai o pico perto das semicolcheias fracas (posições 1 e 3)
    desvios = []
    for a, b in zip(beats[:-1], beats[1:]):
        passo = (b - a) / 4
        for k in (1, 3):
            c = a + k * passo
            j0, j1 = int(c - passo * 0.45), int(c + passo * 0.45)
            if j1 >= len(env_h) or j0 < 0:
                continue
            seg = env_h[j0:j1 + 1]
            if seg.max() > limiar:
                desvios.append((j0 + int(np.argmax(seg)) - c) / passo)
    swing = float(np.median(desvios) * 100) if desvios else 0.0
    # chimbal aberto: tempo até cair 12 dB depois dos golpes fortes
    rms_h = librosa.feature.rms(y=hat, hop_length=HOP)[0]
    picos, _ = sg.find_peaks(rms_h, height=np.percentile(rms_h, 80), distance=int(0.06 * SR / HOP))
    durs = []
    for p in picos[:400]:
        alvo = rms_h[p] / 4.0
        q = p
        while q < len(rms_h) - 1 and rms_h[q] > alvo and q - p < 60:
            q += 1
        durs.append((q - p) * HOP / SR * 1000)
    aberto = float(np.median(durs)) if durs else 0.0
    nivel_h = _db(hat, d)
    pad_h = "".join("X" if x > 0.66 * por_pos.max() else "x" if x > 0.33 * por_pos.max() else "." for x in np.tile(por_pos, 4))
    # ── TECLADO: faixa "other"
    env_o = librosa.onset.onset_strength(y=o, sr=SR, hop_length=HOP)
    env_o = env_o / (np.percentile(env_o, 99) + 1e-9)
    on = librosa.onset.onset_detect(onset_envelope=env_o, sr=SR, hop_length=HOP, backtrack=False)
    # fase de cada ataque dentro do tempo
    fases = []
    for t in on:
        i = np.searchsorted(beats, t) - 1
        if 0 <= i < len(beats) - 1:
            fases.append((t - beats[i]) / (beats[i + 1] - beats[i]))
    fases = np.array(fases)
    contra = float(np.mean((fases > 0.15) & (fases < 0.85))) if len(fases) else 0.0
    ataques = float(len(on) / max(1, len(beats) - 1))
    rms_o = librosa.feature.rms(y=o, hop_length=HOP)[0]
    st_ = []
    k100 = int(0.12 * SR / HOP)
    for t in on[:400]:
        if t + k100 < len(rms_o):
            st_.append(1 - rms_o[t + k100] / (rms_o[t:t + 3].max() + 1e-9))
    staccato = float(np.median(st_)) if st_ else 0.0
    G_o = _grade(env_o, beats)
    pos_o = G_o.mean(axis=0)
    pad_o = "".join("X" if x > 0.66 * pos_o.max() else "x" if x > 0.33 * pos_o.max() else "." for x in np.tile(pos_o, 4))
    chroma = librosa.feature.chroma_cqt(y=o, sr=SR, hop_length=HOP * 2)
    beats_c = (beats // 2).astype(int)
    cs = librosa.util.sync(chroma, beats_c, aggregate=np.mean)
    cs = cs / (np.linalg.norm(cs, axis=0, keepdims=True) + 1e-9)

    def rep(lag):
        if cs.shape[1] <= lag + 4:
            return 0.0
        return float(np.mean(np.sum(cs[:, :-lag] * cs[:, lag:], axis=0)))
    riff = round((rep(4) + rep(8)) / 2, 2)
    brilho = float(np.median(librosa.feature.spectral_centroid(y=o, sr=SR, hop_length=HOP)))
    return {"bpm": round(bpm, 1),
            "ch_padrao": pad_h, "ch_dens": round(dens, 2), "ch_acento_contra": round(acento, 2), "ch_dinamica": round(dinamica, 2),
            "ch_swing": round(swing, 1), "ch_aberto_ms": round(aberto), "ch_nivel_db": nivel_h,
            "tc_padrao": pad_o, "tc_contra": round(contra, 2), "tc_ataques": round(ataques, 2), "tc_staccato": round(staccato, 2),
            "tc_riff": riff, "tc_brilho": round(brilho), "tc_vs_voz_db": _db(o, v) if v is not None else None,
            "tc_vs_bateria_db": _db(o, d)}


def main():
    out = {"referencia": {}, "nossas": {}}
    for grupo, base in (("referencia", REF / "animadinhos" / "stems" / "htdemucs"), ("nossas", REF / "nossas" / "stems" / "htdemucs")):
        for p in sorted(base.iterdir()):
            r = medir(p)
            if r:
                out[grupo][p.name] = r
                print(grupo, p.name, r["bpm"], r["ch_padrao"][:16], r["tc_padrao"][:16], flush=True)
    (REF / "teclado_chimbal.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    chaves = [k for k in next(iter(out["referencia"].values())) if not k.endswith("padrao")]
    recentes = {k: v for k, v in out["nossas"].items()
                if (k.startswith("ep") and (("fofolucos" not in k) and int(k[2:4]) >= 29))}
    print("\nmediana     ", " ".join(f"{k:>16}" for k in chaves))
    for nome, g in (("referência", out["referencia"]), ("nossas todas", out["nossas"])):
        print(f"{nome:12}", " ".join(f"{st.median([x[k] for x in g.values() if x[k] is not None]):>16.2f}" for k in chaves))


if __name__ == "__main__":
    main()

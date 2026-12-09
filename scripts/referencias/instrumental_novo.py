"""TESTE: refaz o instrumental de uma música do Suno e mantém SÓ a voz (pedido do usuário, 07/12/2026: "faça um teste,
remova tudo, deixe apenas a voz e coloque tudo novamente").

Por quê: o Suno não obedece ao Style no que deixa a batida viciante (raio-x × Animadinhos em
canais/laurinha/musicas/REFERENCIA_ANIMADINHOS.md): chimbal BAIXINHO em GALOPE, bumbo sincopado "tum-TUM", palmas no
contratempo e teclado médio BOMBANDO em semicolcheia com o mesmo desenho a música toda. Aqui esses instrumentos são
sintetizados (sem amostras de terceiros), travados na grade de batidas da análise (song.json), seguindo os ACORDES que o
próprio Suno tocou (chroma das faixas baixo + instrumentos) e só onde o instrumental do Suno estava tocando (intro,
intervalos e o final seco ficam como no original). A voz do Suno entra INTEIRA (separada pelo Demucs).

Uso: .venv/bin/python scripts/referencias/instrumental_novo.py <projeto> <pasta das 4 faixas do Demucs> <saida.wav>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import librosa
import numpy as np
import scipy.signal as sg
import soundfile as sf

SR = 48000
NOTAS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


# ─────────────────────────── instrumentos sintetizados ───────────────────────────
def _env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / d)


def kick(vel=1.0):
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    f = 48 + 120 * np.exp(-t / 0.035)                   # bumbo de bateria eletrônica: o tom cai de 168 para 48 Hz
    ph = 2 * np.pi * np.cumsum(f) / SR
    corpo = np.sin(ph) * np.exp(-t / 0.22)
    click = np.random.default_rng(1).standard_normal(n) * np.exp(-t / 0.004) * 0.25
    return vel * np.tanh(1.6 * (corpo + click))


def clap(vel=1.0):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    ruido = np.random.default_rng(2).standard_normal(n)
    sos = sg.butter(2, [900, 3200], btype="bandpass", fs=SR, output="sos")
    r = sg.sosfilt(sos, ruido)
    env = np.zeros(n)
    for k, ofs in enumerate((0.0, 0.011, 0.022)):       # as três batidinhas da palma
        i = int(ofs * SR)
        env[i:] += np.exp(-(t[: n - i]) / (0.012 if k < 2 else 0.12))
    return vel * 0.9 * r * env / (np.abs(r * env).max() + 1e-9)


def hat(vel=1.0):
    n = int(0.07 * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(3).standard_normal(n)
    sos = sg.butter(4, 7500, btype="highpass", fs=SR, output="sos")
    return vel * 0.5 * sg.sosfilt(sos, r) * np.exp(-t / 0.018)


def baixo(freq, dur, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    serra = 2 * (t * freq % 1.0) - 1
    sub = np.sin(2 * np.pi * freq * t)
    sos = sg.butter(2, 420, btype="lowpass", fs=SR, output="sos")
    x = sg.sosfilt(sos, 0.55 * serra) + 0.8 * sub
    return vel * x * _env(n, 0.004, max(0.08, dur * 0.55))


def epiano(freqs, dur, vel=1.0):
    """piano elétrico de FM (o "teclado" brasileiro): portadora + moduladora 1:1 com índice que cai — som de sino macio."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in freqs:
        ind = 3.0 * np.exp(-t / 0.12)
        mod = np.sin(2 * np.pi * f * t)
        out += np.sin(2 * np.pi * f * t + ind * mod) * (1 + 0.2 * np.sin(2 * np.pi * 2 * f * t))
    return vel * out / max(1, len(freqs)) * _env(n, 0.003, 0.16)


def riff_nota(freq, dur, vel=1.0):
    """o RIFF agudo (teclado de brinquedo brilhante): quadrada suavizada, ataque seco, cai rápido."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    q = np.sign(np.sin(2 * np.pi * freq * t)) * 0.6 + 0.4 * np.sin(2 * np.pi * 2 * freq * t)
    sos = sg.butter(2, 5000, btype="lowpass", fs=SR, output="sos")
    return vel * sg.sosfilt(sos, q) * _env(n, 0.002, 0.11)


def _poe(buf, x, t0):
    i = int(t0 * SR)
    if i >= len(buf) or i < 0:
        return
    m = min(len(x), len(buf) - i)
    buf[i:i + m] += x[:m]


# ─────────────────────────── acordes do próprio take ───────────────────────────
def acordes(harm, bass, beats, passo=2):
    """um acorde (tônica, maior/menor) a cada `passo` batidas: chroma do instrumental, com a tônica puxada pelo baixo."""
    ch = librosa.feature.chroma_cqt(y=librosa.resample(harm, orig_sr=SR, target_sr=22050), sr=22050, hop_length=512)
    cb = librosa.feature.chroma_cqt(y=librosa.resample(bass, orig_sr=SR, target_sr=22050), sr=22050, hop_length=512)
    fr = librosa.time_to_frames(beats, sr=22050, hop_length=512)
    moldes = []
    for r in range(12):
        for q, iv in (("", (0, 4, 7)), ("m", (0, 3, 7))):
            v = np.zeros(12)
            v[[(r + i) % 12 for i in iv]] = 1.0
            moldes.append((r, q, v / np.linalg.norm(v)))
    out = []
    for k in range(0, len(fr) - 1, passo):
        a, b = fr[k], fr[min(k + passo, len(fr) - 1)]
        if b <= a:
            b = a + 1
        c = ch[:, a:b].mean(axis=1)
        c = c / (np.linalg.norm(c) + 1e-9)
        cbb = cb[:, a:b].mean(axis=1)
        best = max(moldes, key=lambda m: float(m[2] @ c) + 0.35 * cbb[m[0]] / (cbb.max() + 1e-9))
        out.append((beats[k], best[0], best[1]))
    # suaviza: um acorde que dura 2 batidas entre dois iguais vira o vizinho
    for i in range(1, len(out) - 1):
        if out[i - 1][1:] == out[i + 1][1:] != out[i][1:]:
            out[i] = (out[i][0], *out[i - 1][1:])
    return out


def main() -> None:
    proj, stems, saida = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    song = json.loads((proj / "analise" / "song.json").read_text())
    beats = np.array(song["beats"])
    fase = int(song.get("downbeat_phase", 0))

    def carrega(nome):
        y, _ = librosa.load(str(stems / f"{nome}.wav"), sr=SR, mono=False)
        return y if y.ndim == 2 else np.stack([y, y])
    voz, bat, bx, outros = (carrega(n) for n in ("vocals", "drums", "bass", "other"))
    n = voz.shape[1]
    # onde o instrumental do Suno estava tocando (por batida): só ali entra o nosso
    inst = (bat + bx + outros).mean(axis=0)
    rms = np.array([np.sqrt(np.mean(inst[int(a * SR):int(b * SR)] ** 2) + 1e-12) for a, b in zip(beats[:-1], beats[1:])])
    toca = rms > 0.18 * np.percentile(rms, 90)
    passo_t = np.median(np.diff(beats))
    ac = acordes(outros.mean(axis=0), bx.mean(axis=0), beats)
    print("acordes:", " ".join(f"{NOTAS[r]}{q}" for _, r, q in ac[:24]), "…")

    from collections import Counter
    maiores = Counter(r for _, r, q in ac if q == "")
    # tom = o acorde maior que tem o IV e o V também maiores na música (Gm–Bb–Eb–F → Bb)
    menores = Counter(r for _, r, q in ac if q == "m")
    def campo(r):                                       # quantas vezes tocaram os acordes do campo harmônico de r maior
        return (maiores[r] + maiores[(r + 5) % 12] + maiores[(r + 7) % 12]
                + menores[(r + 9) % 12] + menores[(r + 2) % 12] + menores[(r + 4) % 12])
    tonica = max(range(12), key=campo)
    print("tom (maior):", NOTAS[tonica])
    PENTA = (0, 2, 4, 7, 9)
    RIFF = {0: 4, 2: 3, 3: 2, 6: 3, 8: 4, 10: 2, 11: 1, 14: 2}   # posição → grau da pentatônica (o mesmo desenho sempre)
    R = np.zeros(n)
    D, B, K = np.zeros(n), np.zeros(n), np.zeros(n)
    BOMBO = (0, 3, 8, 11)                               # "tum-TUM" sincopado (semicolcheias do compasso)
    PALMA = {4: 1.0, 12: 1.0, 14: 0.45}                 # 2 e 4 + uma palminha de contratempo
    CHIMBAL = {0: 0.35, 2: 1.0, 3: 0.55}                # galope baixinho em cada tempo
    BAIXO = {0: 0, 3: 0, 6: 7, 8: 0, 11: 0, 14: 7}      # tônica e quinta pulando com o bumbo
    TECLA = {0: 1.0, 1: 0.55, 3: 0.8}                   # o teclado BOMBANDO em semicolcheia (mesmo desenho sempre)
    for bi in range(len(beats) - 1):
        if not toca[bi]:
            continue
        t0, dt = beats[bi], (beats[bi + 1] - beats[bi]) / 4
        pos_comp = ((bi - fase) % 4) * 4
        acorde = next((a for a in reversed(ac) if a[0] <= t0 + 1e-3), ac[0])
        raiz = acorde[1]
        terca = 3 if acorde[2] == "m" else 4
        f_baixo = 440 * 2 ** ((36 + (raiz if raiz < 7 else raiz - 12) + 12 - 69) / 12)   # tônica entre 55 e 98 Hz
        acorde_f = [523.25 * 2 ** (((raiz + i) % 12) / 12) for i in (0, terca, 7)]   # tríade uma oitava acima do dó central
        for s in range(4):
            st = pos_comp + s
            t = t0 + s * dt
            if st in BOMBO:
                _poe(D, kick(1.0 if st % 8 == 0 else 0.85), t)
            if st in PALMA:
                _poe(D, clap(PALMA[st]), t)
            if s in CHIMBAL:
                _poe(D, hat(CHIMBAL[s]), t)
            if st in BAIXO:
                _poe(B, baixo(f_baixo * (1.5 if BAIXO[st] == 7 else 1.0), dt * 2.6), t)
            if s in TECLA:
                _poe(K, epiano(acorde_f, dt * 1.6, TECLA[s]), t)
            if st in RIFF:
                g_ = PENTA[RIFF[st]]
                _poe(R, riff_nota(1046.5 * 2 ** (((tonica + g_) % 12) / 12), dt * 1.8, 0.9), t)
    # mistura com os pesos da referência (voz 41,5 · bateria 37,8 · baixo 11,1 · teclado 8,9 %) — energia média
    vm = voz.mean(axis=0)
    def e(x):
        return float(np.mean(x[np.abs(x) > 1e-4] ** 2)) if np.any(np.abs(x) > 1e-4) else 1e-9
    ev = e(vm)
    g = {k: np.sqrt(ev * p / 41.5 / e(x)) for k, x, p in (("bat", D, 37.8), ("bx", B, 11.1), ("tec", K, 6.5), ("riff", R, 3.5))}
    inst_novo = g["bat"] * D + g["bx"] * B + g["tec"] * K + g["riff"] * R
    mix = voz + np.stack([inst_novo, inst_novo])
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.9
    sf.write(str(saida), mix.T.astype(np.float32), SR)
    print(saida, f"{n / SR:.1f}s", {k: round(float(v), 3) for k, v in g.items()})


if __name__ == "__main__":
    main()

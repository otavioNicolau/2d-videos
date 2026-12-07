"""COMPILADÃO: junta vídeos longos já publicados num vídeo só (pedido do usuário, 04/12/2026: "Laurinha pode dividir em dois
vídeos e Fofolucos faça um — uma espécie de especial compiladão").

- A vinheta do canal entra UMA vez (no começo); das outras músicas sai só a vinheta (3,62 s Laurinha · 4,70 s Fofolucos)
  — a música de cada uma entra INTEIRA, do primeiro ao último segundo (regra: proibido cortar a música do Suno).
- Cada vídeo publicado já está masterizado em −14 LUFS: o compilado não mexe no volume.
- Saída: Vídeos\\<Canal>\\Especial NN <título>\\Vídeo longo\\ (mp4 + descrição com CAPÍTULOS + youtube.txt).
- 04/12: ler 20 vídeos e gravar 1,7 GB direto em /mnt/c (ponte WSL↔Windows) corrompeu a 1ª tentativa ("partial file",
  "Invalid NAL unit"). Agora: copia os vídeos para o disco do Linux, monta lá, DECODIFICA o resultado inteiro (zero erros),
  e só então copia para o Windows e confere o tamanho da cópia.

Uso: .venv/bin/python scripts/compilado.py <canal> <numero_especial> "<título>" <música> <música> …
     ex.: scripts/compilado.py laurinha 1 "Compilado da Laurinha e Luisinho 1" 20 21 … 39
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

VIDEOS = Path("/mnt/c/Users/DELL/Videos")
CANAIS = {"laurinha": ("Laurinha e Luisinho", 3.62), "fofolucos": ("Fofolucos", 4.70)}


def dur(p: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def mmss(t: float) -> str:
    t = int(round(t))
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


def main() -> None:
    canal, num, titulo, *musicas = sys.argv[1:]
    pasta_canal, vin = CANAIS[canal]
    base = VIDEOS / pasta_canal
    itens = []
    for m in musicas:
        d = next(base.glob(f"{int(m):02d} *"))
        mp4 = next((d / "Vídeo longo").glob("*.mp4"))
        itens.append((d.name[3:], mp4))
    destino = base / f"Especial {int(num):02d} {titulo}" / "Vídeo longo"
    destino.mkdir(parents=True, exist_ok=True)
    slug = f"especial-{int(num):02d}-{canal}"
    import shutil
    tmp = Path(__file__).resolve().parents[1] / "projects" / "_compilados" / slug
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    locais = []
    for i, (nome, mp4) in enumerate(itens):                     # cópia local (o ffmpeg não lê da ponte do Windows)
        dst = tmp / f"{i:02d}.mp4"
        shutil.copyfile(mp4, dst)
        if dst.stat().st_size != mp4.stat().st_size:
            raise SystemExit(f"cópia incompleta: {mp4}")
        err = subprocess.run(["ffmpeg", "-v", "error", "-i", str(dst), "-f", "null", "-"], capture_output=True, text=True).stderr
        if err.strip():                                            # a cópia veio estragada pela ponte: copia de novo
            shutil.copyfile(mp4, dst)
            err = subprocess.run(["ffmpeg", "-v", "error", "-i", str(dst), "-f", "null", "-"], capture_output=True, text=True).stderr
            if err.strip():
                raise SystemExit(f"vídeo de origem com erro: {mp4}\n{err[:400]}")
        locais.append((nome, dst))
    itens = locais
    saida = tmp / f"{slug}.mp4"
    # capítulos: a 1ª música começa no 0:00 (com a vinheta); as outras sem a vinheta
    caps, t = [], 0.0
    ins, fil = [], ""
    for i, (nome, mp4) in enumerate(itens):
        caps.append((t, nome))
        corte = 0.0 if i == 0 else vin
        t += dur(mp4) - corte
        ins += ["-i", str(mp4)]
        fil += (f"[{i}:v]trim=start={corte},setpts=PTS-STARTPTS,fps=30,format=yuv420p,setsar=1[v{i}];"
                f"[{i}:a]atrim=start={corte},asetpts=PTS-STARTPTS,aresample=48000[a{i}];")
    fil += "".join(f"[v{i}][a{i}]" for i in range(len(itens))) + f"concat=n={len(itens)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fil, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "256k",
                    "-movflags", "+faststart", str(saida)], check=True)
    erro = subprocess.run(["ffmpeg", "-v", "error", "-i", str(saida), "-f", "null", "-"], capture_output=True, text=True).stderr
    if erro.strip():
        raise SystemExit(f"o compilado saiu com erro de decodificação:\n{erro[:800]}")
    final = destino / f"{slug}.mp4"
    shutil.copyfile(saida, final)
    if subprocess.run(["cmp", "-s", str(saida), str(final)]).returncode != 0:     # a cópia no Windows é idêntica, byte a byte
        shutil.copyfile(saida, final)
        if subprocess.run(["cmp", "-s", str(saida), str(final)]).returncode != 0:
            raise SystemExit("a cópia para o Windows não ficou idêntica")
    total = dur(saida)
    capitulos = "\n".join(f"{mmss(a)} {n}" for a, n in caps)
    (destino / f"{slug}.capitulos.txt").write_text(capitulos + "\n", encoding="utf-8")
    for p in tmp.glob("[0-9][0-9].mp4"):
        p.unlink()
    print(f"{final}  ({mmss(total)}, {len(itens)} músicas) — conferido: decodifica sem erro")
    print(capitulos)


if __name__ == "__main__":
    main()

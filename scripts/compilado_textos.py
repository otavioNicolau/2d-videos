"""Textos do ESPECIAL COMPILADÃO (descrição com capítulos + configurações de envio) e a miniatura 1280×720 em JPG.

Uso: .venv/bin/python scripts/compilado_textos.py <pasta "Vídeo longo" do especial> <canal> <miniatura.png> "<título YouTube>"
Lê o <slug>.capitulos.txt que o scripts/compilado.py gravou.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

CANAL = {
    "laurinha": {"nome": "Laurinha e Luisinho", "emoji": "🐝", "playlist": "Músicas da Laurinha e Luisinho 🐝",
                 "convite": "Dança junto com a Laurinha e o Luisinho, as abelhinhas mais animadas do jardim!",
                 "tags": "#musicainfantil #laurinhaeluisinho #desenhoinfantil #musicaparacriancas #compilado"},
    "fofolucos": {"nome": "Fofolucos", "emoji": "👾", "playlist": "Músicas dos Fofolucos 👾",
                  "convite": "Dança junto com os monstrinhos da Vila Monstrinha: Bilu, Teco, Gogo, Mimi, Zuzu e Nhoque!",
                  "tags": "#musicainfantil #fofolucos #desenhoinfantil #musicaparacriancas #compilado"},
}


def main() -> None:
    pasta, canal, mini, titulo = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]
    c = CANAL[canal]
    cap = next(pasta.glob("*.capitulos.txt"))
    slug = cap.name.replace(".capitulos.txt", "")
    capitulos = cap.read_text(encoding="utf-8").strip()
    n = len(capitulos.splitlines())
    desc = f"""TÍTULO
{titulo}

DESCRIÇÃO
{titulo.split(' | ')[0]} {c['emoji']} {n} músicas seguidinhas para cantar e dançar! {c['convite']}
Músicas animadas com passinhos fáceis para crianças de 5 a 8 anos — dá pra dançar a tarde toda.

👍 Gostou? Dá um joinha e chama o papai e a mamãe pra se inscrever no canal!

CAPÍTULOS
{capitulos}

{c['tags']}
"""
    envio = f"""Configurações do envio:
- Público: SIM, é conteúdo para crianças
- Categoria: Música
- Idioma do vídeo: Português (Brasil)
- Miniatura: {slug}-1280x720.jpg
- Uso de IA (Studio → Atributos → "Uso de IA"): marcar SIM — as músicas (letra cantada e instrumental) são geradas por IA (Suno); declarar não reduz alcance nem monetização
- Capítulos: já estão na descrição (o YouTube cria sozinho a partir do 0:00)
- Músicas geradas no plano pago do Suno (uso comercial)

Playlists (adicionar o vídeo em):
- {c['playlist']}
- Compilados (criar se ainda não existir)
"""
    (pasta / f"{slug}.descricao.txt").write_text(desc, encoding="utf-8")
    (pasta / f"{slug}.youtube.txt").write_text(envio, encoding="utf-8")
    Image.open(mini).convert("RGB").resize((1280, 720)).save(pasta / f"{slug}-1280x720.jpg", quality=92)
    print(pasta / f"{slug}.descricao.txt")


if __name__ == "__main__":
    main()

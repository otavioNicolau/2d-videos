# Referência: Animadinhos × nossas músicas (análise de 18/11/2026)

Arquivos (fora do git, só consulta): `referencias/animadinhos/{videos,audio,stems,analise}` e `referencias/nossas/...`.
Programa: `scripts/referencias/analisar_referencias.py` (separação Demucs + reconhecedor de sons PANNs/AudioSet + librosa).
Para analisar mais músicas: pôr os vídeos em `referencias/animadinhos/videos`, extrair `audio/<nome>.wav` (60 s a partir de
15 s) e `audio/<nome>_full.wav` e rodar as etapas A e B.

## Resumo (medianas)

| Medida | Animadinhos (18) | Nossas 01–13 (Suno cru) |
|---|---|---|
| Peso das partes: voz / bateria / baixo / outros | **41 / 38 / 11 / 9 %** | **58 / 28 / 7 / 7 %** (voz alta demais, batida fraca) |
| Teclado, piano, órgão | 8 de 18 | 0 de 13 |
| Eletrônico (sintetizador, sampler, drum machine) | 6 de 18 | 0 de 13 |
| Efeitos de desenho (boing, sininho) | 4 de 18 | 0 de 13 |
| Violão/guitarra | 4 de 18 | 1 de 13 |
| Metais | 2 de 18 | 1 de 13 |
| Bateria acústica de banda | 4 de 18 | 9 de 13 |
| Percussão (chocalho, batucada) | 1 de 18 | 8 de 13 |
| Sanfona | 0 de 18 | 0 de 13 |
| Andamento | 94–199, **7 de 18 entre 94 e 117** (latino/reggaeton) | 85–161, quase todas 132–161 |
| Duração | mediana 2:47 | ~2:20 |
| Som: sub / presença / agudo / brilho | 15 / 5,9 / 0,7 / 0,3 % | 5,5 / 10,3 / 2,9 / 2,2 % (estridente) |

## Música por música (Animadinhos)

| Música | BPM | O que mais aparece | Estilo provável |
|---|---|---|---|
| Celular do Vovô | 117 | sintetizador, teclado, piano | latino/afro de teclado (suingueira) |
| Dança do Calango | 172 | teclado, sintetizador, piano | piseiro de teclado |
| Motoquinha | 94 | teclado, piano; "salsa" | reggaeton/latino |
| Dança do Esqueleto | 103 | sintetizador, drum machine, teclado | latino eletrônico |
| Patinho Quá-Quá | 97 | metais | latino com metais |
| Boi da Cara Preta | 110 | metais, sintetizador | swing com metais |
| ABC | 136 | drum machine, sampler, sintetizador | pop eletrônico |
| Nanda do Cabelão | 129 | drum machine, teclado, sintetizador | pop eletrônico |
| Pega-Pega | 129 | drum machine, sampler | pop eletrônico |
| Sapo Sapeca | 136 | sininho, boing, batida pesada | funk/eletrônico de brincadeira |
| Larguei a Chupeta | 103 | boing (forte), teclado, piano | pop de desenho |
| O Boi e a Vaca | 132 | teclado, piano, órgão | forró/brega de teclado |
| Contando de 1 a 10 | 152 | teclado, piano, órgão | marchinha de teclado |
| Teréu Théo Théo | 136 | bateria, teclado, piano | pop/axé |
| Boi Colorido | 140 | violão, bateria | sertanejo/boi |
| Morto-Vivo | 126 | violão, piano, bateria | pop com violão |
| Som dos Animais | ~100 | violão, bateria, teclado | sertanejo/country |
| Geladin | 96 | bateria acústica | pop-rock |

## Conclusões para o canal
1. Arranjo **enxuto**: batida forte + voz clara + um teclado/synth (ou violão). Nada de "banda completa".
2. Instrumento-base: **teclado** (piano, piano elétrico, órgão) ou **eletrônico** (synth, drum machine), com **efeitos de desenho**.
3. Voz e batida **empatadas** (41 × 38 %); as nossas saem com a voz muito na frente (58 × 28 %).
4. Falta o grupo **lento e dançante (94–117 BPM, latino/reggaeton)**.
5. Correção: o "contratempo" medido em 2 músicas não se confirmou nas 18 (chimbal e palmas em todas as colcheias).

## Temas (catálogo de 104 músicas × nossas 49) — 18/11/2026

| Tema | Animadinhos | Nossas |
|---|---|---|
| Comida | ~20 (19 %) | 2 (4 %) |
| Bichos | ~25 (24 %) — o **Boi** é série (7 músicas) | 12 (24 %) |
| Dança/brincadeira com comando | ~18 (17 %) | 17 (35 %) |
| Educativa e rotina | ~13 (12 %) | 13 (27 %) |
| Datas | ~15 (14 %) — São João 6 | 6 (12 %) — São João 1 |
| Personagem e humor (Bigodão, Nanda do Cabelão, Boi Chorão, Pavê ou Pacumê?) | ~13 (12 %) | quase nenhum |
| Título de som engraçado (Tchu Tcha, Parapapa, Abacaxi Xi Xi, Teréu Théo Théo) | ~1 em 8 | poucos |

## Como eles escrevem (leitura das 18 transcrições; texto delas fica só em referencias/, fora do git)

1. **Premissa engraçada em uma frase**, quase sempre um personagem com um exagero: o celular do vovô é enorme como um
   tijolo; a menina tem cabelo maior que um elefante; o menino só fala uma palavra; aonde a vaca vai o boi vai atrás.
2. **Molde que se repete trocando uma palavra** (o coração da letra): bicho + cor + travessura; "pega quem está de camisa
   <cor>"; "na fazenda tinha um <bicho> que fazia <som>" (cumulativa); "se a vaca vai pra <lugar>, o boi vai também";
   letra/número + palavra.
3. **Rima em todo par de versos**, palavras simples (botão/tijolão, contar/dançar, cabelão/chão, chupeta/careta).
4. **O bloco inteiro repete igual**: estrofe-história (6–8 versos) + refrão-título + parte de comando; depois TUDO de novo
   (verso 2 = verso 1). Por isso tão poucas linhas diferentes (~22).
5. **Uma voz narra** (eu ou ele/ela). Quase não há respostas: só "Vai!" antes do refrão, o nome do canal e um "Yeah!/Uuh!".
6. **Fala com quem assiste**: "pega quem está de camisa vermelha", "quem está feliz bate palminha", "se você entendeu me diga".
7. **Lição só como piada** (o boi pega quem faz xixi na cama; chupeta deixa o dente amarelo) — nunca explicação.
8. **Personagens do canal aparecem nas músicas dos outros** (o Billy gosta de sorvete, a Nanda e o cabelão) — universo comum.
9. Comandos simples e espaciais: "vai pro lado, vai pro outro", "se abaixar é morto, se levantar é vivo".

## Diferença das nossas letras
- Cada verso traz conteúdo novo (verso 1 ≠ verso 2 ≠ verso 3) e muita cena descrita (o que acontece no vídeo).
- Respostas entre parênteses em quase todo verso (~7 por 100 palavras × ~0,7 delas) — vira coro e "muita informação".
- Pouca rima; pouco "molde + troca"; mais curiosidade e lição explicada; dois personagens alternando.

## Gênero da casa (reanálise 19/11/2026 — usuário: "os Animadinhos têm um gênero próprio que usa esses instrumentos")
Classificador de gêneros (PANNs/AudioSet) nas 18 referências × nossas 01–20, top 3 por música:
- **Mistura (a música inteira):** referência = **"Funny music" em 18/18**, "Jingle" 8/18, "Happy music" 7/18, "Salsa" 5/18;
  **"Pop" e "Electronic" quase não aparecem (Electronic 3/18, Pop 2/18)**. Nossas = **Pop 18/20**, Funny 15/20, **Electronic 14/20**.
- **Só o instrumental:** referência = **Funk 10/18** (groove sincopado), **Swing 6/18** (jazzístico: sax/metais),
  **Video game music 5/18** (melodia de synth de videogame), Salsa/Latin 5/18, Jazz 3/18. Nossas = Electronic 9/20,
  África/Afrobeat 15/20, Disco/Dance/House.
- Instrumentos: teclado/piano 15/18, synth 13/18, bateria ~8/18, sax/metais 3–6/18 (nossas: sax zero).
- Andamento: 94–199 BPM, mediana 129. Duração 2:11–3:33, mediana 2:46.

**Leitura:** o "gênero Animadinhos" é **música engraçada de desenho / jingle infantil** com groove de **funk + swing**
(sax e metais curtos, piano e teclado saltitantes, melodia de synth de videogame, toques latinos), sempre com cara de
comédia. As nossas, desde o E2, foram para **pop/eletrônico** (house, disco, afrobeat) — é isso que soa diferente.

## Andamento reanalisado — todas as nossas × Animadinhos (02/12/2026)
Pedido do usuário: "reanalise o andamento de todas as músicas que geramos desde o início dos canais com o canal de
referência". Mesmo método para todas (`scripts/referencias/andamento.py`: 90 s do meio, parte percussiva, librosa;
precisão ±4 BPM — os valores caem em degraus 129/136/144). Dados em `referencias/andamento_tabela.json`.

| | Animadinhos (18) | Laurinha 01–38 | Fofolucos 01–13 |
|---|---|---|---|
| Mediana | **126** | 136 | 136 |
| Abaixo de 120 (groove latino/reggaeton, ~95–117) | **7 de 18 (39 %)** | 6 de 38 (todas antes de 21/11) | 1 de 13 (a 03) |
| 120–145 | 9 de 18 | 24 de 38 | 12 de 13 |
| Acima de 145 (piseiro/marchinha/frevo) | 2 de 18 | 8 de 38 (todas antes de 21/11) | 0 |
| Andamentos diferentes | 11 | 9 | 4 |
| Densidade de ataques / pegada | 5,0 / 0,32 | 5,0 / 0,38 | 5,0 / 0,43 |

- **Desde 21/11 (regra 130–140 BPM) TODAS as nossas saem a ~136**: Laurinha 29–38 = 136 ou 144; Fofolucos 04–13 = 136
  (10 de 10). O Suno arredonda o pedido de 130–136 para ~136. Resultado: o canal soa sempre no mesmo passo.
- **A referência varia de música para música** (96 a 172) e tem um grupo forte LENTO-DANÇANTE (Geladin 96, Patinho
  99, Som dos Animais 99, Dança do Esqueleto 103, Larguei a Chupeta 103, Boi da Cara Preta 112, Celular 117): pulso de
  ~100 com o chimbal/teclado no DOBRO (força do dobro ≈ 1,0) — balança gostoso sem ser corrido.
- A "Dança do Esqueleto" deles anda a **103** (sentido 206 no chimbal); a nossa Esqueletinho saiu a 136.
- Densidade e pegada iguais às deles: o que falta não é batida, é **variedade de andamento**.

## Teclado e chimbal — por que a batida deles vicia (02/12/2026)
Usuário: "a batida deles é bem viciante, até agora não conseguimos chegar no nível" · "teclado e chimbal tornam
viciante". Medido com `scripts/referencias/teclado_chimbal.py` (faixas do Demucs, 60 s do meio; dados em
`referencias/teclado_chimbal.json`). Medianas:

| | Animadinhos (18) | Laurinha 29–38 | Fofolucos 04–13 |
|---|---|---|---|
| Chimbal: desenho | **varia por música**: colcheias, galope "tiki-tá" (`Xx.X`), 3-3-2 (`X..x`), semicolcheias | **o mesmo em quase todas**: colcheia reta `X.X.` (16 de 20) | idem |
| Chimbal: volume dentro da bateria | **−22,5 dB** (tiquezinho baixo; bumbo e caixa mandam) | −16 dB (6 dB mais alto) | −17 dB |
| Chimbal: acento no contratempo | 0,57 | 0,72 ("tss" marcado) | 0,68 |
| Teclado: riff que volta igualzinho (1–2 compassos) | **0,89** | 0,80 | 0,81 |
| Teclado: ataques por tempo | **1,96** (bombando em semicolcheia `XXxX` em 7 de 18) | 1,67 | 1,77 |
| Teclado: desenho | piano/órgão pulsando junto com a batida | acorde picado só no contratempo `x.X.` (ska) | idem |
| Teclado: brilho (centro do espectro) | **1 760 Hz** (médio, quente: piano, órgão) | 2 290 Hz (agudo, fino) | 2 030 Hz |
| Teclado × voz / × bateria | −6,5 / −6,5 dB | −3,3 / −3,5 dB | −2,3 / −3,5 dB |

Leitura: o viciante deles é **um riff de teclado curto, no médio, que volta IDÊNTICO a música inteira, pulsando em
semicolcheia junto com a batida**, e um **chimbal baixinho com desenho próprio de cada música** (galope, 3-3-2…) por
baixo de bumbo e caixa fortes. O nosso Style ("BRIGHT HIGH-PITCHED keyboard", "keyboard stabs on the off-beats",
"LOTS of keyboard") gera o contrário: teclado agudo e picado no contratempo, alto demais em relação à bateria, e o
mesmo chimbal reto em toda música.

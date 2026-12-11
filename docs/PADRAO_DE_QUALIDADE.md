# Padrão de qualidade e melhoria contínua — Laurinha e Luisinho

**Regra do dono do canal (16/11/2026): nada de rascunho. Toda entrega tem qualidade profissional, e cada clipe tem que sair
melhor que o anterior.** Este documento é obrigatório, como a [BIBLIA_VISUAL.md](../BIBLIA_VISUAL.md) e a
[BIBLIA_MUSICAL.md](../canais/laurinha/musicas/BIBLIA_MUSICAL.md).

## 1. O que nunca se entrega
- Cena genérica que não ilustra o verso (dança "de enchimento" no lugar da ação da letra).
- Movimento repetido, pula-pula, giro de corpo sem motivo, gesto escondido atrás da cabeça.
- Objeto, cenário ou personagem que "quase" parece o que é (a banana tem que parecer banana na hora).
- Vídeo com imagem fora de sincronia com o som, quadro preto, plano faltando ou sobrando.
- Qualquer coisa que eu não tenha olhado quadro a quadro antes.

## 2. Como cada clipe é feito (sem atalho)
1. **Roteiro verso a verso** (`musicas/<música>/roteiro.json`) cobrindo **todas** as partes da música: cada verso vira uma
   imagem com ação, objeto e cenário da letra; dança só no refrão e nos intervalos, com coreografia ligada à letra.
   O sistema recusa montar o clipe se faltar roteiro para alguma parte.
2. **Biblioteca antes do clipe:** se a letra pede um objeto, cenário, ação ou personagem que não existe, ele é desenhado no
   estilo da bíblia e conferido numa prancha **antes** de entrar no clipe.
3. **Storyboard completo** mostrado ao dono do canal antes do render (≈1 h).
4. **Render** e **conferência** (seção 3) antes de entregar.

## 3. Conferência obrigatória antes de mostrar qualquer coisa
- [ ] Cada verso: a imagem mostra o que a letra diz? (ler o storyboard verso a verso)
- [ ] Objetos e personagens reconhecíveis à primeira vista, inclusive em tamanho pequeno
- [ ] Gestos visíveis (fora da cabeça), sem pula-pula, sem tremelique, pés no chão depois de pousar
- [ ] Ninguém pisa na água, atravessa móvel ou some na borda sem querer
- [ ] Legenda = letra exata (sem marcações do Suno, sem parênteses)
- [ ] Número de quadros de cada plano = duração × 30; vídeo e áudio com a mesma duração e o TAMANHO certo (`ffprobe`: 1920×1080 ou 1080×1920 no Short)
- [ ] Quadros extraídos do MP4 final em pelo menos 10 momentos e olhados um a um
- [ ] Testes do projeto passando

## 4. Registro de lições (cada erro vira prevenção)
| Data | Problema percebido | Causa | Correção | Prevenção |
|---|---|---|---|---|
| 16/11 | Danças estranhas e repetitivas "pulando"; tremelique em 0:27 | passos feitos para outros personagens (giro ±0,3 por batida; pulo de 95 px) | passos próprios das muriçocas, de frente | dança só no refrão, ligada à letra (ADR-0016) |
| 16/11 | Animação fora do contexto da música | rascunho automático genérico | roteiro verso a verso + biblioteca de objetos | sistema recusa montar sem roteiro completo |
| 16/11 | Gestos não apareciam | braços curtos para a cabeça grande | braços ~30% mais longos | conferir gestos na tira de ações antes do clipe |
| 16/11 | Porta da casinha de cabeça para baixo | suavização arredondava a base do polígono | arco desenhado explicitamente | formas retas sempre amostradas (sem suavização) |
| 16/11 | Banana estranha (meia-lua / anel) | desenho geométrico simples demais | banana clássica com cabinho; mordida = descascada | todo objeto novo passa por prancha antes do clipe |
| 16/11 | Personagens flutuando depois de pousar | voo usava o ciclo do pássaro antigo | ciclo de voo próprio que pousa de verdade | conferir pouso no storyboard |
| 16/11 | Parênteses do coro na legenda | texto do Suno usado direto | legenda sem marcações | item da conferência |
| 16/11 | Risco de 1 s de dessincronia a partir de 1:41 | tela dividida guardava quadros antigos | pasta limpa + trava de duração na montagem | item da conferência (quadros × duração) |
| 16/11 | Voz da vinheta robotizada (2×) | voz sintetizada no estúdio; depois voz separada da música (Demucs) e recortada | áudio do Suno usado como veio, sem processar | **nunca usar voz separada/recortada para ouvir** — separação só para análise (boca, letra); fala sempre do Suno, inteira |
| 16/11 | Corte da vinheta pegou o fim do "Luisinho" anterior | corte pela grade de batidas, não pela voz | corte dentro das pausas de respiração da voz | cortes de fala/canto sempre nas pausas da voz (nunca só pela batida) |
| 16/11 | 1º render do Short saiu deitado e esticado | o Godot grava no tamanho de tela fixo do projeto (1920×1080) | `override.cfg` com o tamanho do vídeo durante a gravação | conferir `ffprobe` (largura × altura) de todo vídeo antes de entregar |
| 16/11 | Storyboard do Short ep02: turma de 4 cortada nas bordas, Formiguinha andando para cima da Laurinha, câmera parada enquanto a Laurinha voava | verticalização só enfileirava a 320 (cabem 2 em 1080) e não levava o destino de quem anda nem a câmera junto | 3+ personagens = foto de grupo (dupla na frente, convidados atrás e acima), parado no fundo sai, destino de andar/voar acompanha, câmera segue quem se move, panorâmica com objetos | conferir o storyboard vertical plano a plano antes do render (borda, rosto coberto, quem se move) |
| 16/11 | Sorriso Brilhante: v1 com base em tom menor; v2 cantou "Launinha" | rock pedia "distorted electric guitars" (puxa riff sombrio); a regra "Lau-ri-nha" da bíblia não estava no gerador | rock com guitarra pop-punk em tom maior; "minor key" e "fade out" no Exclude de todo o canal; o gerador escreve "Lau-ri-nha" no que é cantado | medir o tom da BASE (sem voz) quando o rock/guitarra der "menor"; regra da bíblia que não está no código não vale |
| 17/11 | Miniaturas só amarelas, sem nenhuma imagem da música (usuário comparou com canais grandes) | miniatura fixa: raios amarelos + dupla de braços para cima, igual em todo vídeo | raios em 6 cores fortes, personagem-destaque em close com o objeto da música na mão, objetos-tema grandes, título branco/amarelo com contorno escuro no canto superior direito, canto inferior direito livre (duração) | cada ficha publicada tem `youtube.miniatura_cena` (teste obriga); conferir a miniatura junto com as dos outros vídeos antes de entregar |
| 17/11 | Fundo igual em todas as miniaturas (mesmas cores e raios) | uma paleta e um formato fixos no código | paleta e formato por música na ficha (raios, faixas, círculo, anéis) e lado do destaque alternando | teste impede repetir cores ou combinação de fundo |
| 17/11 | Olho da Laurinha/Luisinho "errado" com o rosto meio virado (olho de trás espremido na borda, cara de vesga) e de perfil (olho e boca no contorno) | olhos e boca seguiam a esfera da cabeça à risca | olho quase não deforma, para num limite seguro dentro da cabeça, o de trás some antes de espremer (o da frente nunca); boca com o mesmo limite | teste varre giros de −1 a 1; ao mexer na cabeça, conferir a prancha de giros (0, ±0,3, ±0,45, ±1) |
| 17/11 | Rosto quase de frente com um olho só; piscada que some ou fica pela metade (cara de sono) | correção anterior escondia o olho de trás a partir do giro 0,37; piscada de 2 quadros com o desenho exposto em 2s, lid 0,92 (fresta branca) e intervalo fixo | rosto inteiro anda para o lado do giro, dois olhos até o perfil (0,7); piscada meio → fechado → fechado → abrindo em 1s, olho fechado em curvinha, intervalos sorteados 2,3–4,6 s com piscada dupla às vezes, ritmo próprio de cada personagem | teste dos dois olhos e da piscada; prancha de giros + piscada ao mexer no rosto |
| 17/11 | Sessão fechada no meio do render deixou .json vazios (qa, drawings, sing) e o build da 08 travou; árvore de Natal com topo cortado no vídeo (não aparece no storyboard) | gravação interrompida; nível desenhado em quadro fixo (LEVEL_CANVAS 900 acima do chão) | build apaga .json vazios e refaz a cena; árvore e Papai Noel escalados; teste de todo objeto caber no quadro | conferir os quadros do vídeo final de toda cena com objeto alto |
| 07/12 | Laurinha 40: presente e personagens "em cima" do canteiro de flores | canteiro com a base na frente da linha dos pés (y > chão) mas desenhado atrás dos personagens | canteiro e moita atrás da linha dos pés (y < chão), canteiro no lado oposto ao objeto da cena | objeto de chão atrás dos personagens sempre com a base acima da linha dos pés; conferir a prancha procurando "pisando em cima" |
| 07/12 | Laurinha 40: lupa na mão do Luisinho sem estar na letra | objeto inventado no roteiro para "procurar" | lupa removida; ele procura guiado pela voz da Laurinha | só entra objeto que a letra pede ou que a cena precisa para ser entendida; na dúvida, sem objeto |
| 07/12 | Passo "abana" saía como braços cruzados | mãos dentro do contorno da cabeça ficam escondidas (a cabeça é desenhada por cima) | mãos para fora da cabeça (x ±180–200) | passo novo com as mãos perto do rosto: conferir na prancha se as mãos aparecem |
| 07/12 | Sol cortado/gigante e objetos enormes na Laurinha | a escala 1,7 da Laurinha vale também para os objetos | sol e objetos reposicionados e com profundidade menor | todo objeto novo da Laurinha conferido na prancha já na escala 1,7 |
| 07/12 | Análise da 40 errada (refrão 2 adiantado, intervalo de 14 s perdido, último refrão com 4 linhas) | o Suno juntou partes e a análise automática seguiu a letra escrita | linhas refeitas pelas palavras do Whisper | depois de `song analyze`, conferir início de cada seção contra o take; `musica medir` não copia o wav para versoes/ (copiar à mão) |
| 07/12 | "Conteúdo sem empenho, feito de qualquer jeito": cenas de outros vídeos (polo gelado com pinguim, praia, parque, rua com semáforo, ventilador no gramado, gato, festa) entrando numa história que se passa no jardim | o placar de cena exigia não ficar abaixo da MÉDIA das 3 anteriores em cenários, coadjuvantes e tipos de objeto — o jeito fácil de subir o número era reaproveitar cenário/bicho de outro vídeo | 40 inteira no jardim da vovó (o "frio" é o canto longe do presente com neve); Short da Sopa só na cozinha e na mesa do jantar; placar: esses itens valem só pelo mínimo | placar_cena lista "O QUE ENTRA EM CENA" — conferir item a item com a letra; reutilizar só o que está no contexto da cena; a evolução vem de dentro da história (ações, câmera, continuidade entre refrões) |
| 09/12 | Fofolucos 16: personagem puxando o lençol de FORA do varal (Teco, Mimi, Zuzu ao lado dos postes); lençol subindo devagar e o Teco "sem rosto" por 1 s; plano com a mesma arrumação do anterior | posição dos atores escolhida sem conferir onde fica cada lençol no prop (largura × profundidade); tempo da saída do lençol esticado até a metade do plano | atores na frente do lençol que somem; lençol sai em 0,65 s; plano "E se cobriu" mudado de lugar | objeto que o ator pega/puxa: calcular o x da peça no prop (x + offset × depth) e pôr a mão nela; transição que esconde o rosto ≤ 0,7 s; placar: conferir arrumação repetida antes do storyboard |
| 09/12 | Laurinha 41: a piada do fim do 2º verso ("os óculos tão na cabeça!") repetia a da 29 ("Cadê os meus óculos? … Tava na cabeça dela!") — vista só depois do take gravado (usuário decidiu manter o take 4,7) | letra reescrita sem procurar a piada/virada nas letras já publicadas | take mantido; no roteiro a cena é diferente da 29 (abelhinha no jardim, a vovó aponta) | ANTES de mandar para o Suno: `grep` das palavras-chave da piada/virada e do gancho em canais/<canal>/musicas/*/letra.txt — piada repetida = trocar antes de gerar |
| 11/12 | Usuário percebeu o Suno "perdendo a rima" em várias músicas (Laurinha 29+, quase todos os Fofolucos) | o verso 2 virou história nova escrita sem medir: outras sílabas e outra tônica final (verso 1 paroxítono × verso 2 oxítono) na mesma melodia | regra "métrica" no `musica checar` (sílabas poéticas + tônica, linha a linha); Fofolucos 17 com o verso 2 reescrito antes do Suno | escrever o verso 2 em cima do molde do verso 1 (mesmas sílabas ±1, mesma tônica final em cada linha); aviso de métrica zerado antes de gerar |

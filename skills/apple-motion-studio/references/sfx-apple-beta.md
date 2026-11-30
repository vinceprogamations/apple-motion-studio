# SFX APPLE (BETA) — música e direção de som para motion de produto

> Pesquisa do usuário (30/11/2026), incorporada à skill. Leia **só a seção da decisão atual** (tabela abaixo). Convenção: o que a
> fonte registra vem como fato com link; **Leitura editorial** e **Aplicação** são adaptações deste estúdio, não práticas confirmadas
> da Apple. Modo, registro e comparação A/B: `scripts/direcao_som.py`; regras gerais de som: `references/sound.md`.

Referência editorial para o Claude. O nome identifica uma opção interna da apple-motion-studio. A meta é realizar a ideia sonora de cada filme com a precisão observada nas referências. As decisões de produção e os testes abaixo são adaptações para este estúdio. As fontes documentam campanhas e escolhas específicas, sem acesso às sessões de mixagem da Apple.

## Consulta por necessidade

| Decisão agora | Leia |
|---|---|
| Qual opção oferecer e quem decide? | Os três modos |
| Escolher a música antes do storyboard | Música que resolve o briefing |
| Criar conceito de lançamento, clipe ou Reel | Caderno de casos |
| Um efeito está genérico ou cansativo | Gesto, timbre e repetição |
| Montar o trecho no estúdio | Sessão de trabalho no REAPER |
| Avaliar se funcionou | Escuta e entrega |

## Os três modos

Pergunta ao usuário quando houver uma decisão aberta: **Que direção de som você quer para este filme?** (texto e regras de quando perguntar:
`python scripts/direcao_som.py pergunta` / `estado <projeto>`; a resposta vai para `studio-state.json` com `briefing.py registrar` ou `direcao_som.py escolher`).

1. **Claude decide.** O Claude escolhe música e efeitos segundo o briefing e entrega a mix que considera melhor. Mantém o acabamento e o QA habituais.
2. **Direção sonora aprofundada.** O Claude investiga duas leituras genuinamente diferentes para um trecho decisivo. Por exemplo, a música conduz a revelação em uma leitura e o som do objeto assume a frente na outra. Compara prévias curtas em contexto e leva a melhor ao filme inteiro. Comunica o motivo em uma frase. A escuta e a experimentação extras se concentram onde podem mudar a escolha.
3. **SFX APPLE (BETA).** O Claude escolhe o princípio deste guia que serve ao briefing, cria uma paleta própria e dirige música, pausas, materiais e efeitos a partir dele. A identidade sonora pertence à marca do usuário. Cada produção pode soar diferente.

As três opções descrevem abordagens de produção. O nível técnico de entrega é comum. Respeitar escolha explícita, autonomia delegada e decisões reservadas, como uma música que o cliente ainda vai escolher. Retomar pela escolha registrada. Um pedido somente de texto ou diagnóstico não pede menu de produção de som.

## Caderno de casos

### 1. Lançamento de produto — Introducing iPhone 11

A ficha da campanha descreve um dia de impactos, respingos e uso cotidiano, filmado como aventura do ponto de vista do aparelho. Uma versão feita para o filme de *Brazooka*, do NVDES, acompanha som físico incisivo e fotografia macro. A categoria de premiação registra música licenciada/adaptada. **Leitura editorial:** o ponto de vista do objeto justifica a intensidade. Para um produto 3D, decida se o público está junto da superfície, do outro lado da mesa ou acompanhando a mão da pessoa. Essa decisão orienta a presença do contato, o tamanho da ressonância e o espaço deixado à música. [Ficha da campanha — The One Show](https://www.oneclub.org/awards/theoneshow/-award/37566/introducing-iphone-11/)

### 2. Abertura de evento — Start Up

A produção reuniu sons de 45 anos de produtos Apple. A. G. Cook transformou esse material em música para a abertura. **Leitura editorial:** o interesse está em tornar o próprio produto reconhecível dentro de uma composição rítmica. **Aplicação:** para uma marca com acervo próprio, uma única ação característica pode emprestar um ataque à batida de uma trilha já licenciada. Verifique se a licença permite a edição pretendida. O cliente deste estúdio aceita música existente e não pede composição original por padrão. [D&AD — Start Up](https://www.dandad.org/work/d-ad-awards-archive/event-opener-start-up-45-years-of-apple-sounds)

### 3. Filme publicitário — Quiet the Noise

No filme dos AirPods, as fontes de ruído da cidade se afastam fisicamente da protagonista. A mudança do ambiente torna perceptível o benefício do produto. **Aplicação:** para um SaaS, isso sugere uma experiência concreta: o ruído de várias solicitações pode diminuir assim que o sistema as organiza. Faça a transformação coincidir com a prova visual. Se a cena anterior já for tranquila, descubra outra forma de revelar o benefício. [D&AD — Quiet the Noise](https://www.dandad.org/work/d-ad-awards-archive/airpods-quiet-the-noise)

### 4. Clipe e peça de campanha — get him back!

O clipe de Olivia Rodrigo e a peça Shot on iPhone 15 Pro publicada pela Apple oferecem dois objetos de estudo da mesma colaboração. No clipe, a canção tem seu próprio arco e as múltiplas versões da artista dão forma à ambivalência da letra. Na peça da marca, a realização com a câmera também vira assunto. **Aplicação:** marque uma frase cuja interpretação muda com a imagem. Em um vídeo guiado por música, use o sentido da frase, a respiração e a mudança de seção como opções de corte, além da batida. Avalie SFX entre frases quando houver letra ou locução relevante. [Clipe oficial da artista](https://www.youtube.com/watch?v=ZsJ-BHohXRI) · [Peça oficial da Apple](https://www.youtube.com/watch?v=-sDgnNXFPkg)

### 5. Reel — Rangoli’s got rhythm

A legenda da publicação de Diwali encomendada pela Apple credita a música *Kehna Hi Kya*, originalmente composta por A. R. Rahman, a coreografia e a captação no iPhone. A equipe articulou dança, música e cor em torno do rangoli. **Aplicação:** para um Reel, procure a relação específica que torna aquele assunto memorável. Uma faixa ligada à ideia cultural ou ao gesto central pode oferecer mais identidade que um áudio escolhido apenas por estar em alta. A evidência aqui é a legenda pública e seus créditos. Eles não revelam a mix, os níveis ou quais efeitos foram gravados separadamente. [Reel da Apple](https://www.instagram.com/apple/reel/DP_2EEKkat9/) · [Registro público da legenda e créditos](https://www.linkedin.com/posts/neha-sawjani-09a9459_apple-on-instagram-rangolis-got-rhythm-activity-7386709024458719232-yOa2)

### 6. Dois filmes sociais — Snails in Love e Water and Light

A supervisora/empresa de licenciamento Marmoset documenta duas colaborações no Instagram. *The Unwritten Law*, de Al Hazan, acompanha um romance de caracóis em cenários em miniatura. *Opus 17*, de Sun Shapes, foi usada na peça sobre fotografia de água e luz de Christy Lee Rogers. São publicações sociais anteriores ao formato Reels. O par serve para treinar repertório: dois filmes da mesma marca justificaram escolhas musicais inteiramente diferentes. **Aplicação:** para a próxima produção, procure a faixa pelo ponto de vista da cena, por exemplo “romance levado a sério em escala minúscula”. Uma busca só por “premium tech” perderia essa possibilidade. [Relato da empresa que colocou as músicas nas campanhas](https://www.marmosetmusic.com/journal/apple-marmoset-music-placement/)

### 7. Som de produto — material, parentesco e repetição

Na demonstração da WWDC, a Apple parte de gravações de uma torradeira e testa candidatos a notificação no dispositivo. Um ruído característico é áspero para escuta frequente. A equipe remove o trecho e experimenta a combinação restante. Na entrevista de Hugo Verweij e Billy Sorrentino, os sinais de cancelamento e transparência dos AirPods evocam fechamento e abertura. No toque *Reflection*, a ambiência surge antes das notas. **Aplicação:** essas são decisões de montagem transferíveis: escolher o fragmento, decidir qual camada chega primeiro e adequar a forma sonora à ação. O uso cotidiano de uma notificação e a escuta única de um filme têm exigências diferentes. [Apple WWDC — Designing Sound](https://developer.apple.com/videos/play/wwdc2017/803/) · [Entrevista com exemplos sonoros — Twenty Thousand Hertz](https://www.20k.org/episodes/the-sound-of-apple-2)

## O que profissionais ensinam sobre atenção

**Randy Thom — ponto de vista.** Em *Designing a Movie for Sound*, o designer argumenta que roteiro, perspectiva e montagem podem criar oportunidades reais para o áudio. Aplicação no estúdio: durante o storyboard, nomeie o que o personagem ou espectador passa a ouvir na virada. Deixe a edição dos efeitos para a animação final, com os quadros de contato definidos. [Ensaio do autor](https://randythom.blog/2017/05/05/designing-a-movie-for-sound/)

**Walter Murch — clareza em uma mix densa.** Murch descreve um contínuo entre sons que trazem informação, como a fala, e sons percebidos musicalmente. Um mesmo efeito pode ocupar posições diferentes conforme a montagem. Aplicação: se voz, letra, confirmação e batida aparecem no mesmo instante, identifique o que exige atenção consciente. Desloque ou simplifique uma camada e ouça se agora se entende a palavra de primeira. Uma passagem densa também pode funcionar quando as funções são complementares. [Walter Murch — Dense Clarity, no Transom](https://transom.org/2005/walter-murch/)

**Hugo Verweij e Billy Sorrentino — seleção e significado.** A equipe relata que descarta muitos momentos candidatos a receber som. Ao criar reações em Mensagens, usou o contorno da risada como inspiração para síntese. Aplicação: para uma interface fictícia, procure gesto, textura ou emoção que possam originar o efeito. Uma fonte eletrônica pode dar identidade tão bem quanto uma gravação física. [Entrevista com a equipe de design da Apple](https://www.20k.org/episodes/the-sound-of-apple-2)

## Música que resolve o briefing

- No estágio de textos e música, formule uma hipótese audível. Exemplo: “a faixa segura a tensão até a primeira confirmação e ganha espaço quando a equipe volta a agir”. Uma descrição assim orienta a busca melhor que “épica, moderna, premium”.
- Confira o trecho que realmente cabe no filme. Uma faixa excelente pode levar 45 segundos para apresentar o que interessa a um anúncio de 18. Identifique entrada, frase, pausa, virada, sustentação e final que possam ser editados com naturalidade. Use a grade de batidas do estúdio e marque também mudanças de frase, instrumentação e dinâmica.
- Avalie a relação com a copy. Uma voz cantada pode disputar uma promessa falada ou acrescentar uma segunda leitura. Teste o trecho de maior densidade verbal. Em anúncios só com texto, confirme se o ritmo deixa tempo para ler.
- Monte a edição musical com antecedência. Emendas podem funcionar melhor na troca de frase ou na cauda de um acorde. Ouça a emenda fora do loop antes de aprová-la. Planeje um final que faça sentido mesmo se o vídeo reiniciar em seguida.
- Para entrega curta, preserve o arco em escala menor. Escolha qual evento já dá contexto ao primeiro segundo e qual encerra a ideia. Se o corte para Reel trouxer a revelação para mais cedo, reconstrua a frase musical ao redor dela.
- Use o acervo e fontes licenciadas para o destino do filme. Registre faixa, origem, permissão aplicável e transformações autorizadas. Continue respeitando decisão de trilha reservada pelo usuário. Nenhum modo exige gerar música, contratar voz ou consumir créditos.

## Gesto, timbre e repetição


**Como descobrir o que está incomodando.** Escute o motivo completo. Pode ser o ataque brilhante do arquivo, três intervalos idênticos, a escala ascendente, um efeito em cada card ou a coincidência de tudo isso com a batida. Trocar três plucks por três sinos mantendo a frase pode produzir o mesmo incômodo. Experimente mover a ênfase da aparição dos horários para a escolha. Para uma cena que pede mais energia, tente uma textura que se abre pelo movimento inteiro e assenta ao final.

**SFX de alta qualidade.** Escolha pelo detalhe audível no uso real: ataque íntegro, cauda aproveitável, textura compatível, espaço acústico apropriado e ausência de ruído ou distorção involuntários. Preserve o original e processe uma cópia. Diferencie ruído defeituoso da textura que dá vida ao objeto. Converter uma fonte degradada para WAV de maior resolução não recupera detalhe. Use os padrões técnicos já adotados no projeto.

**Locução quando pedida.** Defina destinatário, intenção e palavra de apoio por frase. A crítica comum ao “mesmo narrador de Instagram” também diz respeito à cadência. Evite repetir a mesma curva de entusiasmo em toda frase. Se houver locução, preserve consoantes, pausas e inteligibilidade. Respeite os acordos de voz, os assets do cliente e o orçamento autorizado.

## Sessão de trabalho no REAPER

Use o projeto e a integração já existentes. ReaScript/Lua pode criar itens, localizar posições, ajustar envelopes e preparar renders curtos. O ouvido editorial continua necessário. Consulte a documentação pelo nome da operação quando precisar. [API oficial de ReaScript](https://www.reaper.fm/sdk/reascript/reascript.php) · [Manual do REAPER](https://dlx.reaper.fm/userguide/html/)

1. **Localize o gesto.** Importe ou referencie a prévia da imagem com o timebase correto. Cruze os eventos da animação com o instante percebido. A tampa inicia a descida em um quadro e encosta bem depois. Para uma confirmação, o som pode pertencer ao visto final.
2. **Organize o necessário.** Mantenha trilha, voz quando houver, efeitos e ambiência acessíveis em separado. Use marcadores nos momentos decisivos. Se o projeto já tiver stems e regiões, reaproveite-os.
3. **Escolha a matéria.** Para um fecho metálico, procure mecanismo, contato e corpo nas gravações existentes. Escute primeiro a fonte sem processamento. Use camadas adicionais quando explicarem peso, distância ou alguma qualidade que falta.
4. **Modele o som no tempo.** Use fades e envelopes do item para ataque, sustentação e cauda. Ajuste altura ou duração para servir ao movimento. Um fade de volume e uma abertura de filtro podem expressar uma transformação contínua sem empilhar eventos.
5. **Abra espaço.** Se o impacto disputa a palavra ou o ataque musical, experimente outro instante ou corte a cauda. Depois use automação de volume, equalização ou compressão quando o problema pedir. Evite aplicar a mesma cadeia a toda cena.
6. **Compare com economia.** No modo aprofundado, duplique apenas os itens da passagem decisiva ou use takes/regiões. Produza A/B curtos com o mesmo ponto de entrada e saída e volume percebido próximo. As alternativas precisam responder a perguntas diferentes. Escolha em contexto antes de renderizar a versão inteira.
7. **Retome com segurança.** Salve a sessão editável e use o fluxo existente para mix, mux, QA e promoção do master. Registre a decisão no estado já adotado. Evite anexar ao chat listagens extensas, ondas e logs que já estão em disco.

## Escuta e entrega

| Pergunta editorial | Como verificar |
|---|---|
| O gesto principal se entende? | Ouvir com imagem e trilha. Silenciar temporariamente o efeito e identificar qual informação, sensação ou mudança de perspectiva se perde. |
| A sequência cansa? | Ouvir o trecho repetido e depois dentro do filme inteiro. Comparar ritmo, timbre e função com outras passagens da peça. Uma recorrência da marca pode ser intencional. |
| A cópia e a música cabem juntas? | Conferir a palavra de maior importância e a passagem mais cheia. Se houver letra, testar a compreensão da frase na primeira reprodução. |
| O filme social sobrevive às condições de reprodução? | Conferir versão mono e escuta baixa. Se houver aparelho disponível, revisar nele. Em mudo, verificar se imagem e texto ainda comunicam a promessa. Manter a riqueza da versão com som. |
| A exportação preservou a escolha? | Aplicar as metas e os checks existentes ao arquivo entregue, incluindo sincronismo, canais e picos quando pertinentes. Ouvir a entrada, os cortes musicais, a virada e o último instante no arquivo codificado. |
| O que foi realmente observado? | Registrar separadamente verificação instrumental, escuta e preferência do usuário. Se a ferramenta usada não oferece escuta real, identificar o trecho cuja avaliação continua pendente. |

### Regra de economia para a LLM

Use este índice para abrir apenas a seção necessária. Guarde no projeto a escolha de modo, a faixa e a decisão editorial com seu timecode. Logs integrais, WAVs e comparações ficam em disco conforme o fluxo existente. Não é preciso analisar campanhas de novo a cada filme. Os exemplos são repertório, e o briefing atual decide o que aproveitar.

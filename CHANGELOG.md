# Changelog

## v1.4.0 — 2026-11-30
**Direção de som em três modos, estúdio REAPER, crítica com nota e aparelho do acervo.**
- **Direção de som** (`scripts/direcao_som.py`, `scripts/lib/som_direcao.py`): no briefing, antes da trilha, a skill pergunta uma vez *"Que direção de som você quer para este filme?"* — **1 Claude decide**, **2 Direção sonora aprofundada** (duas hipóteses para o trecho decisivo, comparadas só naquela região com loudness igualado, decisão guardada) ou **3 SFX APPLE (BETA)**. Aceita número, nome ou descrição; "faça tudo" = modo 1; música reservada → só essa pergunta; projeto antigo retoma em modo 1 sem perguntar; pedido só de texto, QA ou ajuste sem som não abre o menu. Os três modos chegam ao mesmo QA.
- **`references/sfx-apple-beta.md`**: pesquisa sobre lançamentos, clipes e Reels da Apple e sobre designers de som, com as fontes e separando caso documentado de aplicação do estúdio; lida por seção.
- **`references/sound.md` § Gesto antes de decoração**: som da matéria e do gesto antes de enfeitar cada corte; nada de escada de notas ascendentes nem "UI genérica" por padrão; trilha escolhida por uma hipótese audível, não só pelo encaixe do drop; escuta real separada de medição; locução com intenção e pausas.
- **REAPER por script** (`scripts/reaper_sessao.py`, `scripts/reaper/montar_sessao.lua`, `references/reaper.md`): sessão editável a partir dos mesmos cues e eventos, render sem janela travada.
- **Crítica com nota** (`scripts/critica.py`, `references/critica.md`): kit de revisão do MP4 e subagente crítico, ≥ 2 rodadas, tudo ≥ 8 antes de mostrar.
- **Trilha**: `perfil_trilha.py` (harmônica × dura, trechos de ruído/"riser") e `lib/nivel.py` (`finish.py --music-db auto`).
- **Logo na paleta do filme**: `scripts/logo_cores.py` recolore o logo do cliente por mapa de gradiente.
- **Aparelho protagonista**: `acervo.py aparelho <notebook|celular|relogio|tablet|fone>` usa primeiro o modelo do acervo local e lista as texturas/materiais com logo a retirar; sem modelo, roteiro de busca com licença (grátis → baixar e registrar; pago → valor e espera). Notebook de apresentação: silhueta de MacBook, tampa limpa, sem logotipo.
- **Saída curta**: `qa_frames.py --curto` e `studio.py state … --curto`; "Leitura por etapa" no `SKILL.md`.
- Testes novos: `tests/run_direcao_som.py` (24 checagens).

## v1.3.0 — 2026-11-28
**Acervo de referências, aparelho real e acabamento orgânico.**
- **`scripts/acervo.py` + `references/acervo.md`**: acervo grátis de modelos 3D (CC0/CC-BY), HDRIs de estúdio, materiais PBR e telas reais
  de apps (só como referência de layout). Nos modos guiado e híbrido a skill pergunta *"Posso acessar o Chrome e baixar tudo?"*; no modo
  autônomo ("faça tudo") baixa sem perguntar e avisa numa linha. Instalar, pagar ou criar conta continuam pedindo o sim.
- **`conversa.py abertura`** checa o acervo e já inclui a pergunta (ou o aviso) no combinado.
- **Aparelho real em cena**: `scripts/blender/device_front.py` renderiza a frente de um celular/tablet de um modelo 3D com a tela vazada
  e a máscara da tela; `templates/dom/device.js` (`buildDevice`) monta moldura + borda + interface recortada, medindo a tela na máscara.
- **Squircle** por padrão (`corner-shape: squircle` no `common.css`); círculos verdadeiros ficam `round`; o celular usa a moldura real.
- **`templates/dom/organico.js`**: folhas em profundidade (deriva, explosão, vórtice) e respingos líquidos em cor chapada.
- **Portão de assets** aceita vídeo (`<video data-asset>`), com prontidão e resolução medidas como nas fotos.
- **QA de quadros** tolera o decimal arredondado de cortes em quadro inteiro e sugere frações exatas (`28 / 3`).
- **Imagens pelo ChatGPT**: baixar cada imagem assim que ela sai (o Chrome bloqueia downloads múltiplos sem avisar).
- Lições novas em `references/aprendizados.md` e `references/dom-pipeline.md`; testes em `tests/run_acervo.py`.

## v1.2.0 — 2026-11-25
**Relacionamento com o usuário:** a skill diz antes o que vai instalar, baixar, gastar e fazer no navegador, e na entrega separa o que foi medido do que ninguém viu.
- **`scripts/ambiente.py`**:
  - `plano`: o que falta, com tamanho, origem e comando;
  - `instalar faltando --sim "<palavras do usuário>"`: winget ou brew, com o consentimento registrado em `.local/`; sem o sim, nada é instalado;
  - `mcp`: classifica as ferramentas conectadas em pagas, freemium ou grátis; conector desconhecido = pago;
  - `aviso`: o bloco único de avisos.
- **`references/ferramentas.json`**: registro de programas, serviços (custo, quando usar, aviso) e sites (licença e regra de download).
- **`scripts/material.py checar`**:
  - mede se logo, foto, tela, vídeo e áudio aguentam a resolução do filme e diz o que pedir;
  - lê a licença no `asset-manifest.json` e barra material de outra marca ou de uso restrito.
- **`scripts/conversa.py`**:
  - `abertura`: o combinado com modo, material, instalação, custo, navegador, limites e formato de nota;
  - `entrega`: QA medido × não verificado, onde olhar (tempo → cena), o que limita a nitidez e como pedir mudança.
- **`references/relacionamento.md`**: os cinco momentos de comunicação. Instalar, baixar, gastar e usar o navegador são permissões e nunca contam como delegadas.
- **Delegação**: "pode instalar" vira `constraints.instalar`; "faz tudo aí" não autoriza instalar.
- **`casos.py` no modo autônomo** aplica e registra a referência sem perguntar.
- **`pitfalls.md`**: fonte em fallback, duas animações na mesma propriedade, texto inventado, "pronto" sem ver.
- **Testes**: `tests/run_relacionamento.py` (16 checagens).

## v1.1.0 — 2026-11-25
- **Estudos de caso:**
  - catálogo com 14 fichas e índice em `references/casos/`;
  - `scripts/casos.py` (`sugerir`, `listar`, `ver`, `usar`, `sem`): no máximo duas sugestões, cada uma com por que combina e quando pode piorar.
- **Primeira resposta** (topo do `SKILL.md`): entendimento + bloco de casos + quatro saídas (decida você, escolho eu, ver o catálogo, sem cases). A peça não é produzida antes da escolha.
- **"sem cases"** vira restrição do projeto (`studio-state.json`), respeitada também nas revisões.
- **Apresentação comercial em vídeo:**
  - `scripts/apresentacao.py init` e `templates/dom/apresentacao.js` (slides como dados);
  - o mesmo objeto atravessa os perfis, a estrela ✦ viaja entre os slides;
  - QA com leitura e fundo preto da marca declarados.
- **Descrição para o Codex:** os gatilhos foram para o início, porque o catálogo do Codex mostra só o começo da descrição.
- **Correções:** UTF-8 na saída de `finish.py`, `mix.py` e `apresentacao.py` quando ela vai por pipe no Windows.

## v1.0.0 — 2026-11-25 (primeira versão pública)
- **Autonomia com escopo**:
  - `studio.py state`: modos guiado, híbrido e autônomo; estados `delegado-agente`, `aprovado-usuario` e `exige-terceiro`; prévia quando falta asset obrigatório;
  - retomada por estado salvo;
  - `AGENTS.md` e `SKILL.md` com a mesma regra de parada.
- **Som**:
  - `music_pick.py`: licença e destino antes do gosto, substituição relatada, A/B no mesmo trecho;
  - `synth_music.py`: trilha original com drop no evento e recuo para voz;
  - `mix.py --stems`;
  - `qa_audio.py`: loudness (web / EBU R 128 s1), true peak e mono medidos no MP4 decodificado, mascaramento de palavra-chave, onset;
  - `finish.py` corrige o true peak que o AAC adiciona.
- **Legendas e QA de composição**:
  - `captions.py`: importa, revisa uma frase regravada e checa fronteiras quadro a quadro;
  - `render_dom.mjs layout`: colisões por instante, cobertura registrada, salto × sequência, zero amostras = falha.
- **Portão de assets**:
  - render final sem manifesto falha;
  - `{"assets": []}` para filmes sem fotos, mas vagas não declaradas bloqueiam;
  - `--legacy` explícito para projetos antigos.
- **3D**:
  - three.js r170 vendorizado;
  - `render.mjs dump` para exportar GLB;
  - fluxo Blender headless validado;
  - guia de previs e de luz (uma fonte por vez, prévia em cinza).
- **Comercial com pessoas**:
  - `references/pessoas.md`: rotas verificadas pela operação, licença comercial ≠ redistribuição;
  - `templates/dom/footage.js` (filmagem quadro a quadro);
  - `render_dom.mjs` com HTTP Range e `renderAt` assíncrono;
  - drop refinado em 10 ms no `music_pick.py`;
  - ambiências DSP no `synth_sfx.py`.
- **Distribuição**:
  - `setup.py` idempotente com core fixado;
  - `demo.py` reproduzível (demo "Quando");
  - `studio.py public` com guarda de privacidade;
  - instalação via `npx skills add`.

# REAPER: estúdio de edição e mix por script

Use quando o som precisa de ajuste fino que o `mix.py`/`finish.py` não expressam bem: vale de música antes do drop,
pontos de volume, deslocar cues em quadros, abrir a sessão para o usuário mexer à mão. A música continua vindo de faixa
pronta ou do acervo; nada de composição, MIDI, Suno ou plugin comprado. O fluxo `mix.py` → `finish.py` segue valendo e é
o padrão; o REAPER é uma camada opcional por cima dos mesmos `cues-sfx.json` / `events.json`.

## Configuração comprovada (28/11/2026)
- `C:\Program Files\REAPER (x64)\reaper.exe`, versão **7.86/x64**, **licença de avaliação** (título da janela "EVALUATION
  LICENSE"). O REAPER mostra o aviso de avaliação ao abrir à mão; a automação por linha de comando não é bloqueada por ele.
  Se o usuário for usar no dia a dia, a licença é dele: não compre nada.
- O script procura `C:\Program Files\REAPER (x64)\reaper.exe` e `C:\Program Files\REAPER\reaper.exe`; noutro lugar, defina
  `REAPER_EXE`. Sem REAPER instalado, siga no `mix.py`/`finish.py` (não instale sem o usuário pedir).
- Controle 100% por linha de comando + ReaScript Lua. Sem MCP, sem extensão (SWS etc.), sem clicar em coordenadas.
  - Rodar um script: `reaper.exe -newinst -nosplash <script.lua>` (o script faz tudo e termina com `Main_OnCommand(40004)`, File: Quit).
  - Renderizar e sair: `reaper.exe -newinst -nosplash -renderproject <sessao.rpp>` (código 0; usa as configurações de render salvas no `.rpp`).
  - WAV 24 bits: `GetSetProjectInfo_String(0, 'RENDER_FORMAT', 'ZXZhdxgAAA==', true)` (verificado: pcm_s24le, 48 kHz, estéreo).

## Regras que evitam janela travada (o usuário não quer fechar diálogo)
1. **Todo script dentro de `pcall`** e uma partida `<nome>_run.lua` com `pcall(dofile, ...)`: até erro de *sintaxe* vira
   linha `ERRO:` no `<nome>.reaper.log` e o REAPER fecha. Erro de ReaScript sem isso abre janela modal e a automação trava.
2. **Strings Lua sempre entre aspas com escape** (nunca `[[...]]` em chaves de tabela: `[[[x]]]=` é erro de sintaxe).
3. **`Main_SaveProjectEx` deixa o projeto "sujo"**: o Quit perguntaria "Save unsaved project before closing?". Depois de
   salvar, reabra com `Main_openProject('noprompt:' .. rpp)`. De quebra isso prova que a sessão reabre com a mídia
   (o script conta mídia offline e falha se houver).
4. Não gere Lua com heredoc do bash (some com as barras invertidas): gere pelo Python ou escreva o arquivo direto.
5. Se ainda assim aparecer um diálogo, feche você mesmo (uso do computador, app "REAPER (x64)"); não peça ao usuário.
   Nunca mate um REAPER que o usuário abriu.

## Receita mínima
```
S=.claude/skills/apple-motion-studio/scripts
# 1) calibrar uma vez por filme: sessão só de efeitos contra o SFX aprovado -> escala em dB
python $S/reaper_sessao.py build <args do filme> --mute musica --render --copiar-midia --out sound/reaper --name calib_efeitos
python $S/reaper_sessao.py calibrar --render sound/reaper/calib_efeitos.wav --ref "sound/<Filme> - SFX.wav"   # -> escala_db, correlacao
# 2) base = mix aprovada em faixas; conferir contra o Mix.wav aprovado (correlação > 0,99)
python $S/reaper_sessao.py build <args> --sfx-trim <escala_db> --render --copiar-midia --out sound/reaper --name <filme>_base
# 3) proposta = base + receita em texto
python $S/reaper_sessao.py build <args> --sfx-trim <escala_db> --receita sound/reaper/receita.json --render --copiar-midia --name <filme>_proposta
python $S/reaper_sessao.py comparar --a sound/reaper/<filme>_base.wav --b sound/reaper/<filme>_proposta.wav --de <s> --ate <s>
# 4) finalizar a partir do WAV do REAPER, sem recombinar camadas (mesmo loudnorm 2 passadas e mux do finish.py)
python $S/finish.py --video "out/<Filme>.mp4" --mix sound/reaper/<filme>_proposta.wav --out "sound/reaper/previas/<Filme> - proposta.mp4" --film-drop <s> --len <s>
```
`<args do filme>` = os mesmos do `mix.py`/`finish.py`: `--cues --events --lib ... --music --music-drop --film-drop --len --fps
--fade-in --fade-out [--video]`. A sessão traz: faixa Imagem (vídeo de referência, mudo, travado), Música, pasta Efeitos
com subfaixas por stem (ui/efeitos/foley), cada cue como item (offset, alinhamento peak/start/end, ganho, pan, pitch por
playrate, lp/hp gravados em `media/`), marcadores de todos os eventos.

## Pedidos em texto → receita (`receita.json`)
```json
{"musica_env": [[10.40, 0], [10.80, -14], [11.16, -14], [11.20, 0]],
 "musica_fade_out": 2.0, "efeitos_fade_final": false,
 "cue": {"s3.drop#0": {"db": 2}, "s1.pill1#0": {"quadros": 2}}}
```
- "atrasa o clique dois quadros" → `{"quadros": 2}` no cue (`evento#ordem`, a ordem conta repetições do mesmo evento);
  convertido com o FPS **real** do filme (`--fps`). "adianta 40 ms" → `{"segundos": -0.04}`. "mais baixo" → `{"db": -3}`.
- Pontos de música em segundos do filme e dB relativos ao nível base.
- Emenda na trilha: `"musica_trechos": [[filme_de, filme_ate, faixa_de], ...]` (um item por trecho, crossfade de 20 ms). Corte em
  limite de compasso (desloque a faixa em compassos inteiros para manter a grade) e esconda a junção num vale. Caso real: o
  trecho antes do drop era um riser de ruído ("parece nave alienígena"); 0–5,94 s passou a vir do breakdown melódico 4 compassos antes.
  Ache o trecho medindo planura espectral (ruído ≈ 0,5+) e tonalidade por janela de 0,5 s.
- **Sem editar JSON à mão**: `python scripts/reaper_sessao.py nota sound/reaper/receita.json "atrasa o toque dois quadros" --cues sound/cues-sfx.json --fps 60`.
  Entende atrasar/adiantar (quadros, ms, s), tirar/remover (`"remover": true`), mais alto/mais baixo (±3 dB ou o número dito),
  "abaixa a música de A a B em N dB" e "fade final da música de N s". Acha o alvo pelo evento e, se a frase disser mais ("o grave
  do drop"), pelo arquivo; alvo desconhecido = nada muda e a lista de alvos aparece. Cada nota fica em `receita["notas"]`.
- Registre cada pedido e decisão no `sound/reaper/LEIA.md` do projeto (o que foi pedido, o que mudou, o que foi medido).

## Onde fica cada coisa (por projeto, `sound/reaper/`)
`<nome>.rpp` (abre no REAPER) · `<nome>.wav` (render) · `media/` (cópias: cues filtrados, música decodificada) ·
`<nome>.lua` + `<nome>_run.lua` (script gerado + partida) · `<nome>.reaper.log` · `<nome>.json` (dados exatos de cada item)
· `receita*.json` · `previas/` · `LEIA.md` (comandos, medições, decisões). Licenças continuam em
`audio-library/LICENCAS.txt` / `<filme>/CREDITOS.txt`. Nunca grave por cima do master; prévia não vira master sem aprovação.

## Armadilhas medidas
- **MP3 tem atraso de codificador (~25 ms)**: o REAPER pula, o ffmpeg do `finish.py` não. O `reaper_sessao.py` decodifica
  a música para WAV com ffmpeg antes; sem isso a base ficou 1203 amostras adiantada (correlação −0,12 → 0,9945 depois).
- O `mix.py` normaliza o stem de efeitos a −1 dBFS no fim: por isso a calibração (`--sfx-trim`), não um ganho fixo.
- EQ/compressão só com motivo medido (sibilância, embolado em banda, pico que o loudnorm não segura). Sem motivo, não.
- Você não escuta: entregue as prévias A/B com o mesmo vídeo, o mesmo corte e o mesmo LUFS, e diga o que depende do ouvido.


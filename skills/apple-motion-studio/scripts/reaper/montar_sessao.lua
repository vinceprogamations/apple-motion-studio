-- apple-motion-studio · monta uma sessão do REAPER a partir de DATA (gerado por scripts/reaper_sessao.py, que concatena este arquivo).
-- Faixas: Imagem (vídeo de referência, sem som, travado) · Música · pasta Efeitos (ui / efeitos / foley).
-- Tudo dentro de pcall: erro vai para <nome>.reaper.log e o REAPER fecha (um erro de ReaScript abre janela modal e trava a automação).
local LOG = io.open(DATA.out .. DATA.nome .. '.reaper.log', 'w')
local function L(s) LOG:write(s .. '\n') end
local ok, err = pcall(function()
  reaper.Main_OnCommand(40023, 0) -- File: New project
  local proj = 0
  reaper.Undo_BeginBlock()
  local function nova(nome, depth)
    local i = reaper.CountTracks(proj); reaper.InsertTrackAtIndex(i, true); local t = reaper.GetTrack(proj, i)
    reaper.GetSetMediaTrackInfo_String(t, 'P_NAME', nome, true); if depth then reaper.SetMediaTrackInfo_Value(t, 'I_FOLDERDEPTH', depth) end; return t
  end
  local function item(t, src, pos, len, offs)
    local it = reaper.AddMediaItemToTrack(t); local tk = reaper.AddTakeToMediaItem(it)
    reaper.SetMediaItemTake_Source(tk, reaper.PCM_Source_CreateFromFile(src))
    reaper.SetMediaItemInfo_Value(it, 'D_POSITION', pos); reaper.SetMediaItemInfo_Value(it, 'D_LENGTH', len)
    reaper.SetMediaItemTakeInfo_Value(tk, 'D_STARTOFFS', offs or 0)
    reaper.SetMediaItemInfo_Value(it, 'D_FADEINLEN', 0); reaper.SetMediaItemInfo_Value(it, 'D_FADEOUTLEN', 0)
    reaper.SetMediaItemInfo_Value(it, 'C_FADEINSHAPE', 0); reaper.SetMediaItemInfo_Value(it, 'C_FADEOUTSHAPE', 0)
    return it, tk
  end
  local function envpts(t, pts)
    reaper.SetOnlyTrackSelected(t); reaper.Main_OnCommand(40406, 0)   -- Track: Toggle track volume envelope visible
    local env = reaper.GetTrackEnvelopeByName(t, 'Volume'); local mode = reaper.GetEnvelopeScalingMode(env)
    for _, p in ipairs(pts) do reaper.InsertEnvelopePoint(env, p[1], reaper.ScaleToEnvelopeMode(mode, p[2] <= -150 and 0 or 10 ^ (p[2] / 20)), 0, 0, false, true) end
    reaper.Envelope_SortPoints(env); return reaper.CountEnvelopePoints(env)
  end
  -- imagem de referência
  if DATA.video ~= '' then
    local tv = nova('Imagem (referência)'); local it, tk = item(tv, DATA.video, 0, DATA.L, 0)
    reaper.SetMediaItemTakeInfo_Value(tk, 'D_VOL', 0); reaper.SetMediaItemInfo_Value(it, 'C_LOCK', 1)
  end
  -- música
  local tm = nova('Música'); local M = DATA.musica
  local tr = (#M.trechos > 0) and M.trechos or {{pos = 0, len = M.len, offs = M.offs}}
  for k, s in ipairs(tr) do                         -- um item por trecho (emendas com crossfade curto)
    local mi, mt = item(tm, M.src, s.pos, s.len, s.offs)
    reaper.SetMediaItemTakeInfo_Value(mt, 'D_VOL', M.vol)
    reaper.SetMediaItemInfo_Value(mi, 'D_FADEINLEN', k == 1 and M.fi or 0.02); reaper.SetMediaItemInfo_Value(mi, 'D_FADEOUTLEN', k == #tr and M.fo or 0.02)
  end
  if #M.trechos > 0 then L('música: ' .. #M.trechos .. ' trechos emendados') end
  if #M.env > 0 then L('envelope música: ' .. envpts(tm, M.env) .. ' pontos') end
  if DATA.mute == 'musica' then reaper.SetMediaTrackInfo_Value(tm, 'B_MUTE', 1) end
  -- pasta de efeitos e subgrupos (na ordem em que aparecem)
  local pasta = nova('Efeitos', 1); reaper.SetMediaTrackInfo_Value(pasta, 'D_VOL', DATA.sfx_vol)
  local grupos, ordem = {}, {}
  for _, it in ipairs(DATA.itens) do if not grupos[it.grupo] then grupos[it.grupo] = true; ordem[#ordem + 1] = it.grupo end end
  local faixa = {}
  for i, g in ipairs(ordem) do faixa[g] = nova(g, i == #ordem and -1 or 0) end
  local n = 0
  for _, c in ipairs(DATA.itens) do
    local it, tk = item(faixa[c.grupo], c.src, c.pos, c.len, c.offs)
    reaper.SetMediaItemTakeInfo_Value(tk, 'D_VOL', c.vol); reaper.SetMediaItemTakeInfo_Value(tk, 'D_PAN', c.pan)
    reaper.SetMediaItemTakeInfo_Value(tk, 'D_PLAYRATE', c.rate); reaper.SetMediaItemTakeInfo_Value(tk, 'B_PPITCH', 0)
    reaper.SetMediaItemInfo_Value(it, 'B_LOOPSRC', c.loop and 1 or 0)
    reaper.SetMediaItemInfo_Value(it, 'D_FADEINLEN', c.fi); reaper.SetMediaItemInfo_Value(it, 'D_FADEOUTLEN', c.fo)
    reaper.GetSetMediaItemTakeInfo_String(tk, 'P_NAME', c.key .. ' · ' .. c.nome, true); n = n + 1
  end
  if DATA.fade_efeitos then L('fade fixo dos efeitos (0,6 s, igual ao mix.py): ' .. envpts(pasta, {{DATA.L - 0.6, 0}, {DATA.L, -200}}) .. ' pontos') end
  if DATA.mute == 'efeitos' then reaper.SetMediaTrackInfo_Value(pasta, 'B_MUTE', 1) end
  for _, m in ipairs(DATA.marcadores) do reaper.AddProjectMarker2(proj, false, m[2], 0, m[1], -1, 0) end
  reaper.Undo_EndBlock('apple-motion-studio: montar sessão', -1)
  -- render: WAV 24 bits, 48 kHz, estéreo, de 0 até a duração do filme
  reaper.GetSetProjectInfo(proj, 'RENDER_SRATE', 48000, true); reaper.GetSetProjectInfo(proj, 'RENDER_CHANNELS', 2, true)
  reaper.GetSetProjectInfo(proj, 'RENDER_BOUNDSFLAG', 0, true); reaper.GetSetProjectInfo(proj, 'RENDER_STARTPOS', 0, true)
  reaper.GetSetProjectInfo(proj, 'RENDER_ENDPOS', DATA.L, true)
  reaper.GetSetProjectInfo_String(proj, 'RENDER_FILE', DATA.out, true); reaper.GetSetProjectInfo_String(proj, 'RENDER_PATTERN', DATA.nome, true)
  reaper.GetSetProjectInfo_String(proj, 'RENDER_FORMAT', 'ZXZhdxgAAA==', true)   -- WAV 24 bits (validado: pcm_s24le)
  reaper.Main_SaveProjectEx(proj, DATA.out .. DATA.nome .. '.rpp', 0)
  -- SaveProjectEx grava uma cópia e deixa o projeto "sujo": o Quit abriria "Save unsaved project?". Reabrir o .rpp salvo
  -- com noprompt: deixa o projeto limpo, e de quebra prova que a sessão reabre com a mídia.
  reaper.Main_openProject('noprompt:' .. DATA.out .. DATA.nome .. '.rpp')
  local off = 0
  for i = 0, reaper.CountMediaItems(0) - 1 do
    local s = reaper.GetMediaItemTake_Source(reaper.GetActiveTake(reaper.GetMediaItem(0, i)))
    if reaper.GetMediaSourceLength(s) <= 0 then off = off + 1 end
  end
  L(string.format('reaberto: itens=%d · mídia offline=%d', reaper.CountMediaItems(0), off))
  if off > 0 then error('mídia offline ao reabrir: ' .. off) end
  L(string.format('itens de efeito: %d · faixas: %d · marcadores: %d', n, reaper.CountTracks(proj), #DATA.marcadores))
  L('OK ' .. reaper.GetAppVersion())
end)
if not ok then L('ERRO: ' .. tostring(err)) end
LOG:close()
reaper.Main_OnCommand(40004, 0) -- File: Quit

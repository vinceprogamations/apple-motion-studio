# Monta (e renderiza) uma sessão do REAPER a partir do som de um filme: trilha + cues de efeitos + eventos + vídeo de referência.
# Cada cue vira um ITEM editável no REAPER, com a mesma semântica do mix.py (normalização pelo pico, ganho em dB, pitch por
# reamostragem, alinhamento peak/start/end, dur com fade de 80 ms, pan, camada longa "bed"). lp/hp não têm equivalente direto
# por item: viram cópias filtradas (Butterworth 2ª ordem, igual ao mix.py) em media/, anotadas no log.
#
#   python reaper_sessao.py build  --cues sound/cues-sfx.json --events sound/events.json --lib <pasta> [--lib …] \
#       --music <faixa> --music-drop 75.14 --film-drop 11.2 --len 30 --fps 30 --video "out/Filme v4.mp4" \
#       --out sound/reaper --name pedido_base [--receita receita.json] [--sfx-trim 0] [--mute musica|efeitos] [--render] [--copiar-midia]
#   python reaper_sessao.py calibrar --render <sfx-only.wav> --ref "sound/Filme - SFX.wav"   # escala (dB) e correlação com o stem aprovado
#   python reaper_sessao.py comparar --a <wav> --b <wav> [--de 9 --ate 13]                     # medições lado a lado (RMS a cada 100 ms)
#
# A receita (JSON) descreve as mudanças da versão proposta sobre a base, por texto, em segundos do filme ou quadros:
#   {"musica_env": [[10.6, 0], [10.95, -16], [11.15, -16], [11.2, 0]],   # pontos de volume (dB) na faixa de música
#    "musica_fade_out": 2.0, "efeitos_fade_final": false,               # fade final da música; desliga o fade fixo de 0,6 s dos efeitos
#    "cue": {"s3.drop#0": {"db": +2}, "s3.pouso#0": {"quadros": 2}},     # ajuste por cue (evento#ordem): dB, quadros, segundos
#    "notas": "texto livre do motivo"}
# Sem REAPER: o fluxo antigo (mix.py + finish.py) continua igual. Requer REAPER 7.x (testado 7.86/x64) e Lua nativo (ReaScript).
import argparse, json, os, re, shutil, subprocess, sys, time
import numpy as np
from scipy.signal import butter, sosfilt
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8')
    except Exception: pass
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.tools import find_tool
FFMPEG = find_tool('ffmpeg'); SR = 48000
REAPER = os.environ.get('REAPER_EXE') or next((p for p in [r'C:\Program Files\REAPER (x64)\reaper.exe', r'C:\Program Files\REAPER\reaper.exe',
         '/Applications/REAPER.app/Contents/MacOS/REAPER'] if os.path.exists(p)), None)

def load(path, sr=SR):
    raw = subprocess.run([FFMPEG, '-v', 'error', '-i', path, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
def write(path, y): subprocess.run([FFMPEG, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', path], input=y.astype(np.float32).tobytes(), check=True)
# --- mesmas funções do mix.py (posição do ponto de alinhamento) ---
def repitch(x, k):
    if abs(k - 1) < 1e-3: return x
    n = int(len(x) / k); idx = np.arange(n) * k; i0 = np.floor(idx).astype(int); fr = (idx - i0)[:, None]; i1 = np.minimum(i0 + 1, len(x) - 1)
    return x[i0] * (1 - fr) + x[i1] * fr
def filt(x, f, kind): return sosfilt(butter(2, f / (SR / 2), kind, output='sos'), x, axis=0)
def env(x): e = np.abs(x).max(1); w = int(0.01 * SR); return np.convolve(e, np.ones(w) / w, 'same')
def onset(x): e = env(x); return int(np.argmax(e > e.max() * 0.08))
def tail_end(x): e = env(x); idx = np.where(e > e.max() * 0.05)[0]; return int(idx[-1]) if len(idx) else len(x)

def lua_str(s):   # string Lua entre aspas, com escape (nunca colchetes longos: "[[[" quebra a sintaxe de chaves)
    return '"' + s.replace('\\', '/').replace('"', '\\"').replace('\n', '\\n') + '"'
def lua(v):
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, (int, float)): return repr(float(v))
    if isinstance(v, str): return lua_str(v)
    if isinstance(v, dict): return '{' + ','.join(f'[{lua(k)}]={lua(x)}' for k, x in v.items()) + '}'
    return '{' + ','.join(lua(x) for x in v) + '}'

def run_reaper(args, timeout=300):
    if not REAPER: sys.exit('REAPER não encontrado (defina REAPER_EXE)')
    p = subprocess.run([REAPER, '-newinst', '-nosplash', *args], timeout=timeout); return p.returncode

def build(a):
    out = os.path.abspath(a.out); media = os.path.join(out, 'media'); os.makedirs(media, exist_ok=True)
    files = []
    for lib in a.lib: files += sorted(os.path.join(d, f) for d, _, fs in os.walk(lib) for f in fs if f.lower().endswith(('.wav', '.aif', '.aiff', '.mp3', '.flac')) and not f.startswith('._'))
    def find(name, pick=0):
        exact = [f for f in files if os.path.splitext(os.path.basename(f))[0].lower() == name.lower()]
        hits = exact or [f for f in files if name.lower() in os.path.basename(f).lower()]
        if not hits: sys.exit(f'sem som para "{name}"')
        return hits[min(pick, len(hits) - 1)]
    EV = {e['name']: e['t'] for e in json.load(open(a.events, encoding='utf8'))}
    rec = json.load(open(a.receita, encoding='utf8')) if a.receita else {}
    fps = a.fps; L = a.len; items = []; log = []; seen = {}; cache = {}
    def place(path):
        if not a.copiar_midia: return os.path.abspath(path).replace('\\', '/')
        dst = os.path.join(media, os.path.basename(path))
        if not os.path.exists(dst): shutil.copy2(path, dst)
        return dst.replace('\\', '/')
    for c in json.load(open(a.cues, encoding='utf8')):
        f = find(c['file'], c.get('pick', 0)); key = f'{c.get("event", c.get("at"))}#{seen.setdefault(c.get("event", str(c.get("at"))), 0)}'
        seen[c.get('event', str(c.get('at')))] += 1
        if f not in cache: s0 = load(f); cache[f] = (s0, np.abs(s0).max() + 1e-9)
        s0, pk = cache[f]; s = s0 / pk; src = f; pitch = c.get('pitch', 1.0)
        if not f.lower().endswith('.wav'):   # MP3/OGG: o REAPER pula o atraso do codificador e o mix.py não → WAV pelo mesmo ffmpeg
            dst = os.path.join(media, os.path.splitext(os.path.basename(f))[0] + '.wav')   # medido num filme real: correlação 0,09 → 0,96
            if not os.path.exists(dst): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-c:a', 'pcm_s24le', dst], check=True)
            src = dst
        adj = rec.get('cue', {}).get(key, {}); db = c['db'] + adj.get('db', 0)
        if adj.get('remover'): log.append(f'{key}: removido pela receita ({os.path.basename(f)})'); continue
        shift = adj.get('quadros', 0) / fps + adj.get('segundos', 0)
        if c.get('lp') or c.get('hp'):      # bake do filtro numa cópia (sem normalizar: o ganho vem do pico original)
            tag = (f"_lp{c['lp']}" if c.get('lp') else '') + (f"_hp{c['hp']}" if c.get('hp') else '')
            dst = os.path.join(media, os.path.splitext(os.path.basename(f))[0] + tag + '.wav')
            if not os.path.exists(dst):
                y = s0.copy()
                if c.get('lp'): y = filt(y, c['lp'], 'low')
                if c.get('hp'): y = filt(y, c['hp'], 'high')
                write(dst, y)
            src = dst; log.append(f'{key}: filtro {tag[1:]} gravado em {os.path.basename(dst)}')
        s = repitch(s, pitch)
        if c.get('lp'): s = filt(s, c['lp'], 'low')
        if c.get('hp'): s = filt(s, c['hp'], 'high')
        t = (EV[c['event']] if 'event' in c else c['at']) + c.get('offset', 0) + shift
        it = {'key': key, 'grupo': c.get('stem', 'musica' if c.get('type') == 'bed' else 'efeitos'), 'src': place(src), 'nome': os.path.basename(f),
              'vol': 10 ** (db / 20) / pk, 'rate': pitch, 'pan': c.get('pan', 0), 'fi': 0, 'fo': 0, 'loop': False}
        if c.get('type') == 'bed':
            t1 = EV[c['to_event']] if 'to_event' in c else c.get('to', L)
            it.update(pos=t, len=t1 - t, offs=c.get('from', 0), fi=c.get('fade_in', 0.5), fo=c.get('fade_out', 1.0), loop=True, grupo=c.get('stem', 'efeitos'))
        else:
            if c.get('dur'): s = s[:int(c['dur'] * SR)]
            al = c.get('align', 'peak'); ref = {'peak': int(np.argmax(env(s))), 'start': onset(s), 'end': tail_end(s)}[al]
            st = t - ref / SR; head = 0.0
            if st < 0: head = -st; st = 0.0
            length = (c['dur'] if c.get('dur') else len(s) / SR) - head
            it.update(pos=st, len=max(0.01, min(length, L + 4 - st)), offs=head * pitch, fo=0.08 if c.get('dur') else 0)
        items.append(it)
    # trilha: um item, mesmo corte do finish.py (drop da faixa no drop do filme)
    # MP3/AAC: o REAPER pula o atraso do codificador (~25 ms) e o ffmpeg do finish.py não; decodificar com o mesmo ffmpeg
    # deixa a música da sessão amostra por amostra igual à aprovada (medido no Pedido: sem isso, 1203 amostras de defasagem).
    msrc = a.music
    if not msrc.lower().endswith('.wav'):
        msrc = os.path.join(media, os.path.splitext(os.path.basename(a.music))[0] + '.wav')
        if not os.path.exists(msrc):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.music, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', msrc], check=True)
    if a.music_db == 'auto':
        from lib.nivel import ganho_auto
        a.music_db, r0 = ganho_auto(FFMPEG, a.music, a.music_drop, a.film_drop, L); log.append(f'music-db auto: trecho a {r0:.1f} dBFS → ganho {a.music_db:+.1f} dB'); print(log[-1])
    mus = {'src': place(msrc), 'offs': a.music_drop - a.film_drop, 'len': L, 'vol': 10 ** (a.music_db / 20),
           'fi': a.fade_in, 'fo': rec.get('musica_fade_out', a.fade_out), 'env': rec.get('musica_env', [])}
    # emendas na trilha (receita "musica_trechos": [[filme_de, filme_ate, faixa_de], ...]): cada trecho vira um item, com
    # crossfade curto na junção. Corte sempre em limite de compasso; esconda a emenda num respiro/vale da música.
    XF = rec.get('musica_xfade', 0.02); mus['trechos'] = []
    for k, (f0, f1, t0) in enumerate(rec.get('musica_trechos', [])):
        a0 = max(0.0, f0 - (XF if k else 0)); mus['trechos'].append({'pos': a0, 'len': f1 - a0 + (XF if k < len(rec['musica_trechos']) - 1 else 0), 'offs': t0 - (f0 - a0)})
    sfx_db = a.sfx_db + a.sfx_trim
    data = {'out': out.replace('\\', '/') + '/', 'nome': a.name, 'L': L, 'fps': fps, 'video': os.path.abspath(a.video).replace('\\', '/') if a.video else '',
            'musica': mus, 'itens': items, 'sfx_vol': 10 ** (sfx_db / 20), 'fade_efeitos': rec.get('efeitos_fade_final', True),
            'marcadores': sorted(([n, t] for n, t in EV.items()), key=lambda x: x[1]), 'mute': a.mute or '', 'render': bool(a.render)}
    lua_path = os.path.join(out, a.name + '.lua')
    with open(lua_path, 'w', encoding='utf8') as fh: fh.write('local DATA = ' + lua(data) + '\n' + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reaper', 'montar_sessao.lua'), encoding='utf8').read())
    json.dump({'receita': rec, 'itens': items, 'musica': mus, 'sfx_db': sfx_db, 'avisos': log}, open(os.path.join(out, a.name + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    logf = os.path.join(out, a.name + '.reaper.log')
    if os.path.exists(logf): os.remove(logf)
    boot = os.path.join(out, a.name + '_run.lua')   # partida: até erro de SINTAXE vira log + Quit (nunca janela modal)
    with open(boot, 'w', encoding='utf8') as fh:
        fh.write('local ok, err = pcall(dofile, ' + lua_str(lua_path) + ')\n'
                 'if not ok then local f = io.open(' + lua_str(logf) + ', "a"); f:write("ERRO: " .. tostring(err) .. "\\n"); f:close(); reaper.Main_OnCommand(40004, 0) end\n')
    rc = run_reaper([boot]); ok = os.path.exists(logf) and 'OK' in open(logf, encoding='utf8').read()
    print(open(logf, encoding='utf8').read() if os.path.exists(logf) else 'sem log do REAPER (o script não rodou)')
    if not ok: sys.exit(f'REAPER não confirmou a sessão (código {rc}); veja {logf}')
    if a.render:
        rpp = os.path.join(out, a.name + '.rpp'); wav = os.path.join(out, a.name + '.wav')
        if os.path.exists(wav): os.remove(wav)
        rc = run_reaper(['-renderproject', rpp]); time.sleep(1)
        if not os.path.exists(wav): sys.exit(f'render não gerou {wav} (código {rc})')
        print(f'render: {wav}')
    for l in log: print('AVISO', l)

def calibrar(a):
    r, f = load(a.render)[:, 0], load(a.ref)[:, 0]; n = min(len(r), len(f)); r, f = r[:n], f[:n]
    k = float(np.dot(r, f) / np.dot(r, r)); c = float(np.corrcoef(r, f)[0, 1])
    print(json.dumps({'escala_db': round(20 * np.log10(abs(k)), 2), 'correlacao': round(c, 4)}))

def comparar(a):
    A, B = load(a.a, 8000)[:, 0], load(a.b, 8000)[:, 0]
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
    for t in np.arange(a.de, a.ate, 0.1):
        i, j = int(t * 8000), int((t + 0.1) * 8000); print(f'{t:6.2f}s  A {db(A[i:j]):6.1f} dB   B {db(B[i:j]):6.1f} dB   Δ {db(B[i:j]) - db(A[i:j]):+5.1f}')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    b = sp.add_parser('build'); b.add_argument('--cues', required=True); b.add_argument('--events', required=True); b.add_argument('--lib', action='append', required=True)
    b.add_argument('--music', required=True); b.add_argument('--music-drop', type=float, required=True); b.add_argument('--film-drop', type=float, required=True)
    b.add_argument('--len', type=float, required=True); b.add_argument('--fps', type=float, required=True); b.add_argument('--video'); b.add_argument('--out', required=True)
    b.add_argument('--name', required=True); b.add_argument('--receita'); b.add_argument('--sfx-db', type=float, default=9); b.add_argument('--music-db', type=lambda v: v if v == 'auto' else float(v), default=-8)
    b.add_argument('--fade-in', type=float, default=0.4); b.add_argument('--fade-out', type=float, default=1.1); b.add_argument('--sfx-trim', type=float, default=0)
    b.add_argument('--mute', choices=['musica', 'efeitos']); b.add_argument('--render', action='store_true'); b.add_argument('--copiar-midia', action='store_true')
    c = sp.add_parser('calibrar'); c.add_argument('--render', required=True); c.add_argument('--ref', required=True)
    d = sp.add_parser('comparar'); d.add_argument('--a', required=True); d.add_argument('--b', required=True); d.add_argument('--de', type=float, default=0); d.add_argument('--ate', type=float, default=30)
    n = sp.add_parser('nota'); n.add_argument('receita'); n.add_argument('texto'); n.add_argument('--cues', required=True); n.add_argument('--fps', type=float, required=True)
    a = ap.parse_args()
    if a.cmd == 'nota':   # nota do usuário em texto → receita (lib/nota.py); depois reconstrua a sessão com --receita
        from lib.nota import nota; sys.exit(nota(a.receita, a.texto, a.cues, a.fps))
    {'build': build, 'calibrar': calibrar, 'comparar': comparar}[a.cmd](a)

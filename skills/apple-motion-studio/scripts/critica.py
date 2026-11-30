# Kit de crítica para um SUBAGENTE NOVO (quem não escreveu o filme), conforme references/critica.md.
#   python critica.py kit <render.mp4> --projeto <pasta do filme> [--rodada 1] [--timeline <render>.timeline.json] [--cues sound/cues-sfx.json ...]
# Gera <projeto>/review/critica-r<N>/ com:
#   contato.jpg        folha de contato a 2 quadros/s (proporção preservada)
#   celular/           leitura a 360 px + áreas da interface do Reels (qa_celular.py)
#   rapido/            12 quadros seguidos no segundo de maior movimento (pulos, legenda dupla, bordas)
#   medicoes.txt       qa_frames.py, qa_audio.py deliver e, se houver, os avisos do mix.py (pico atrasado, timbre)
#   BRIEF.md           o pedido para o crítico: critérios, tetos, onde estão as imagens e o que escrever em <projeto>/revisao.md
# Depois, o agente principal lança o subagente com: "Leia <...>/BRIEF.md e siga" (Claude Code: ferramenta Agent; Codex: um
# novo agente/sessão). Sem subagente disponível, faça você mesmo com voz de crítico e diga isso na entrega.
import argparse, os, subprocess, sys, json, glob
import numpy as np
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8')
    except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib.tools import find_tool
FFMPEG, FFPROBE = find_tool('ffmpeg'), find_tool('ffprobe', required=False)

def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, encoding='utf8', errors='replace', **kw)

def info(mp4):
    o = run([FFPROBE, '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'json', mp4]).stdout
    j = json.loads(o); s = j['streams'][0]; n, d = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(n) / float(d), float(j['format']['duration'])

def mais_movimento(mp4, dur):
    """Segundo com maior diferença entre quadros (vídeo reduzido a 64 px de largura, 10 quadros/s)."""
    raw = subprocess.run([FFMPEG, '-v', 'error', '-i', mp4, '-vf', 'fps=10,scale=64:-2,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    w, h, _, _ = info(mp4); hh = int(round(64 * h / w / 2) * 2); fr = np.frombuffer(raw, np.uint8).reshape(-1, hh, 64).astype(np.float32)
    # janela curta (0,3 s): os 12 quadros seguidos cobrem só ~0,2 s, então o centro tem de cair no pico, não numa média de 1 s
    # (caso real, rodada 3: a média de 1 s escolheu 5,3 s, um trecho quase parado antes do drop)
    d = np.abs(np.diff(fr, axis=0)).mean((1, 2)); k = np.convolve(d, np.ones(3), 'valid')
    return max(0.0, float((np.argmax(k) + 1) / 10) - 0.1)

def kit(a):
    w, h, fps, dur = info(a.render)
    out = os.path.join(a.projeto, 'review', f'critica-r{a.rodada}'); os.makedirs(out, exist_ok=True)
    cols = 6 if h > w else 4; rows = int(np.ceil(dur * 2 / cols)); tw = 240 if h > w else 480
    subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', a.render, '-vf', f'fps=2,scale={tw}:-2,tile={cols}x{rows}', '-frames:v', '1', os.path.join(out, 'contato.jpg')], check=True)
    run([sys.executable, os.path.join(HERE, 'qa_celular.py'), a.render, '--saida', os.path.join(out, 'celular')])
    t0 = mais_movimento(a.render, dur); rd = os.path.join(out, 'rapido'); os.makedirs(rd, exist_ok=True)
    subprocess.run([FFMPEG, '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-i', a.render, '-frames:v', '12', '-vf', f'scale={540 if h > w else 960}:-2', os.path.join(rd, 'q%02d.jpg')], check=True)
    med = []
    tl = a.timeline or (os.path.splitext(a.render)[0] + '.timeline.json')
    med.append('== qa_frames\n' + run([sys.executable, os.path.join(HERE, 'qa_frames.py'), a.render] + (['--timeline', tl] if os.path.exists(tl) else [])).stdout)
    med.append('== qa_audio deliver\n' + run([sys.executable, os.path.join(HERE, 'qa_audio.py'), 'deliver', a.render] + (['--timeline', tl] if os.path.exists(tl) else [])).stdout)
    if a.mix_log and os.path.exists(a.mix_log): med.append('== mix.py\n' + open(a.mix_log, encoding='utf8', errors='replace').read())
    open(os.path.join(out, 'medicoes.txt'), 'w', encoding='utf8').write('\n'.join(med))
    brief = f"""# Crítica do filme (rodada {a.rodada}) — você NÃO escreveu este filme

Filme: `{os.path.abspath(a.render)}` ({w}x{h}, {fps:g} fps, {dur:.2f} s). Projeto: `{os.path.abspath(a.projeto)}`.
Leia primeiro: `{os.path.join(os.path.dirname(HERE), 'references', 'critica.md')}` (critérios, tetos automáticos e regras) e, se existirem,
`copy.md` e `studio-state.json` do projeto (o que o filme quer dizer e o que o usuário pediu).

Olhe TODAS as imagens (é obrigatório):
- `{os.path.join(out, 'contato.jpg')}` — 2 quadros por segundo, em ordem;
- `{os.path.join(out, 'celular')}` — leitura a 360 px e áreas cobertas pela interface do Reels;
- `{rd}` — 12 quadros seguidos a partir de {t0:.1f} s (o trecho de maior movimento).
Medições prontas: `{os.path.join(out, 'medicoes.txt')}` (QA de quadros, loudness, avisos do mix: pico atrasado e TIMBRE).
Você não ouve o áudio: julgue o som pelas medições e avisos (um AVISO TIMBRE não resolvido limita "Sincronia do som" a 7).

Escreva `{os.path.join(os.path.abspath(a.projeto), 'revisao.md')}` (acrescente "## Rodada {a.rodada}" se o arquivo já existir) com:
1. a tabela de critérios com nota 1–10 e evidência (tempo, quadro, medição);
2. os 3 piores problemas, por dano ao filme;
3. uma correção testável para cada um;
4. o veredito: ENTREGAR (tudo ≥ 8) ou MAIS UMA RODADA.
Seja severo: 8 = dá para entregar a um cliente exigente. Não elogie sem evidência. Responda ao final com o veredito e as notas numa linha.
"""
    open(os.path.join(out, 'BRIEF.md'), 'w', encoding='utf8').write(brief)
    print(f'kit: {out}\n  contato.jpg · celular/ · rapido/ (a partir de {t0:.1f} s) · medicoes.txt · BRIEF.md')
    print(f'Agora lance um subagente novo com: "Leia {os.path.join(out, "BRIEF.md")} e siga." e confira revisao.md depois.')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    k = sp.add_parser('kit'); k.add_argument('render'); k.add_argument('--projeto', required=True); k.add_argument('--rodada', type=int, default=1)
    k.add_argument('--timeline'); k.add_argument('--mix-log', help='saída salva do mix.py (para os avisos de pico e timbre)')
    a = ap.parse_args(); kit(a)

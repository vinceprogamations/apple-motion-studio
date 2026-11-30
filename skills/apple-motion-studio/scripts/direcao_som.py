# Direção de som do filme: a pergunta dos três modos, o registro da escolha e a comparação A/B curta do modo 2.
# Guia: references/sound.md § Direção de som (três modos) · pesquisa do modo 3: references/sfx-apple-beta.md
#   python direcao_som.py pergunta                                   # o texto da pergunta, como o usuário vê
#   python direcao_som.py estado <projeto> ["<pedido>"]              # exit 0 seguir (imprime o modo) · 3 perguntar · 0 + "pular" sem menu
#   python direcao_som.py escolher <projeto> "<resposta>" [--por usuario|agente]   # aceita 1/2/3, nome ou descrição
#   python direcao_som.py trecho --video <mp4> --a <mixA.wav> --b <mixB.wav> --de 8.2 --ate 11 --out <pasta>
#        # só o trecho decisivo: A.mp4 e B.mp4 com a mesma entrada/saída e loudness igualado (nada de render inteiro)
#   python direcao_som.py decisao <projeto> --trecho 8.2-11 --a "<hipótese A>" --b "<hipótese B>" --escolha A|B --motivo "<uma frase>" [--trilha <faixa>]
import sys, os, json, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8')
    except Exception: pass
from lib import som_direcao as SD
from lib import delegation as D
from lib.tools import find_tool

def carregar(proj):
    p = os.path.join(proj, 'studio-state.json'); return json.load(open(p, encoding='utf8')) if os.path.exists(p) else None

def lufs(ff, path):
    r = subprocess.run([ff, '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf8', errors='replace')
    for line in reversed(r.stderr.splitlines()):
        if line.strip().startswith('I:') and 'LUFS' in line: return float(line.split()[1])
    return None

def trecho(a):
    ff = find_tool('ffmpeg'); os.makedirs(a.out, exist_ok=True); dur = a.ate - a.de; alvo = -16.0; out = {}
    for nome, mix in (('A', a.a), ('B', a.b)):
        wav = os.path.join(a.out, f'{nome}.wav')
        subprocess.run([ff, '-v', 'error', '-y', '-ss', str(a.de), '-t', str(dur), '-i', mix, '-ar', '48000', '-ac', '2', wav], check=True)
        l0 = lufs(ff, wav); g = (alvo - l0) if l0 is not None else 0.0
        mp4 = os.path.join(a.out, f'{nome}.mp4')
        subprocess.run([ff, '-v', 'error', '-y', '-ss', str(a.de), '-t', str(dur), '-i', a.video, '-i', wav, '-map', '0:v:0', '-map', '1:a:0',
                        '-af', f'volume={g:.2f}dB,afade=t=in:d=0.03,afade=t=out:st={max(dur - 0.05, 0):.3f}:d=0.05',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '320k', '-shortest', mp4], check=True)
        out[nome] = {'mp4': mp4, 'lufs_original': l0, 'ganho_db': round(g, 2), 'lufs_final': lufs(ff, mp4)}
    out['trecho'] = [a.de, a.ate]; out['nota'] = 'mesma entrada/saída e loudness igualado; ouça os dois com a imagem antes de levar ao filme inteiro'
    json.dump(out, open(os.path.join(a.out, 'trecho.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(f"A {out['A']['lufs_final']} LUFS · B {out['B']['lufs_final']} LUFS · {dur:.2f} s → {a.out}")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['pergunta', 'estado', 'escolher', 'trecho', 'decisao'])
    ap.add_argument('args', nargs='*'); ap.add_argument('--por', default='usuario', choices=['usuario', 'agente'])
    for k in ('video', 'a', 'b', 'out', 'trecho', 'escolha', 'motivo', 'trilha'): ap.add_argument('--' + k)
    ap.add_argument('--de', type=float); ap.add_argument('--ate', type=float); a = ap.parse_args()
    if a.cmd == 'pergunta': print(SD.texto_pergunta()); return
    if a.cmd == 'trecho': trecho(a); return
    proj = a.args[0]; st = carregar(proj)
    if a.cmd == 'estado':
        v, modo, m = SD.situacao(st, a.args[1] if len(a.args) > 1 else '')
        if v == 'perguntar': print(m); sys.exit(3)
        print(f'pular: {m}' if v == 'pular' else f'seguir: modo {SD.MODOS[modo][0]} — {SD.MODOS[modo][1]} ({m})')
        if v == 'seguir': print('leia: ' + ' · '.join(SD.LEITURA[modo]))
        return
    if st is None: sys.exit(f'sem studio-state.json em {proj}: rode studio.py state init antes')
    if a.cmd == 'escolher':
        ok, m = SD.registrar(st, a.args[1], a.por)
        if not ok: sys.exit(m)
        D.save(proj, st); print(f'registrado: modo {SD.MODOS[m][0]} — {SD.MODOS[m][1]} ({st["decisions"]["direcao-som"]["status"]})'); return
    if a.cmd == 'decisao':
        ok, m = SD.comparar(st, a.trecho, a.a, a.b, (a.escolha or '').upper(), a.motivo or '', a.trilha)
        if not ok: sys.exit('recusado: ' + m)
        D.save(proj, st); print('decisão guardada: ' + m)

if __name__ == '__main__': main()

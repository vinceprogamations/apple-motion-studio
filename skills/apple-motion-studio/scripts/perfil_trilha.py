# Perfil de uma trilha antes de usá-la: quanto é harmônica, onde vira ruído (riser), onde está o drop e qual trecho, em
# compassos inteiros, serve antes do drop do filme. Nasceu de um caso real (28/11/2026): uma faixa dura foi recusada ("parece
# um schranz, não uma música harmônica") e o trecho antes do drop da faixa seguinte era um riser de ruído ("nave alienígena").
#
#   python perfil_trilha.py <faixa> [--bpm 117.73] [--drop 98.155] [--filme-drop 6.0] [--len 10] [--json saida.json]
#
# Medidas por janela de 0,5 s (110 Hz–4 kHz):
#   tonal  = energia do croma mais forte / soma do croma (≈0,11 batida dura … ≈0,30 acordes sem bateria)
#   ruido  = planura espectral (≈0,2–0,3 acordes sem bateria; ≈0,5 dance com bateria; ≥0,7 distorção/ruído)
# Veredito (janelas com som, mediana de ruído), calibrado nas escolhas do usuário: aprovadas (Club, Slow Dreams, Product
# Launch, Christmas Celebration, Fashion) têm tonal 0,15–0,20 e ruído 0,48–0,56; a recusada por "schranz" (Fugu Vibes) tem
# tonal 0,11 e ruído 0,75. "dura/ruidosa" = tonal < 0,13 ou ruído > 0,68 · "harmônica" = tonal ≥ 0,145 e ruído ≤ 0,60.
# Gosto (techno, sino natalino brega) não se mede aqui: veja a memória de gosto do usuário.
# Com --bpm e --drop: lista os candidatos a drop (saltos de energia) e, com --filme-drop, os 5 melhores trechos de N compassos
# antes do drop (deslocados em compassos inteiros, então a grade do filme continua valendo) com a linha pronta para a receita
# do REAPER (`musica_trechos`). Exit 3 se a faixa for dura/ruidosa (não ofereça sem dizer isso).
import argparse, json, subprocess, sys
import numpy as np
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8')
    except Exception: pass
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from lib.tools import find_tool
FFMPEG = find_tool('ffmpeg')
SR, N = 16000, 2048
FQ = np.fft.rfftfreq(N, 1 / SR); BAND = (FQ > 110) & (FQ < 4000)
PC = (np.round(12 * np.log2(FQ[BAND] / 440)) % 12).astype(int)

def decode(p):
    raw = subprocess.run([FFMPEG, '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

def janela(x, t, d=0.5):
    seg = x[int(t * SR):int((t + d) * SR)]
    if len(seg) < N: return None
    fr = np.lib.stride_tricks.sliding_window_view(seg, N)[::512] * np.hanning(N); S = np.abs(np.fft.rfft(fr)).mean(0)
    C = np.array([S[BAND][PC == k].sum() for k in range(12)])
    return {'t': round(t, 2), 'rms': float(20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)),
            'tonal': float(C.max() / (C.sum() + 1e-12)), 'ruido': float(np.exp(np.log(S[BAND] + 1e-6 * S[BAND].max() + 1e-12).mean()) / (S[BAND].mean() + 1e-6 * S[BAND].max() + 1e-12))}

def perfil(x, passo=0.5):
    return [w for w in (janela(x, t) for t in np.arange(0, len(x) / SR - passo, passo)) if w]

def media(ws, k, a=None, b=None):
    v = [w[k] for w in ws if (a is None or w['t'] >= a) and (b is None or w['t'] < b)]
    return float(np.mean(v)) if v else float('nan')

def veredito(ton, ru):
    if ton < 0.13 or ru > 0.68: return 'dura/ruidosa'
    if ton >= 0.145 and ru <= 0.60: return 'harmônica'
    return 'neutra'

def trechos_ruido(ws, minimo=2.0):
    """Trechos ≥ 2 s com pouca altura definida e mais ruído que o normal da própria faixa (riser, chiado: o "som de nave")."""
    som = [w for w in ws if w['rms'] > -35]
    if not som: return []
    t25, rmed = np.percentile([w['tonal'] for w in som], 25), np.median([w['ruido'] for w in som])
    out, ini = [], None
    for w in ws + [{'t': 1e9, 'tonal': 1, 'ruido': 0, 'rms': -99}]:
        if w['rms'] > -35 and w['tonal'] <= t25 and w['ruido'] >= rmed + 0.05: ini = w['t'] if ini is None else ini
        else:
            if ini is not None and w['t'] - ini >= minimo: out.append((ini, w['t']))
            ini = None
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('faixa'); ap.add_argument('--bpm', type=float); ap.add_argument('--drop', type=float)
    ap.add_argument('--filme-drop', type=float); ap.add_argument('--len', type=float, default=10); ap.add_argument('--json')
    a = ap.parse_args()
    x = decode(a.faixa); ws = perfil(x); dur = len(x) / SR
    som = [w for w in ws if w['rms'] > -30] or ws
    ton, ru = float(np.mean([w['tonal'] for w in som])), float(np.median([w['ruido'] for w in som])); v = veredito(ton, ru)
    out = {'faixa': a.faixa, 'duracao': round(dur, 2), 'tonal': round(ton, 3), 'ruido': round(ru, 3), 'veredito': v}
    print(f'{a.faixa}\n  {dur:.1f} s · tonal {ton:.3f} · ruído {ru:.3f} → {v.upper()}')
    rz = trechos_ruido(ws); out['trechos_ruido'] = rz
    for i, j in rz: print(f'  ruído/riser contínuo {i:.1f}–{j:.1f} s (evite antes do drop: soa como "nave", chiado)')
    rms = np.array([w['rms'] for w in ws])
    saltos = sorted(((float(rms[i + 2] - rms[i - 2]), ws[i]['t']) for i in range(2, len(ws) - 2) if ws[i]['t'] >= 2.5), reverse=True)[:5]
    out['saltos'] = saltos; print('  saltos de energia (candidatos a drop):', ', '.join(f'{t:.1f} s (+{d:.0f} dB)' for d, t in saltos))
    if a.drop is not None:
        print(f'  depois do drop ({a.drop:.2f}–{a.drop + 4:.2f} s): tonal {media(ws, "tonal", a.drop, a.drop + 4):.3f} · ruído {media(ws, "ruido", a.drop, a.drop + 4):.3f}')
    if a.bpm and a.drop is not None and a.filme_drop:
        bar = 240 / a.bpm; pre = a.filme_drop; base = a.drop - pre; cands = []
        for k in range(0, 60):
            s0 = base - k * bar
            if s0 < 0: break
            w = [j for j in ws if s0 <= j['t'] < s0 + pre - 0.25]
            if not w: continue
            t_, r_ = float(np.mean([j['tonal'] for j in w])), float(np.mean([j['ruido'] for j in w])); e = float(np.mean([j['rms'] for j in w]))
            cands.append((t_ - 0.5 * r_, s0, k, t_, r_, e))
        orig = next((c for c in cands if c[2] == 0), None); cands.sort(reverse=True); out['antes_do_drop'] = []
        if orig and cands and cands[0][0] - orig[0] > 0.04:
            print(f'  AVISO: o trecho original antes do drop ({orig[1]:.2f} s) é bem menos harmônico/mais ruidoso que o melhor '
                  f'({cands[0][1]:.2f} s): tonal {orig[3]:.3f} × {cands[0][3]:.3f}, ruído {orig[4]:.3f} × {cands[0][4]:.3f}. Considere a emenda.')
            out['aviso_pre_drop'] = True
        print(f'  trechos para 0–{pre:.2f} s do filme (deslocados em compassos de {bar:.4f} s):')
        for sc, s0, k, t_, r_, e in cands[:5]:
            linha = [[0, round(pre - 0.06, 3), round(s0, 3)], [round(pre - 0.06, 3), a.len, round(a.drop - 0.06, 3)]]
            out['antes_do_drop'].append({'inicio': round(s0, 3), 'compassos_antes': k, 'tonal': round(t_, 3), 'ruido': round(r_, 3), 'rms': round(e, 1), 'musica_trechos': linha})
            nota = ' (trecho original, sem emenda)' if k == 0 else ''
            print(f'    {s0:7.2f} s · {k:2d} compassos antes · tonal {t_:.3f} · ruído {r_:.3f} · {e:5.1f} dB{nota}')
            if k: print(f'      receita: "musica_trechos": {json.dumps(linha)}')
    if a.json: json.dump(out, open(a.json, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    if v == 'dura/ruidosa': sys.exit(3)

if __name__ == '__main__': main()

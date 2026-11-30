# Recolore um logo PNG para a paleta do filme sem redesenhar a forma: mapa de gradiente pela luminância original.
# Cada pixel mantém alfa e o contraste relativo (faces claras continuam claras, escuras continuam escuras, as janelas
# do cubo e o texto não mudam de desenho); só a cor sai de um degradê do tom escuro para o tom de acento.
#   python logo_cores.py <logo.png> <saida.png> --escuro "#05070D" --acento "#1B5BFC" [--angulo 45] [--claro 0.35]
#   --angulo: direção do degradê em graus (0 = esquerda→direita, 90 = baixo→cima, 45 = canto inferior esquerdo → superior direito)
#   --claro:  quanto da cor de acento a parte mais escura do logo já recebe (0 = preto puro nas sombras, 1 = tudo acento)
# Regra: o logo da marca do cliente SEMPRE entra nas cores da paleta do filme (ex.: preto com degradê azul
# num filme azul). Forma, proporção e peças ficam intactas; só a cor é mapeada.
import sys, argparse, math
import numpy as np
from PIL import Image
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8')
    except Exception: pass

def hexrgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('entrada'); ap.add_argument('saida')
    ap.add_argument('--escuro', default='#05070D'); ap.add_argument('--acento', default='#1B5BFC')
    ap.add_argument('--angulo', type=float, default=45); ap.add_argument('--claro', type=float, default=0.35); a = ap.parse_args()
    im = np.asarray(Image.open(a.entrada).convert('RGBA')).astype(float); rgb, al = im[..., :3], im[..., 3:]
    lum = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]) / 255
    m = al[..., 0] > 8
    lo, hi = (np.percentile(lum[m], 2), np.percentile(lum[m], 98)) if m.any() else (0, 1)
    L = np.clip((lum - lo) / max(hi - lo, 1e-6), 0, 1)                      # contraste relativo do logo original
    h, w = L.shape; yy, xx = np.mgrid[0:h, 0:w]; th = math.radians(a.angulo)
    g = (xx / w) * math.cos(th) + (1 - yy / h) * math.sin(th); g = (g - g.min()) / max(np.ptp(g), 1e-6)   # posição no degradê
    esc, ac = hexrgb(a.escuro), hexrgb(a.acento)
    base = esc + (ac - esc) * g[..., None]                                 # degradê escuro → acento ao longo do ângulo
    k = (a.claro + (1 - a.claro) * L)[..., None]
    out = esc + (base - esc) * k
    Image.fromarray(np.dstack([np.clip(out, 0, 255), al]).astype(np.uint8), 'RGBA').save(a.saida)
    print(f'{a.saida}: {w}x{h} · {a.escuro} → {a.acento} · ângulo {a.angulo}° · forma e alfa preservados')

if __name__ == '__main__': main()

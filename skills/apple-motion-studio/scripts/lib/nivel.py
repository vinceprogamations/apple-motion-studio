"""Ganho automático da música (`--music-db auto` no finish.py e no reaper_sessao.py).

Antes, o ganho era fixo (−8 dB) e servia para faixas masterizadas "quentes"; numa faixa mais baixa, a música sumia sob os
efeitos (caso real: foi preciso −5 à mão). Regra medida nas mixes aprovadas: depois do drop, a música cortada fica
em torno de −13 dBFS RMS antes do loudnorm final (filme A: −7,7 dB + (−8) ≈ −15,7 no filme todo; filme B:
−6,2 + (−5) ≈ −11,2 depois do drop). O ganho fica entre −14 e 0 dB.
"""
import subprocess
import numpy as np

ALVO_DB = -13.0

def rms_db(x): return float(20 * np.log10(np.sqrt((np.asarray(x, dtype=np.float64) ** 2).mean()) + 1e-12))

def ganho_auto(ffmpeg, faixa, music_drop, film_drop, L, alvo=ALVO_DB):
    """Ganho (dB) para o trecho da faixa que toca do drop do filme até o fim (ou o filme todo, se o drop for no fim)."""
    ini = music_drop if film_drop is not None and film_drop < L - 1 else music_drop - (film_drop or 0)
    dur = (L - film_drop) if film_drop is not None and film_drop < L - 1 else L
    raw = subprocess.run([ffmpeg, '-v', 'error', '-ss', f'{max(0, ini):.3f}', '-t', f'{max(1.0, dur):.3f}', '-i', faixa,
                          '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    r = rms_db(np.frombuffer(raw, np.float32))
    return float(np.clip(alvo - r, -14, 0)), r

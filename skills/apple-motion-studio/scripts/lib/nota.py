"""Nota do usuário em texto → mudança na receita do REAPER (sound/reaper/receita*.json), sem editar JSON à mão.

Entende (português, com ou sem acento):
  "atrasa o toque dois quadros" · "adianta o drop 40 ms" · "atrasa a pílula 0,1 s"        → cue: quadros / segundos
  "tira o grave do drop" · "remove o brilho" · "sem o whoosh do fio"                        → cue: remover
  "o splash mais alto" · "abaixa o clique 4 dB" · "toque mais baixo"                        → cue: db (±3 dB sem número)
  "abaixa a música de 5,3 a 6 em 12 dB" · "fade final da música de 2 s"                     → musica_env / musica_fade_out
O alvo é achado pelo nome do evento (s1.toque → "toque") e, se a frase disser mais ("o grave do drop"), pelo arquivo do som
(sinônimos: grave→bass, brilho→shimmer/sparkle, clique→click…). Cada nota aplicada é registrada em receita["notas"] com o que mudou.
Tempos em quadros usam o FPS real do filme. Se o alvo for ambíguo ou não existir, nada muda e a lista de alvos possíveis é mostrada.
"""
import json, re, unicodedata, datetime, os

NUM = {'um': 1, 'uma': 1, 'dois': 2, 'duas': 2, 'tres': 3, 'quatro': 4, 'cinco': 5, 'seis': 6, 'sete': 7, 'oito': 8, 'nove': 9, 'dez': 10, 'meio': 0.5}
SIN = {'grave': ['bass', 'grave', 'sub', 'boom', 'low'], 'brilho': ['shimmer', 'sparkle', 'glitter', 'brilho', 'magic'], 'clique': ['click', 'clique', 'tap'],
       'whoosh': ['whoosh', 'woosh', 'swoosh', 'sweep'], 'impacto': ['impact', 'punch', 'hit', 'boom'], 'gota': ['drop_0', 'drip', 'gota'],
       'pop': ['pop'], 'sino': ['bell', 'chime'], 'confirmacao': ['confirm', 'success']}
STOP = {'o', 'a', 'os', 'as', 'do', 'da', 'de', 'no', 'na', 'em', 'som', 'efeito', 'barulho', 'e', 'um', 'uma', 'mais', 'menos', 'alto', 'baixo'}

def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')

def numero(tok):
    tok = tok.replace(',', '.')
    try: return float(tok)
    except ValueError: return NUM.get(tok)

def chaves(cues):
    seen, out = {}, []
    for c in cues:
        ev = c.get('event', str(c.get('at'))); k = f'{ev}#{seen.setdefault(ev, 0)}'; seen[ev] += 1
        out.append((k, ev, norm(c['file'])))
    return out

def alvos(frase, cues):
    """Cues que a frase aponta: pelo evento (sufixo depois do ponto) e, se houver outra palavra, pelo arquivo."""
    t = norm(frase); ks = chaves(cues); words = [w for w in re.findall(r'[a-z0-9]+', t) if w not in STOP]
    por_ev = [k for k in ks if norm(k[1].split('.')[-1]) in words or any(w and w in norm(k[1]) for w in words if len(w) > 3)]
    def casa_arq(k, w): return any(s in k[2] for s in SIN.get(w, [w]))
    extra = [w for w in words if not any(w == norm(k[1].split('.')[-1]) for k in ks) and (w in SIN or len(w) > 3)]
    if por_ev:
        fin = [k for k in por_ev if any(casa_arq(k, w) for w in extra)] if extra else []
        return [k[0] for k in (fin or por_ev)]
    return [k[0] for k in ks if any(casa_arq(k, w) for w in extra)]

def aplicar(rec, frase, cues, fps):
    t = norm(frase); mud = []
    m = re.search(r'(abaix|diminu)\w* a musica de ([\d.,]+) (?:a|ate) ([\d.,]+)(?: s)?(?: em ([\d.,]+) ?db)?', t)
    if m:
        a, b, g = numero(m.group(2)), numero(m.group(3)), -(numero(m.group(4)) if m.group(4) else 12)
        rec.setdefault('musica_env', []).extend([[round(a - 0.1, 3), 0], [a, g], [b, g], [round(b + 0.05, 3), 0]]); rec['musica_env'].sort()
        mud.append(f'música {g:+.0f} dB de {a} a {b} s')
    m = re.search(r'fade (?:final )?(?:da musica )?(?:de |com )?([\d.,]+) ?s', t)
    if m and 'musica' in t: rec['musica_fade_out'] = numero(m.group(1)); mud.append(f'fade final da música {rec["musica_fade_out"]} s')
    if mud: return mud
    ks = alvos(frase, cues)
    if not ks: return None
    for k in ks:
        adj = rec.setdefault('cue', {}).setdefault(k, {})
        m = re.search(r'(atras|adiant)\w*.*?(\d+[.,]?\d*|' + '|'.join(NUM) + r') ?(quadros?|frames?|ms|milissegundos?|s\b|seg\w*)', t)
        if m:
            v = numero(m.group(2)) * (1 if m.group(1) == 'atras' else -1); u = m.group(3)
            if u.startswith(('quadro', 'frame')): adj['quadros'] = adj.get('quadros', 0) + v; mud.append(f'{k}: {v:+g} quadros ({v / fps * 1000:+.0f} ms a {fps:g} fps)')
            else: s = v / 1000 if u.startswith(('ms', 'mili')) else v; adj['segundos'] = round(adj.get('segundos', 0) + s, 4); mud.append(f'{k}: {s * 1000:+.0f} ms')
            continue
        if re.search(r'\b(tira|tirar|remove|remover|corta|cortar|apaga|sem)\b', t): adj['remover'] = True; mud.append(f'{k}: removido'); continue
        m = re.search(r'([\d.,]+) ?db', t); g = numero(m.group(1)) if m else 3
        if re.search(r'mais baixo|abaix|diminu|menos alto|mais suave|baixinho', t): adj['db'] = adj.get('db', 0) - g; mud.append(f'{k}: −{g:g} dB')
        elif re.search(r'mais alto|aument|sobe|mais forte|destaca', t): adj['db'] = adj.get('db', 0) + g; mud.append(f'{k}: +{g:g} dB')
    return mud or None

def nota(receita, frase, cues_path, fps):
    rec = json.load(open(receita, encoding='utf8')) if os.path.exists(receita) else {}
    cues = json.load(open(cues_path, encoding='utf8'))
    mud = aplicar(rec, frase, cues, fps)
    if not mud:
        print('NÃO ENTENDI o alvo/ação. Alvos possíveis (evento#ordem · arquivo):')
        for k, ev, f in chaves(cues): print(f'  {k:18s} {f[:60]}')
        return 3
    rec.setdefault('notas', []).append({'quando': datetime.datetime.now().isoformat(timespec='seconds'), 'texto': frase, 'mudou': mud})
    json.dump(rec, open(receita, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    for x in mud: print('aplicado:', x)
    print(f'receita: {receita} (reconstrua a sessão com --receita para ouvir)'); return 0

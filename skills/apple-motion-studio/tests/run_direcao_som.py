# Aceitação da direção de som (três modos) e da regra do aparelho protagonista. Autocontido: estados temporários, áudio
# sintético de 3 s e um acervo falso; nada de render inteiro nem biblioteca.
#   python tests/run_direcao_som.py
import sys as _s0
for _st in (_s0.stdout, _s0.stderr):
    try: _st.reconfigure(encoding="utf-8")
    except Exception: pass
import os, sys, json, subprocess, shutil, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); os.chdir(ROOT)
sys.path.insert(0, 'scripts'); from lib.tools import find_tool; from lib import delegation as D; from lib import som_direcao as SD
FF = find_tool('ffmpeg'); PY = sys.executable; W = 'tests/_work/direcao-som'; EV = 'tests/evidence/14-direcao-som'
shutil.rmtree(W, ignore_errors=True); os.makedirs(W); os.makedirs(EV, exist_ok=True); SR = 48000; res = []
def check(name, ok, detail=''): res.append({'name': name, 'result': 'PASSOU' if ok else 'FALHOU', 'detail': detail}); print(('PASSOU' if ok else 'FALHOU'), name, '·', detail)
def run(*a): r = subprocess.run([PY, *a], capture_output=True, text=True, encoding='utf8', errors='replace'); return r.returncode, r.stdout + r.stderr
def ids(pedido, proj=None):
    a = ['scripts/briefing.py', 'perguntas', pedido, '--json'] + (['--projeto', proj] if proj else [])
    return [q['id'] for b in json.loads(run(*a)[1])['blocos'] for q in b]

# 1 modo guiado: o menu aparece uma vez, antes da trilha, e o gate pergunta
q = ids('Quero um filme de 20 s para a minha clínica')
check('guiado: menu no briefing, antes de "Que trilha?"', 'direcao_som' in q and q.index('direcao_som') == q.index('musica') - 1 and q.count('direcao_som') == 1, str(q))
p = f'{W}/guiado'; st = D.init(p, 'Quero um filme de 20 s para a minha clínica'); rc, out = run('scripts/direcao_som.py', 'estado', p)
check('guiado: gate e direcao_som.py estado perguntam (exit 3) com o texto do usuário', D.gate(st, 'direcao-som')[0] == 'perguntar' and rc == 3 and SD.PERGUNTA in out and 'SFX APPLE (BETA)' in out, out.splitlines()[0])

# 2 escolha explícita de cada opção, por número, nome ou descrição
casos = {'1': 'decide', 'opção 2': 'aprofundada', '3': 'apple-beta', 'Claude decide': 'decide', 'quero a direção sonora aprofundada': 'aprofundada',
         'SFX APPLE (BETA)': 'apple-beta', 'explora duas ideias e compara': 'aprofundada', 'usa a pesquisa dos lançamentos da Apple': 'apple-beta', 'azul': None}
got = {k: SD.interpretar(k) for k in casos}; check('resposta por número, nome ou descrição', got == casos, json.dumps(got, ensure_ascii=False))
for n, modo in (('1', 'decide'), ('2', 'aprofundada'), ('3', 'apple-beta')):
    pp = f'{W}/escolha-{n}'; D.init(pp, 'Quero um filme de 20 s'); rc, out = run('scripts/briefing.py', 'registrar', pp, json.dumps({'direcao_som': n}))
    s2 = D.load(pp); d = s2['decisions']['direcao-som']; rc2, out2 = run('scripts/direcao_som.py', 'estado', pp)
    check(f'opção {n} registrada e retomável', d['status'] == 'aprovado-usuario' and d['choice'] == modo and rc2 == 0 and 'direcao_som' not in ids('Quero um filme de 20 s', pp), out2.splitlines()[0])
st = D.init(f'{W}/no-pedido', 'Faça um filme de 15 s com o SFX APPLE (BETA)'); d = st['decisions']['direcao-som']
check('escolha escrita no pedido: sem pergunta', d['status'] == 'aprovado-usuario' and d['choice'] == 'apple-beta' and D.gate(st, 'direcao-som')[0] == 'seguir', d['status'])

# 3 autonomia total = modo 1, nenhuma pergunta de gosto
st = D.init(f'{W}/aut', 'Faça o comercial inteiro, decide tudo.'); v, modo, m = SD.situacao(st)
check('autônomo: modo 1 delegado, sem menu', v == 'seguir' and modo == 'decide' and st['decisions']['direcao-som']['status'] == 'delegado-agente'
      and ids('Faça o comercial inteiro, decide tudo.') == ['estimativa'] and not [s for s in D.STAGES if D.gate(st, s)[0] == 'perguntar'], m)
st = D.init(f'{W}/aut3', 'Decide tudo, mas use a direção sonora aprofundada.'); check('autônomo com pedido expresso de outro modo', SD.situacao(st)[1] == 'aprofundada', st['mode'])

# 4 trilha reservada: ao usuário (só essa pergunta) e a um terceiro
st = D.init(f'{W}/hib', 'Faça tudo, mas quero escolher a música.'); q = [s for s in D.STAGES if D.gate(st, s)[0] == 'perguntar']
check('híbrido: pergunta só a música; direção de som em modo 1', q == ['musica'] and SD.situacao(st)[1] == 'decide', str(q))
p = f'{W}/terceiro'; st = D.init(p, 'Faça tudo.'); D.require_third(st, 'musica', 'cliente'); SD.registrar(st, '2', 'usuario')
ok1, m1 = SD.comparar(st, '8.2-11', 'virada pela música', 'virada pelo som do objeto', 'B', 'o contato prova o acabamento', trilha='faixa-x.mp3')
ok2, m2 = SD.comparar(st, '8.2-11', 'objeto em primeiro plano', 'objeto recuado', 'A', 'o fecho se entende sem a trilha')
check('trilha de terceiro: gate pergunta ao terceiro; A/B não fixa trilha, compara só o som', D.gate(st, 'musica')[0] == 'perguntar' and 'cliente' in D.gate(st, 'musica')[1] and not ok1 and ok2, f'{m1} | {m2}')

# 5 retomada com escolha salva e retomada de projeto antigo (sem o campo)
p = f'{W}/retoma'; st = D.init(p, 'Quero um filme de 20 s'); SD.registrar(st, '3'); D.save(p, st); s2 = D.load(p)
check('retomada: escolha salva vale, menu não reabre', SD.situacao(s2)[:2] == ('seguir', 'apple-beta') and 'direcao_som' not in ids('Quero um filme de 20 s', p))
p = f'{W}/antigo'; os.makedirs(p); velho = {'version': 1, 'mode': 'guiado', 'words': 'filme antigo', 'constraints': {}, 'requires': [], 'master': None, 'next': None, 'history': [],
        'decisions': {'storyboard': {'status': 'aprovado-usuario', 'by': 'usuario', 'choice': 'v3', 'date': '2026-11-20'},
                      'musica': {'status': 'aprovado-usuario', 'by': 'usuario', 'choice': 'faixa-aprovada.mp3', 'date': '2026-11-21'},
                      'master': {'status': 'aguardando-usuario', 'scope': 'modo guiado: checkpoint acordado', 'date': '2026-11-20'}}}
json.dump(velho, open(f'{p}/studio-state.json', 'w', encoding='utf8'))
antes = open(f'{p}/studio-state.json', encoding='utf8').read(); s2 = D.load(p); v, modo, m = SD.situacao(s2); rc, out = run('scripts/direcao_som.py', 'estado', p)
pend = [s for s in D.STAGES if D.gate(s2, s)[0] == 'perguntar']
check('projeto anterior sem o campo: modo 1, sem pergunta, decisões preservadas', v == 'seguir' and modo == 'decide' and rc == 0 and pend == ['master']
      and open(f'{p}/studio-state.json', encoding='utf8').read() == antes and 'direcao_som' not in ids('filme antigo', p), f'{m}; pendentes {pend}')
rc, out = run('scripts/studio.py', 'state', 'show', p, '--curto'); check('studio.py state show lê o estado antigo', rc == 0, out.splitlines()[0] if out else '')

# 6 pedidos sem som não abrem o menu
semsom = ['Só revise o texto do vídeo', 'só a copy do Reels, por favor', 'rode o QA do master', 'apenas a cor do plano 3', 'versão sem som para o telão']
got = {t: SD.situacao(None, t)[0] for t in semsom}
check('só copy / QA / ajuste sem som → sem menu', all(v == 'pular' for v in got.values()) and 'direcao_som' not in ids('Só revise o texto do vídeo'), json.dumps(got, ensure_ascii=False))

# 7 os três modos chegam ao mesmo QA (e os scripts de entrega não leem o modo)
qas = [SD.qa(m) for m in SD.MODOS]; leem = [f for f in ('mix.py', 'finish.py', 'qa_audio.py', 'qa_frames.py') if 'direcao' in open(f'scripts/{f}', encoding='utf8').read()]
check('mesmo QA nos três modos', qas[0] == qas[1] == qas[2] and not leem, f'{len(qas[0])} checagens; scripts que leem o modo: {leem or "nenhum"}')

# 8 modo aprofundado: A/B só do trecho, loudness igualado, decisão guardada; trilha aprovada vale nas duas hipóteses
t = np.arange(SR * 3) / SR; base = 0.2 * np.sin(2 * np.pi * 110 * t)
def wav(path, y):
    y2 = np.stack([y, y], 1); w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y2, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
clique = np.zeros_like(t); i0 = int(1.5 * SR); clique[i0:i0 + 2400] = np.random.default_rng(1).normal(0, 0.6, 2400) * np.exp(-np.arange(2400) / 300)
wav(f'{W}/A.wav', base); wav(f'{W}/B.wav', 0.4 * base + clique)
subprocess.run([FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=black:s=320x180:r=30:d=3', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', f'{W}/previa.mp4'], check=True)
rc, out = run('scripts/direcao_som.py', 'trecho', '--video', f'{W}/previa.mp4', '--a', f'{W}/A.wav', '--b', f'{W}/B.wav', '--de', '1', '--ate', '2.5', '--out', f'{W}/ab')
j = json.load(open(f'{W}/ab/trecho.json', encoding='utf8')) if rc == 0 else {}
durs = [float(subprocess.run([find_tool('ffprobe') or 'ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{W}/ab/{k}.mp4'], capture_output=True, text=True).stdout) for k in 'AB'] if rc == 0 else [0, 9]
check('A/B do trecho: mesma duração e loudness igualado (±1 LU)', rc == 0 and abs(durs[0] - durs[1]) < 0.05 and abs(j['A']['lufs_final'] - j['B']['lufs_final']) <= 1.0, out.strip().splitlines()[-1] if out else '')
p = f'{W}/aprof'; st = D.init(p, 'Faça tudo com direção sonora aprofundada.'); D.approve(st, 'musica', 'faixa-aprovada.mp3'); D.save(p, st)
rc1, o1 = run('scripts/direcao_som.py', 'decisao', p, '--trecho', '1-2.5', '--a', 'virada pela música', '--b', 'virada pelo contato', '--escolha', 'B', '--motivo', 'o contato prova o fecho', '--trilha', 'outra.mp3')
rc2, o2 = run('scripts/direcao_som.py', 'decisao', p, '--trecho', '1-2.5', '--a', 'virada pela música', '--b', 'virada pelo contato', '--escolha', 'B', '--motivo', 'o contato prova o fecho', '--trilha', 'faixa-aprovada.mp3')
c = D.load(p)['decisions']['direcao-som'].get('comparacao', {})
check('modo 2 guarda a decisão; trilha aprovada não pode trocar entre hipóteses', rc1 != 0 and rc2 == 0 and c.get('escolha') == 'B' and c.get('motivo'), f'{o1.strip()} | {o2.strip()}')
st = D.init(f'{W}/m1', 'Faça tudo.'); check('comparação recusada fora do modo 2', not SD.comparar(st, '1-2', 'a', 'b', 'A', 'x')[0])

# 9 aparelho protagonista: acervo completo, incompleto, pago, retirada do símbolo
cheio = f'{W}/acervo-cheio/modelos-3d/sketchfab/apple_macbook_pro_2020'; os.makedirs(cheio + '/textures')
json.dump({'materials': [{'name': 'aluminium'}, {'name': 'apple_logo__aluminium'}]}, open(cheio + '/scene.gltf', 'w')); open(cheio + '/license.txt', 'w').write('CC-BY-4.0')
open(cheio + '/textures/macbook_logo_baseColor.png', 'wb').write(b'x')
rc, out = run('scripts/acervo.py', 'aparelho', 'notebook', '--dir', f'{W}/acervo-cheio')
check('acervo completo: usa o local e aponta o símbolo a retirar', rc == 0 and 'apple_logo__aluminium' in out and 'macbook_logo' in out and 'não é descartado' in out and 'MacBook, tampa limpa' in out, out.splitlines()[0])
os.makedirs(f'{W}/acervo-vazio/modelos-3d'); rc, out = run('scripts/acervo.py', 'aparelho', 'notebook', '--dir', f'{W}/acervo-vazio')
check('acervo incompleto: roteiro de busca, licença, pago espera, sem aproximação genérica calada', rc == 3 and 'adaptação'.upper() in out.upper() and 'Pago' in out and 'espere a autorização' in out and 'ANTES' in out, out.splitlines()[0])
skill = open('SKILL.md', encoding='utf8').read(); acv = open('references/acervo.md', encoding='utf8').read(); bl = open('references/blender.md', encoding='utf8').read()
check('instruções localizáveis: SKILL → acervo.md § Aparelho protagonista ← blender.md', 'acervo.md` § Aparelho protagonista' in skill and '## Aparelho protagonista' in acv
      and 'sem a maçã' in acv and 'Pago → informe o valor' in acv and 'Aparelho protagonista' in bl)

# 10 documentação: pergunta igual ao pedido do usuário, guia do modo 3 por seção, sem painel
snd = open('references/sound.md', encoding='utf8').read(); beta = open('references/sfx-apple-beta.md', encoding='utf8').read()
secs = ['## Caderno de casos', '## Música que resolve o briefing', '## Gesto, timbre e repetição', '## Sessão de trabalho no REAPER', '## Escuta e entrega']
check('sound.md traz a pergunta e os três modos; sfx-apple-beta.md tem as seções citadas', '**Que direção de som você quer para este filme?**' in snd and all(s in beta for s in secs)
      and all(x.split(' § ')[1].split(' (')[0] in beta for x in SD.LEITURA['apple-beta']) and 'painel' not in skill.lower(), '')
check('REAPER: nenhuma automação nova nesta mudança (comparação curta é ffmpeg; reaper.md segue igual)', not os.path.exists('scripts/reaper/direcao_som.lua'), 'nada a testar em sessão descartável')

json.dump(res, open(f'{EV}/resultado.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
f = [r for r in res if r['result'] != 'PASSOU']; print(f'\n{len(res) - len(f)}/{len(res)} passaram'); sys.exit(1 if f else 0)

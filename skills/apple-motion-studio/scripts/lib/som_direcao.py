"""Direção de som do filme: a pergunta única dos três modos, a leitura da resposta e o registro no studio-state.json.

A escolha vive no mesmo mecanismo de estado das outras etapas (decisions['direcao-som'] em lib/delegation.py):
  aprovado-usuario  o usuário escolheu (no pedido ou respondendo à pergunta)
  delegado-agente   o usuário delegou o filme/o som antes da pergunta → modo 1 (Claude decide)
  aguardando-usuario  modo guiado ou som reservado: a pergunta está aberta
Projeto anterior à pergunta (estado versão 1) segue sem perguntar, em modo 1, preservando o que foi decidido e aprovado.
Nenhum modo muda o modelo, o esforço ou o QA da entrega: QA_COMUM vale para os três."""
import re, unicodedata, datetime

MODOS = {
    'decide': (1, 'Claude decide',
               'escolho trilha, efeitos e mix de acordo com o briefing e entrego a melhor versão.'),
    'aprofundada': (2, 'Direção sonora aprofundada',
                    'exploro duas ideias de som para o trecho decisivo, comparo as duas com a imagem e desenvolvo a que funcionar melhor.'),
    'apple-beta': (3, 'SFX APPLE (BETA)',
                   'uso a pesquisa sobre clipes, Reels e lançamentos da Apple para criar uma direção de música e efeitos própria para a sua marca.'),
}
PERGUNTA = 'Que direção de som você quer para este filme?'
# o que cada modo lê (seções carregadas sob demanda, nunca o guia inteiro)
LEITURA = {
    'decide': ['references/sound.md § Direção sonora', 'references/sound.md § Gesto antes de decoração'],
    'aprofundada': ['references/sound.md § Direção sonora', 'references/sound.md § Gesto antes de decoração',
                    'references/sfx-apple-beta.md § Sessão de trabalho no REAPER (passo 6)'],
    'apple-beta': ['references/sfx-apple-beta.md § Caderno de casos (só o caso que serve ao briefing)',
                   'references/sfx-apple-beta.md § Música que resolve o briefing', 'references/sfx-apple-beta.md § Gesto, timbre e repetição'],
}
# o mesmo QA nos três modos (a direção muda o processo editorial, nunca o nível técnico da entrega)
QA_COMUM = ['mix.py: desvio 0 ms e AVISOS TIMBRE resolvidos', 'finish.py: −14 LUFS / ≤ −1 dBTP no MP4 decodificado',
            'qa_audio.py deliver', 'qa_frames.py + studio.py promote', 'critica.py (critério Sincronia do som)',
            'registro do que foi medido, do que foi ouvido e do que o usuário avaliou']

def _n(s): return ''.join(c for c in unicodedata.normalize('NFD', (s or '').lower()) if unicodedata.category(c) != 'Mn')

def texto_pergunta():
    return PERGUNTA + '\n' + '\n'.join(f'{n}. **{rot}** — {desc}' for n, rot, desc in MODOS.values())

def opcoes():   # formato do AskUserQuestion / briefing.py (recomendada primeiro)
    return [(rot + (' (Recommended)' if n == 1 else ''), desc[0].upper() + desc[1:]) for n, rot, desc in MODOS.values()]

def interpretar(resposta):
    """Número, nome ou descrição clara → id do modo; None se não der para saber com segurança."""
    t = ' ' + re.sub(r'[^a-z0-9 ]+', ' ', _n(resposta)) + ' '
    if re.search(r' (sfx )?apple( beta)? | beta |pesquisa (da|sobre a) apple|lancamentos da apple', t): return 'apple-beta'
    if re.search(r'aprofundad|duas ideias|duas hipoteses|compar[ae]', t): return 'aprofundada'
    if re.search(r'claude decide|voce decide|decide (voce|tu)|pode decidir|tanto faz|a que (voce|tu) achar', t): return 'decide'
    m = re.fullmatch(r'\s*(?:opcao|modo|op|n|numero)?\s*([123])\s*', t)
    if m: return {'1': 'decide', '2': 'aprofundada', '3': 'apple-beta'}[m.group(1)]
    return None

def no_pedido(palavras):
    """Escolha explícita já escrita no pedido (sem pergunta). Exige o nome do modo, não um número solto."""
    t = ' ' + _n(palavras) + ' '
    if re.search(r'sfx apple|apple \(?beta|modo apple', t): return 'apple-beta'
    if re.search(r'(direcao sonora|direcao de som|som) aprofundad|duas ideias de som', t): return 'aprofundada'
    if re.search(r'\bclaude decide (o som|a trilha|trilha|som)|\bmodo 1 (de|do) som', t): return 'decide'
    return None

def sem_menu(pedido):
    """Pedido que não produz áudio: só texto/copy, só QA/diagnóstico, ajuste sem som → nunca abre o menu."""
    t = ' ' + _n(pedido) + ' '
    if re.search(r'\bsem (som|audio)\b|\bmudo\b', t): return 'pedido sem som'
    if re.search(r'\b(so|somente|apenas) (o |a |os |as )?(texto|textos|copy|roteiro|legenda|frase|slogan)s?\b|\brevis(ar|e|ao) (do |o )?(texto|copy)\b', t):
        return 'pedido só de texto'
    if re.search(r'\b(so|somente|apenas) (o |um |uma )?(qa|diagnostico|analise|avaliacao|checagem)\b|\b(rode|roda|rodar) (o )?qa\b', t):
        return 'pedido só de QA/diagnóstico'
    if re.search(r'\b(so|somente|apenas) (a |o )?(imagem|cor|cores|corte|enquadramento)\b', t) and not re.search(r'\b(som|musica|trilha|sfx|efeito)', t):
        return 'ajuste sem som'
    return None

def legado(st):
    """Estado criado antes da pergunta existir (versão 1) — retomada preserva o que foi decidido."""
    return (st or {}).get('version', 1) < 2

def situacao(st, pedido=''):
    """('perguntar', None, texto) · ('seguir', modo, motivo) · ('pular', None, motivo)."""
    if pedido and sem_menu(pedido): return 'pular', None, sem_menu(pedido)
    if st and st.get('constraints', {}).get('musica') is False and st.get('constraints', {}).get('sfx') is False:
        return 'pular', None, 'filme sem música e sem efeitos'
    d = (st or {}).get('decisions', {}).get('direcao-som')
    if d and d.get('choice') in MODOS: return 'seguir', d['choice'], f"{d['status']}: {MODOS[d['choice']][1]}"
    exp = no_pedido(pedido)
    if exp: return 'seguir', exp, 'escolha explícita no pedido'
    if st is None: return 'perguntar', None, texto_pergunta()
    if legado(st): return 'seguir', 'decide', 'projeto anterior à pergunta: modo 1, decisões e aprovações registradas preservadas'
    if d is None or d['status'] in ('delegado-agente',):
        if st.get('mode') == 'guiado' and d is None: return 'perguntar', None, texto_pergunta()
        return 'seguir', 'decide', 'som delegado antes da pergunta → modo 1 (Claude decide)'
    if d['status'] == 'aguardando-usuario': return 'perguntar', None, texto_pergunta()
    return 'seguir', 'decide', d['status']

def registrar(st, resposta, por='usuario'):
    """Grava a escolha. Devolve (ok, modo|mensagem). por='usuario' = aprovado-usuario; 'agente' = delegado-agente."""
    modo = resposta if resposta in MODOS else interpretar(resposta)
    if not modo: return False, f'não entendi "{resposta}": responda 1, 2, 3 ou o nome do modo'
    hoje = datetime.date.today().isoformat(); dec = st.setdefault('decisions', {})
    old = dec.get('direcao-som') or {}
    status = 'aprovado-usuario' if por == 'usuario' else 'delegado-agente'
    dec['direcao-som'] = {**old, 'status': status, 'choice': modo, 'date': hoje, 'resposta': resposta}
    if por == 'usuario': dec['direcao-som']['by'] = 'usuario'
    st.setdefault('history', []).append({'stage': 'direcao-som', 'choice': modo, 'status': status, 'when': datetime.datetime.now().isoformat(timespec='seconds')})
    return True, modo

def comparar(st, trecho, a, b, escolha, motivo, trilha=None):
    """Modo 2: guarda a decisão depois da comparação A/B do trecho decisivo. Uma trilha aprovada vale nas duas hipóteses."""
    d = st.get('decisions', {}).get('direcao-som') or {}
    if d.get('choice') != 'aprofundada': return False, 'a comparação A/B é do modo 2 (direção sonora aprofundada)'
    if escolha not in ('A', 'B'): return False, 'escolha A ou B'
    mus = st.get('decisions', {}).get('musica') or {}
    if mus.get('status') in ('aprovado-usuario', 'aprovado-terceiro') and mus.get('choice') and trilha and _n(trilha) != _n(mus['choice']):
        return False, f'a trilha aprovada ({mus["choice"]}) vale nas duas hipóteses; a comparação usou outra ({trilha})'
    if mus.get('status') in ('exige-terceiro', 'aguardando-usuario') and trilha:
        return False, 'a trilha está reservada e ainda sem aprovação: compare só o som do objeto/efeitos, sem fixar a trilha'
    d['comparacao'] = {'trecho': trecho, 'A': a, 'B': b, 'escolha': escolha, 'motivo': motivo, 'trilha': trilha,
                       'por': 'agente' if d.get('status') == 'delegado-agente' or st.get('mode') == 'autonomo' else 'registrado pelo agente; usuário pode rever',
                       'date': datetime.date.today().isoformat()}
    st.setdefault('history', []).append({'stage': 'direcao-som', 'choice': f'comparação {trecho}: {escolha}', 'status': d.get('status'), 'when': datetime.datetime.now().isoformat(timespec='seconds')})
    return True, f'{escolha}: {motivo}'

def qa(modo): return list(QA_COMUM)   # deliberadamente igual para os três

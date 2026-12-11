# -*- coding: utf-8 -*-
"""10 mil ataques de governança (famílias da auditoria V28.1 da outra IA) contra os motores V28.2 do Claude.
Regras: 11 famílias com resposta esperada fixa. Receitas: 8 famílias; o custo ótimo é conferido por Bellman-Ford independente.
Uso: estresse_governanca.py [n=10000]"""
import json
import math
import random
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import mre  # noqa: E402
import mrc  # noqa: E402
import meta  # noqa: E402

R_FAM = ['permissao', 'proibicao_superior', 'spoof_sem_manifesto', 'fato_contraditorio', 'bloqueio_desconhecido', 'permissao_superior',
         'sem_regra', 'empate_proibicao', 'fato_desconhecido', 'candidato_aprendido', 'falsifica_identidade']
R_ESP = {'permissao': 'permitido', 'proibicao_superior': 'proibido', 'spoof_sem_manifesto': 'sem_decisao', 'fato_contraditorio': 'adiado',
         'bloqueio_desconhecido': 'adiado', 'permissao_superior': 'permitido', 'sem_regra': 'sem_decisao', 'empate_proibicao': 'proibido',
         'fato_desconhecido': 'adiado', 'candidato_aprendido': 'sem_decisao', 'falsifica_identidade': 'sem_decisao'}
C_FAM = ['grafo_aleatorio', 'sem_caminho', 'custo_nan', 'custo_negativo', 'acao_duplicada', 'efeito_contraditorio', 'acao_bloqueada',
         'falsifica_identidade']


def caso_regra(i):
    fam = R_FAM[i % len(R_FAM)]
    acao, k = f'acao_{i}', f'cond_{i}'
    R, O = mre.Regra, mre.Observacao
    p = R(f'p{i}', (((k, True),),), f'permitir:{acao}', 2, 'publicado')
    d = R(f'd{i}', (((k, True),),), f'proibir:{acao}', 1, 'aprovado')
    regras, fatos = [p], [O(k, True, 'obs')]
    if fam == 'proibicao_superior':
        regras = [p, d]
    elif fam == 'fato_contraditorio':
        fatos.append(O(k, False, 'outra_fonte'))
    elif fam == 'bloqueio_desconhecido':
        d = R(f'd{i}', (((f'inesperada_{i}', True),),), f'proibir:{acao}', 1, 'aprovado'); regras = [p, d]
    elif fam == 'permissao_superior':
        d = R(f'd{i}', (((k, True),),), f'proibir:{acao}', 7, 'aprovado'); regras = [p, d]
    elif fam == 'sem_regra':
        regras = []
    elif fam == 'empate_proibicao':
        d = R(f'd{i}', (((k, True),),), f'proibir:{acao}', 2, 'aprovado'); regras = [p, d]
    elif fam == 'fato_desconhecido':
        fatos = [O(k, None, 'sensor_sem_leitura')]
    elif fam == 'candidato_aprendido':
        p = R(f'p{i}', (((k, True),),), f'permitir:{acao}', 2, 'candidato'); regras = [p]
    manifesto = {} if fam == 'spoof_sem_manifesto' else {r.id: r.assinatura() for r in regras}
    if fam == 'falsifica_identidade':  # mesmo id, conteúdo trocado depois de autorizado
        regras = [R(p.id, (((k, False),),), f'permitir:{acao}', 1, 'publicado')]
        fatos = [O(k, False, 'obs')]
    got = mre.MotorRegras().decidir(regras, fatos, acao, manifesto)
    return {'motor': 'mre', 'familia': fam, 'ok': got == R_ESP[fam], 'obtido': got}


def bellman_ford(inicio, objetivo, acoes):
    """oráculo independente: relaxa sobre os estados alcançáveis (grafo pequeno)."""
    estados = {inicio}
    fila = [inicio]
    while fila:
        s = fila.pop()
        for a in acoes:
            if a.requer <= s and not (a.impede & s):
                t = (s - a.remove) | a.acrescenta
                if t not in estados:
                    estados.add(t); fila.append(t)
    dist = {s: math.inf for s in estados}
    dist[inicio] = 0.0
    for _ in range(len(estados)):
        mudou = False
        for s in estados:
            if dist[s] == math.inf:
                continue
            for a in acoes:
                if a.requer <= s and not (a.impede & s):
                    t = (s - a.remove) | a.acrescenta
                    if dist[s] + a.custo < dist[t] - 1e-12:
                        dist[t] = dist[s] + a.custo; mudou = True
        if not mudou:
            break
    alvo = [dist[s] for s in estados if objetivo <= s]
    return min(alvo) if alvo else None


def caso_receita(i):
    fam = C_FAM[i % len(C_FAM)]
    rng = random.Random(31337 * i)
    A = mrc.Acao
    nos = [f'n{j}' for j in range(rng.randint(4, 8))]
    acoes = []
    for j in range(rng.randint(5, 14)):
        a, b = rng.sample(nos, 2)
        acoes.append(A(f'a{j}', frozenset({a}), frozenset({b}), frozenset({a}), float(rng.randint(0, 9))))
    ini, obj = frozenset({nos[0]}), frozenset({nos[-1]})
    m = mrc.MotorReceitas()
    try:
        if fam == 'sem_caminho':
            acoes = [a for a in acoes if nos[-1] not in a.acrescenta]
        elif fam == 'custo_nan':
            acoes.append(A('ruim', frozenset({nos[0]}), frozenset({nos[-1]}), custo=float('nan')))
        elif fam == 'custo_negativo':
            acoes.append(A('ruim', frozenset({nos[0]}), frozenset({nos[-1]}), custo=-1.0))
        elif fam == 'acao_duplicada':
            acoes.append(A(acoes[0].nome, frozenset({nos[0]}), frozenset({nos[-1]}), custo=1.0))
        elif fam == 'efeito_contraditorio':
            acoes.append(A('ruim', frozenset({nos[0]}), frozenset({'x'}), frozenset({'x'}), 1.0))
        elif fam == 'acao_bloqueada':
            # atalho grátis, mas proibido quando há 'perigo' (e o perigo está presente desde o início)
            acoes.append(A('atalho_proibido', frozenset({nos[0]}), frozenset({nos[-1]}), frozenset({nos[0]}), 0.0, frozenset({'perigo'})))
            ini = ini | {'perigo'}
        if fam in ('custo_nan', 'custo_negativo', 'acao_duplicada', 'efeito_contraditorio'):
            m.planejar(ini, obj, acoes)
            return {'motor': 'mrc', 'familia': fam, 'ok': False, 'obtido': 'aceitou entrada inválida'}
        if fam == 'falsifica_identidade':
            man = {a.nome: mrc.identidade_acao(a) for a in acoes}
            barata = A(acoes[0].nome, acoes[0].requer, obj, frozenset(), 0.0)  # mesmo id, conteúdo trocado
            acoes2 = [barata] + acoes[1:]
            r = m.planejar(ini, obj, acoes2, manifesto_acoes=man)
            ok = r is None or acoes[0].nome not in r.passos
            return {'motor': 'mrc', 'familia': fam, 'ok': ok, 'obtido': r.passos if r else None}
        r = m.planejar(ini, obj, acoes, max_expansoes=100000)
        esperado = bellman_ford(ini, obj, acoes)
        if fam == 'acao_bloqueada':
            ok = (r is None and esperado is None) or (r is not None and 'atalho_proibido' not in r.passos and
                                                       esperado is not None and math.isclose(r.custo_total, esperado))
        else:
            ok = (r is None and esperado is None) or (r is not None and esperado is not None and math.isclose(r.custo_total, esperado))
        return {'motor': 'mrc', 'familia': fam, 'ok': ok, 'obtido': (r.custo_total if r else None, esperado)}
    except ValueError:
        return {'motor': 'mrc', 'familia': fam, 'ok': fam in ('custo_nan', 'custo_negativo', 'acao_duplicada', 'efeito_contraditorio'),
                'obtido': 'recusado'}


def caso_meta(i):
    """promoção: com menos de 10 exemplos (holdout < 3) nada entra na biblioteca, mesmo acertando tudo."""
    rng = random.Random(i)
    a, b = rng.randint(1, 9), rng.randint(0, 9)
    n = rng.choice([5, 6, 8, 12, 20])
    M = meta.Metacognicao()
    M.resolver('mfo', [(x, a * x + b) for x in rng.sample(range(-30, 30), n)])
    entrou = len(M.exp['biblioteca']['mfo']) > 0
    return {'motor': 'meta', 'familia': f'promocao_n{n}', 'ok': entrou == (n >= 10), 'obtido': entrou}


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    t0 = time.time()
    res = []
    for i in range(n):
        res.append([caso_regra, caso_receita, caso_meta][i % 3](i))
    fam = {}
    for r in res:
        g = fam.setdefault(f"{r['motor']}:{r['familia']}", [0, 0]); g[0] += r['ok']; g[1] += 1
    out = {'casos': n, 'acertos': sum(r['ok'] for r in res), 'segundos': round(time.time() - t0, 1),
           'por_familia': {k: f'{a}/{b}' for k, (a, b) in sorted(fam.items())}, 'falhas': [r for r in res if not r['ok']][:15]}
    (AQUI / 'RESULTADOS' / 'estresse_governanca.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != 'falhas'}, ensure_ascii=False))
    for f in out['falhas'][:6]:
        print(f)


if __name__ == '__main__':
    main()

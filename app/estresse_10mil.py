# -*- coding: utf-8 -*-
"""10 mil casos inéditos por programa, com oráculo (Claude, 11/11/2026).
Cada caso esconde uma verdade gerada ao acaso (fórmula, regra, receita, série), mostra ao motor só exemplos — alguns com ERRO de
propósito, como faria um modelo de IA — e confere a resposta em casos novos que o motor não viu.
Uso: estresse_10mil.py [mfo|mre|mrc|mcr|todos] [n=10000] [processos=6] [backend=numpy|torch]"""
import json
import math
import random
import string
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
MCR = AQUI.parent / 'original_mcr' / 'MCR_META_V3_FUNCIONAL'
sys.path.insert(0, str(MCR))
BACKEND = "numpy"
OFFSET = 10000


# ------------------------------------------------------------------------------------------- MFO
def caso_mfo(i):
    import mfo
    rng = random.Random(1000003 * i + 17)
    fam = rng.random()
    if fam < 0.35:
        a = rng.choice([v for v in range(-9, 10) if v] + [0.5, 1.5, 1.8, 2.5]); b = rng.randint(-30, 30)
        f = lambda x: a * x + b; nome = f'{a}*x+{b}'
        xs = rng.sample(range(-50, 51), 36)
    elif fam < 0.6:
        a = rng.choice([1, 2, 3, -1, -2]); b = rng.randint(-5, 5); c = rng.randint(-20, 20)
        f = lambda x: a * x * x + b * x + c; nome = f'{a}x²+{b}x+{c}'
        xs = rng.sample(range(-30, 31), 36)
    elif fam < 0.75:
        k = rng.randint(0, 3)
        f = lambda x: x * (x + k) / 2; nome = f'x(x+{k})/2'
        xs = rng.sample(range(1, 80), 36)
    elif fam < 0.9:
        a = rng.choice([1, 2, 3]); b = rng.randint(1, 9)
        f = lambda x: a * x ** 3 - b; nome = f'{a}x³-{b}'
        xs = rng.sample(range(-12, 13), 24)
    else:  # racional: só a busca enumerativa acha
        a = rng.choice([60, 100, 12, 32]); b = rng.randint(1, 5)
        f = lambda x: a / (x + b); nome = f'{a}/(x+{b})'
        xs = rng.sample(range(0, 60), 30)
    ruido = rng.choice([0, 0, 0.05, 0.1, 0.15])
    pares = []
    for x in xs:
        y = f(x)
        if rng.random() < ruido:
            y = y + rng.choice([-1, 1]) * rng.randint(1, 50)  # o "modelo" errou a conta
        pares.append((x, y))
    t0 = time.perf_counter()
    h = mfo.MotorFormulas(backend=BACKEND, semente=i).descobrir(pares)
    dt = time.perf_counter() - t0
    novos = [x + 0.5 for x in range(-20, 20) if (x + 0.5) not in xs and abs(x + 0.5 + (b if fam >= 0.9 else 0)) > 0.4]
    ok = bool(h) and h.estado != 'rejeitado' and mfo.equivalentes(h.expressao, f, novos)
    return {'ok': ok, 'familia': nome.split('*')[0] if fam < 0.35 else ['quad', 'tri', 'cub', 'rac'][int((fam >= 0.6) + (fam >= 0.75) + (fam >= 0.9)) - 1],
            'ruido': ruido, 'achou': h.texto if h else None, 'verdade': nome, 'estado': h.estado if h else None, 's': dt}


# ------------------------------------------------------------------------------------------- MRE
def caso_mre(i):
    import mre
    rng = random.Random(7919 * i + 3)
    k = rng.randint(5, 8)
    chaves = [f'a{j}' for j in range(k)]
    termos = []
    for _ in range(rng.randint(1, 3)):
        lits = rng.sample(chaves, rng.randint(1, 3))
        termos.append(tuple((c, rng.random() < 0.6) for c in lits))
    verdade = lambda at: any(all(at[c] == v for c, v in t) for t in termos)

    def amostra():
        return {c: rng.random() < 0.5 for c in chaves}
    ruido = rng.choice([0, 0, 0.03, 0.06, 0.1])
    ex = []
    for _ in range(90):
        at = amostra()
        r = verdade(at)
        if rng.random() < ruido:
            r = not r
        ex.append((at, r))
    t0 = time.perf_counter()
    h = mre.MotorRegras(semente=i).induzir(ex, min_acerto=0.85)
    dt = time.perf_counter() - t0
    if not h:
        return {'ok': False, 's': dt, 'ruido': ruido}
    f = mre.MotorRegras.funcao(h.regra)
    novos = [amostra() for _ in range(400)]
    acc = sum(f(a) == verdade(a) for a in novos) / len(novos)
    import itertools
    exato = all(f(dict(zip(chaves, bits))) == verdade(dict(zip(chaves, bits)))
                for bits in itertools.product([False, True], repeat=k))
    return {'ok': acc >= 0.98, 'exato': exato, 'acc_novos': acc, 'ruido': ruido, 'termos': len(termos), 's': dt,
            'achou': h.regra.texto(), 'estado': h.estado}


# ------------------------------------------------------------------------------------------- MRC
def _palavra(rng):
    return ''.join(rng.choice('bcdfgjlmnprstv') + rng.choice('aeiou') for _ in range(rng.randint(2, 4)))


def caso_mrc(i):
    import mrc
    rng = random.Random(104729 * i + 5)
    ops = list(mrc.OPS_TEXTO)
    seq = tuple(rng.choice(ops) for _ in range(rng.randint(1, 3)))
    ruido = rng.choice([0, 0, 0.05, 0.1])
    palavras = list({_palavra(rng) for _ in range(30)})[:16]
    ex = []
    for w in palavras:
        s = mrc.aplicar(seq, w)
        if rng.random() < ruido:
            s = s + rng.choice(string.ascii_lowercase)
        ex.append((w, s))
    t0 = time.perf_counter()
    h = mrc.MotorReceitas(semente=i).sintetizar(ex, max_passos=4)
    dt = time.perf_counter() - t0
    if not h:
        return {'ok': False, 's': dt, 'ruido': ruido}
    novos = [_palavra(rng) for _ in range(40)]
    ok = h.estado != 'rejeitado' and all(mrc.aplicar(h.passos, w) == mrc.aplicar(seq, w) for w in novos)
    return {'ok': ok, 'ruido': ruido, 'tam': len(seq), 'verdade': seq, 'achou': h.passos, 'estado': h.estado, 's': dt}


# ------------------------------------------------------------------------------------------- MCR-META (detecção de período)
def caso_mcr(i):
    from mcrmeta import signals
    import mcr_melhorias as MM
    rng = np.random.default_rng(15485863 * i + 1)
    n = int(rng.integers(120, 400))
    t = np.arange(n)
    tipo = int(rng.integers(0, 7))
    per = int(rng.integers(3, 25))
    noise = rng.normal(0, rng.uniform(0.3, 1.0), n)
    if tipo == 0:
        x, esperado = rng.uniform(1, 3) * np.sin(2 * np.pi * t / per) + noise, True
    elif tipo == 1:
        x, esperado = rng.uniform(.05, .3) * t + rng.uniform(1, 3) * np.sin(2 * np.pi * t / per) + noise, True
    elif tipo == 2:
        x, esperado = np.cumsum(rng.normal(0, .3, n)) + rng.uniform(1.5, 3) * np.sin(2 * np.pi * t / per) + noise, True
    elif tipo == 3:
        x, esperado = noise, False
    elif tipo == 4:
        x, esperado = np.cumsum(noise), False
    elif tipo == 5:
        x, esperado = rng.uniform(.05, .3) * t + noise, False
    else:
        x, esperado = np.where(t > n // 2, rng.uniform(2, 6), 0) + noise, False
    t0 = time.perf_counter()
    antigo = signals.period_candidates(x, 32)
    t1 = time.perf_counter()
    novo = MM.periodo_v31(x, 32)
    t2 = time.perf_counter()

    def certo(c):
        if not esperado:
            return not c
        return bool(c) and any(abs(cc['period'] - per) <= max(1, round(per * .05)) or
                               (cc['period'] % per == 0 and cc['period'] // per <= 3) for cc in c[:1])
    return {'ok': certo(novo), 'ok_antigo': certo(antigo), 'tipo': tipo, 'esperado': esperado, 'periodo': per,
            'det_novo': bool(novo), 'det_antigo': bool(antigo), 's': t2 - t1, 's_antigo': t1 - t0}


CASOS = {'mfo': caso_mfo, 'mre': caso_mre, 'mrc': caso_mrc, 'mcr': caso_mcr}


def resumo(nome, res, dt):
    n = len(res)
    ok = sum(r['ok'] for r in res)
    out = {'programa': nome, 'casos': n, 'acertos': ok, 'taxa': round(ok / n, 4), 'segundos': round(dt, 1),
           's_por_caso_media': round(sum(r['s'] for r in res) / n, 4)}
    chave = {'mfo': 'familia', 'mre': 'termos', 'mrc': 'tam', 'mcr': 'tipo'}[nome]
    grupos = {}
    for r in res:
        g = grupos.setdefault(str(r.get(chave)), [0, 0])
        g[0] += r['ok']; g[1] += 1
    out['por_' + chave] = {k: f'{a}/{b}' for k, (a, b) in sorted(grupos.items())}
    grupos = {}
    for r in res:
        g = grupos.setdefault(str(r.get('ruido', '-')), [0, 0])
        g[0] += r['ok']; g[1] += 1
    out['por_ruido'] = {k: f'{a}/{b}' for k, (a, b) in sorted(grupos.items())}
    if nome == 'mre':
        out['exatos'] = sum(r.get('exato', False) for r in res)
    if nome == 'mcr':
        out['antigo_acertos'] = sum(r['ok_antigo'] for r in res)
        for lado in ('antigo', 'novo'):
            tp = sum(r['esperado'] and r[f'det_{lado}'] for r in res); fp = sum((not r['esperado']) and r[f'det_{lado}'] for r in res)
            fn = sum(r['esperado'] and not r[f'det_{lado}'] for r in res)
            out[f'{lado}_precisao'] = round(tp / max(1, tp + fp), 4); out[f'{lado}_recall'] = round(tp / max(1, tp + fn), 4)
    out['falhas_exemplo'] = [r for r in res if not r['ok']][:8]
    return out


def _init(b):
    global BACKEND
    BACKEND = b


def main():
    qual = sys.argv[1] if len(sys.argv) > 1 else 'todos'
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 10000
    procs = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    backend = sys.argv[4] if len(sys.argv) > 4 else 'numpy'
    nomes = list(CASOS) if qual == 'todos' else [qual]
    saida = AQUI / 'RESULTADOS'
    saida.mkdir(exist_ok=True)
    for nome in nomes:
        t0 = time.time()
        with Pool(procs, initializer=_init, initargs=(backend,)) as p:
            res = p.map(CASOS[nome], range(OFFSET, OFFSET + n), chunksize=50)  # sementes nunca usadas no ajuste (0-299)
        r = resumo(nome, res, time.time() - t0)
        r['backend'] = backend
        (saida / f'estresse_{nome}_{backend}.json').write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
        print(json.dumps({k: v for k, v in r.items() if k != 'falhas_exemplo'}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()

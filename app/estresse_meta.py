# -*- coding: utf-8 -*-
"""10 mil tarefas em sequência para o motor de metacognição (Claude, 11/11/2026).
Simula "muitos modelos de IA": as habilidades se repetem entre modelos (com erros diferentes em cada um) e às vezes aparece uma
habilidade nova. Compara, nas MESMAS tarefas, a metacognição (aprende estratégia + biblioteca) com os motores sozinhos na
configuração padrão. Mede acerto em casos inéditos, tempo, e se o acerto sobe ao longo das tarefas (aprende cada vez mais).
Uso: estresse_meta.py [n=10000]"""
import json
import random
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import estresse_10mil as E  # noqa: E402
import meta  # noqa: E402
import mfo  # noqa: E402
import mre  # noqa: E402
import mrc  # noqa: E402


def gerar_tarefa(rng, i, pool):
    """70 % das tarefas repetem uma das 60 habilidades do pool (outro 'modelo', outros erros); 30 % são inéditas."""
    motor = rng.choice(['mfo', 'mre', 'mrc'])
    if rng.random() < 0.7:
        semente = pool[motor][rng.randrange(len(pool[motor]))]
    else:
        semente = 50_000 + i
    return motor, semente


def dados_e_oraculo(motor, semente, variacao):
    """reaproveita os geradores do estresse_10mil: mesma verdade (semente), exemplos/erros diferentes (variação)."""
    rng = random.Random(semente)
    if motor == 'mfo':
        a = rng.choice([v for v in range(-9, 10) if v] + [0.5, 1.5, 1.8]); b = rng.randint(-30, 30)
        quad = rng.random() < 0.4
        f = (lambda x: a * x * x + b) if quad else (lambda x: a * x + b)
        r2 = random.Random(variacao)
        xs = r2.sample(range(-40, 41), 30)
        ruido = r2.choice([0, 0.05, 0.1, 0.2])
        dados = [(x, f(x) + (r2.choice([-1, 1]) * r2.randint(1, 40) if r2.random() < ruido else 0)) for x in xs]
        novos = [x + 0.5 for x in range(-20, 20)]
        return dados, lambda h: h is not None and mfo.equivalentes(h, f, novos)
    if motor == 'mre':
        k = 7
        chaves = [f'a{j}' for j in range(k)]
        termos = [tuple((c, rng.random() < 0.6) for c in rng.sample(chaves, rng.randint(1, 2))) for _ in range(rng.randint(1, 2))]
        v = lambda at: any(all(at[c] == val for c, val in t) for t in termos)
        r2 = random.Random(variacao)
        ruido = r2.choice([0, 0.05, 0.1])
        dados = []
        for _ in range(70):
            at = {c: r2.random() < 0.5 for c in chaves}
            dados.append((at, (not v(at)) if r2.random() < ruido else v(at)))
        novos = [{c: r2.random() < 0.5 for c in chaves} for _ in range(300)]
        return dados, lambda fn: fn is not None and sum(fn(a) == v(a) for a in novos) / 300 >= 0.98
    ops = list(mrc.OPS_TEXTO)
    seq = tuple(rng.choice(ops) for _ in range(rng.randint(1, 3)))
    r2 = random.Random(variacao)
    ruido = r2.choice([0, 0.1, 0.2])
    ws = list({E._palavra(r2) for _ in range(20)})[:10]
    dados = [(w, mrc.aplicar(seq, w) + ('x' if r2.random() < ruido else '')) for w in ws]
    novos = [E._palavra(r2) for _ in range(30)]
    return dados, lambda p: p is not None and all(mrc.aplicar(p, w) == mrc.aplicar(seq, w) for w in novos)


def avaliar_meta(motor, saida, ok):
    h, rel = saida
    if isinstance(h, tuple) and h and h[0] == 'biblioteca':
        item = h[1]
        if motor == 'mfo':
            return ok(meta._expr_de_json(item['expr']))
        if motor == 'mre':
            return ok(mre.MotorRegras.funcao(mre.Regra('b', tuple(tuple(tuple(l) for l in t) for t in item['termos']), 'sim')))
        return ok(tuple(item['passos']))
    if rel.get('estado') == 'nao_sei':
        return None  # absteve-se: conta à parte (não é acerto nem afirmação errada)
    if h is None or rel.get('estado') in ('rejeitado', 'sem_hipotese'):
        return False
    if motor == 'mfo':
        return ok(h.expressao)
    if motor == 'mre':
        return ok(mre.MotorRegras.funcao(h.regra))
    return ok(h.passos)


def avaliar_sozinho(motor, dados, ok, semente):
    if motor == 'mfo':
        h = mfo.MotorFormulas(semente=semente).descobrir(dados)
        return bool(h) and h.estado != 'rejeitado' and ok(h.expressao)
    if motor == 'mre':
        h = mre.MotorRegras(semente=semente).induzir(dados, min_acerto=0.85)
        return bool(h) and h.estado != 'rejeitado' and ok(mre.MotorRegras.funcao(h.regra))
    h = mrc.MotorReceitas(semente=semente).sintetizar(dados)
    return bool(h) and h.estado != 'rejeitado' and ok(h.passos)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    rng = random.Random(20261111)
    pool = {m: [rng.randrange(1_000_000) for _ in range(20)] for m in ('mfo', 'mre', 'mrc')}
    M = meta.Metacognicao(AQUI / 'RESULTADOS' / 'experiencia_meta_estresse.json')
    M.exp = meta.Metacognicao().exp  # começa do zero
    blocos = []
    acc_m = acc_s = 0
    abst = 0
    t_m = t_s = 0.0
    bloco = [0, 0, 0, 0.0, 0.0]
    for i in range(n):
        motor, semente = gerar_tarefa(rng, i, pool)
        dados, ok = dados_e_oraculo(motor, semente, 900_000 + i)
        t = time.perf_counter()
        sm = avaliar_meta(motor, M.resolver(motor, dados, origem=f'tarefa{i}', semente=i), ok)
        t_m += time.perf_counter() - t; bloco[3] += time.perf_counter() - t
        t = time.perf_counter()
        ss = avaliar_sozinho(motor, dados, ok, i)
        t_s += time.perf_counter() - t; bloco[4] += time.perf_counter() - t
        abst += sm is None
        sm = bool(sm)
        acc_m += sm; acc_s += ss
        bloco[0] += sm; bloco[1] += ss; bloco[2] += 1
        if (i + 1) % 1000 == 0:
            blocos.append({'tarefas': f'{i - 998}-{i + 1}', 'meta': bloco[0], 'sozinho': bloco[1], 's_meta': round(bloco[3], 1),
                           's_sozinho': round(bloco[4], 1)})
            print(json.dumps(blocos[-1]), flush=True)
            bloco = [0, 0, 0, 0.0, 0.0]
            M.salvar()
    r = {'tarefas': n, 'acertos_meta': acc_m, 'meta_disse_nao_sei': abst,
         'meta_acerto_quando_afirma': round(acc_m / max(1, n - abst), 4), 'acertos_sozinho': acc_s, 'segundos_meta': round(t_m, 1), 'segundos_sozinho': round(t_s, 1),
         'por_bloco_de_1000': blocos, 'metacognicao': M.resumo()}
    M.salvar()
    (AQUI / 'RESULTADOS' / 'estresse_meta.json').write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in r.items() if k != 'por_bloco_de_1000'}, ensure_ascii=False, default=str))


if __name__ == '__main__':
    main()

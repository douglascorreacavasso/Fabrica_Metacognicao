# -*- coding: utf-8 -*-
"""MMC-28.1 — Motor de Metacognição (Claude, 11/11/2026). O 4º motor: aprende COMO os outros três devem aprender.

Faz quatro coisas, todas guardadas na experiência (um JSON que pode ser levado para o Nerael depois):
1. escolha de estratégia por aprendizado de máquina (bandido UCB1): cada motor tem variações de método (tolerância, rigor por
   literal, profundidade da busca). Toda tarefa usa a melhor até agora e, de vez em quando, testa outra no MESMO dado. A recompensa
   é o acerto em casos que o motor não usou (holdout), não o acerto no treino;
2. transferência: fórmula, regra ou receita já validada num modelo entra na biblioteca e é testada primeiro no próximo modelo.
   Se explicar os dados, economiza a busca inteira; se não, a busca roda normalmente (a biblioteca nunca vira verdade imposta);
3. autoconhecimento: prevê se a hipótese vai se confirmar (pelo acerto no treino e pela quantidade de dados) e mede o próprio
   erro de previsão (Brier). Quando a confiança é baixa o resultado sai marcado 'nao_sei' em vez de fingir certeza;
4. histórico por modelo e por habilidade, para o relatório e para a próxima rodada.
Nada aqui executa código de fora: só as operações registradas dos três motores."""
from __future__ import annotations

import json
import math
import os
import random
import time
from pathlib import Path

import numpy as np

import mfo
import mre
import mrc
from calibracao_seletiva import (LIMIAR_CONFIANCA, beta_binomial_tail, fingerprint,
    probabilidade, metricas)

BRACOS = {
    'mfo': [{'tol_abs': 0.05, 'max_nos': 7}, {'tol_abs': 0.5, 'max_nos': 7}, {'tol_abs': 0.05, 'max_nos': 5}, {'tol_abs': 1.0, 'max_nos': 5}],
    'mre': [{'custo_literal': 0.6, 'max_termos': 3}, {'custo_literal': 0.35, 'max_termos': 3}, {'custo_literal': 0.9, 'max_termos': 2},
            {'custo_literal': 0.6, 'max_termos': 2}],
    'mrc': [{'max_passos': 4}, {'max_passos': 3}, {'max_passos': 2}],
}


class Metacognicao:
    def __init__(self, caminho=None, explorar=0.15, semente=29, motriz_confianca=None):
        self.caminho = Path(caminho) if caminho else None
        self.explorar = explorar
        self.motriz_confianca = motriz_confianca  # explícito e opcional; R1 é o padrão
        self.rng = random.Random(semente)
        self.exp = {'versao': 'MMC-28.1', 'bracos': {m: [{'config': c, 'n': 0, 'soma': 0.0} for c in cs] for m, cs in BRACOS.items()},
                    'biblioteca': {'mfo': [], 'mre': [], 'mrc': []}, 'previsoes': [], 'historico': [],
                    'contagem': {'tarefas': 0, 'transferencias': 0, 'buscas': 0, 'nao_sei': 0}}
        if self.caminho and self.caminho.exists():
            self.exp = json.loads(self.caminho.read_text(encoding='utf-8'))
        # Migração aditiva: preserva versão/hipóteses/rótulos/counters legados.
        self.exp.setdefault('calibracao_seletiva_v1', [])

    # ------------------------------------------------------------------ persistência
    def salvar(self):
        if not self.caminho:
            return
        tmp = self.caminho.with_suffix('.tmp')
        tmp.write_text(json.dumps(self.exp, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
        os.replace(tmp, self.caminho)

    # ------------------------------------------------------------------ 1. bandido UCB1
    def _escolher(self, motor):
        bs = self.exp['bracos'][motor]
        total = sum(b['n'] for b in bs) + 1
        for i, b in enumerate(bs):
            if b['n'] == 0:
                return i
        return max(range(len(bs)), key=lambda i: bs[i]['soma'] / bs[i]['n'] + math.sqrt(2 * math.log(total) / bs[i]['n']) * 0.3)

    def _premiar(self, motor, i, r):
        b = self.exp['bracos'][motor][i]
        b['n'] += 1
        b['soma'] += float(r)

    # ------------------------------------------------------------------ 3. autoconhecimento
    @staticmethod
    def _confianca(acerto_treino, n):
        if acerto_treino is None:
            return 0.0
        return float(max(0.0, min(1.0, (acerto_treino - 0.5) * 2)) * (1 - math.exp(-n / 15)))

    def _registrar_previsao(self, conf, confirmou):
        self.exp['previsoes'].append([round(conf, 3), int(confirmou)])
        self.exp['previsoes'] = self.exp['previsoes'][-5000:]

    def calibracao(self):
        p = self.exp['previsoes']
        if not p:
            return None
        return {'n': len(p), 'brier': round(float(np.mean([(c - y) ** 2 for c, y in p])), 4),
                'confirmadas': round(float(np.mean([y for _, y in p])), 4)}

    # ------------------------------------------------------------------ execução de um motor com uma config
    @staticmethod
    def _rodar(motor, cfg, dados, semente):
        if motor == 'mfo':
            return mfo.MotorFormulas(tol_abs=cfg['tol_abs'], semente=semente).descobrir(dados, max_nos=cfg['max_nos'])
        if motor == 'mre':
            return mre.MotorRegras(semente=semente).induzir(dados, custo_literal=cfg['custo_literal'], max_termos=cfg['max_termos'],
                                                            min_acerto=0.85)
        return mrc.MotorReceitas(semente=semente).sintetizar(dados, max_passos=cfg['max_passos'])

    @staticmethod
    def _nota(h):
        if not h or h.estado == 'rejeitado' or h.acerto_holdout is None:
            return 0.0
        return float(h.acerto_holdout)

    # ------------------------------------------------------------------ 2. transferência
    def _testar_biblioteca(self, motor, dados):
        melhor = None
        for item in self.exp['biblioteca'][motor][-300:]:
            if motor == 'mfo':
                e = item['expr']
                ex = _expr_de_json(e)
                x = np.array([a for a, _ in dados], float); y = np.array([b for _, b in dados], float)
                acc = float(mfo._bate(ex.avaliar(x), y, 0.05, 1e-6).mean())
            elif motor == 'mre':
                ds = [(a, r) for a, r in dados if r is not None]
                chaves = {l[0] for t in item['termos'] for l in t}
                if not ds or not chaves <= set(ds[0][0]):
                    continue  # regra fala de atributos que estes dados não têm
                f = mre.MotorRegras.funcao(mre.Regra('b', tuple(tuple(tuple(l) for l in t) for t in item['termos']), 'sim'))
                acc = sum(f(a) == r for a, r in ds) / len(ds)
                base = max(sum(r for _, r in ds), sum(not r for _, r in ds)) / len(ds)
                if acc < base + 0.05:
                    continue  # não é melhor que chutar sempre a resposta mais comum
            else:
                acc = sum(mrc.aplicar(item['passos'], a) == b for a, b in dados) / max(1, len(dados))
            if acc >= 0.9 and (melhor is None or acc > melhor[1]):
                melhor = (item, acc)
        return melhor

    def _guardar(self, motor, h, origem):
        if motor == 'mfo':
            item = {'expr': _expr_para_json(h.expressao), 'texto': h.texto}
            chave = h.texto
        elif motor == 'mre':
            item = {'termos': [list(map(list, t)) for t in h.regra.termos], 'texto': h.regra.texto()}
            chave = item['texto']
        else:
            item = {'passos': list(h.passos), 'texto': ' -> '.join(h.passos)}
            chave = item['texto']
        bib = self.exp['biblioteca'][motor]
        for b in bib:
            if b['texto'] == chave:
                b['usos'] = b.get('usos', 1) + 1
                b.setdefault('origens', []).append(origem)
                b['origens'] = b['origens'][-20:]
                return
        item.update({'usos': 1, 'origens': [origem]})
        bib.append(item)

    # ------------------------------------------------------------------ fluxo principal
    def resolver(self, motor, dados, origem='', semente=0):
        """devolve (hipótese, relatório). dados: pares (x,y) | (atributos, bool) | (entrada, saída)."""
        if motor not in BRACOS:
            raise ValueError('Motor desconhecido')
        t0 = time.perf_counter()
        self.exp['contagem']['tarefas'] += 1
        rel = {'motor': motor, 'origem': origem}
        grupos = {}
        for a, b in dados:
            if b is None:
                continue
            k = json.dumps(a, sort_keys=True, allow_nan=False)
            grupos.setdefault(k, {})[json.dumps(b, sort_keys=True, allow_nan=False)] = (a,b)
        conflitos = sum(len(v)>1 for v in grupos.values())
        unicos = [next(iter(v.values())) for v in grupos.values() if len(v)==1]
        unicos.sort(key=lambda p: json.dumps(p,sort_keys=True,allow_nan=False,ensure_ascii=False))
        origem_id,dados_id = fingerprint(motor,origem,unicos)
        random.Random(semente).shuffle(unicos)
        n = len(unicos)
        rel.update({'entradas_distintas': n, 'entradas_conflitantes': conflitos})
        def concluir(h, estado, **extras):
            if estado == 'nao_sei':
                self.exp['contagem']['nao_sei'] += 1
                if 'confirmou_prova' not in extras:
                    j=self.exp['calibracao_seletiva_v1']
                    j.append(dict(motor=motor,origem_id=origem_id,dados_id=dados_id,
                        bruto=0.0,p=0.0,confirmou=None,aceitou=False,preaceitou=False,metodo='sem_prova'))
                    self.exp['calibracao_seletiva_v1']=j[-5000:]
            rel.update(estado=estado, s=round(time.perf_counter()-t0,4), **extras)
            self.exp['historico'].append(rel)
            self.exp['historico'] = self.exp['historico'][-5000:]
            return h, rel
        if n < 5:
            return concluir(None,'nao_sei', motivo='diversidade insuficiente')
        # Seleção e prova são disjuntas por entrada. O motor possui ainda sua validação interna.
        if n < 12:
            return concluir(None,'nao_sei', motivo='amostra insuficiente para prova externa')
        q = max(3,n//5)
        treino, selecao, prova = unicos[2*q:], unicos[q:2*q], unicos[:q]
        def nota(item, dados):
            if motor == 'mfo':
                e = _expr_de_json(item['expr'])
                return float(mfo._bate(e.avaliar([a for a,b in dados]), [b for a,b in dados], .05, 1e-6).mean())
            if motor == 'mre':
                f = mre.MotorRegras.funcao(mre.Regra('b',tuple(tuple(tuple(l) for l in t) for t in item['termos']),'sim'))
                return sum(f(a)==b for a,b in dados)/len(dados)
            return sum(mrc.aplicar(item['passos'],a)==b for a,b in dados)/len(dados)
        def serial(h):
            if motor=='mfo': return {'expr':_expr_para_json(h.expressao),'texto':h.texto}
            if motor=='mre': return {'termos':h.regra.termos,'texto':h.regra.texto()}
            return {'passos':h.passos,'texto':' -> '.join(h.passos)}
        i = self._escolher(motor)
        ids = {0,i}
        if self.rng.random()<self.explorar: ids.add(self.rng.randrange(len(self.exp['bracos'][motor])))
        candidatos = []
        # Biblioteca legada é reavaliada no mesmo conjunto de seleção, nunca na prova.
        for item in self.exp['biblioteca'][motor][-300:]:
            try: candidatos.append((nota(item,selecao),None,item,None))
            except (ValueError,TypeError,KeyError,OverflowError): continue
        self.exp['contagem']['buscas'] += 1
        for j in sorted(ids):
            h = self._rodar(motor,self.exp['bracos'][motor][j]['config'],treino,semente)
            if h and h.estado!='rejeitado':
                item = serial(h); v=nota(item,selecao); candidatos.append((v,j,item,h))
            else: v=0.
            self._premiar(motor,j,v)
        if not candidatos:
            return concluir(None,'nao_sei',via='busca',motivo='nenhum candidato')
        v,j,item,h = max(candidatos,key=lambda x:x[0])
        bruto = beta_binomial_tail(round(v*len(selecao)),len(selecao),len(prova))
        journal = self.exp['calibracao_seletiva_v1']
        conf,n_cal,metodo = probabilidade(journal,motor,origem_id,dados_id,bruto)
        # Selection-only gate frozen BEFORE any proof labels are examined.
        preaceita = conf >= LIMIAR_CONFIANCA and v >= .9 and not conflitos
        if motor=='mre':
            preaceita = preaceita and all(len({r for _,r in ds}) == 2 for ds in (treino,selecao))
        motriz_rel = None
        if self.motriz_confianca is not None:
            permitido,motriz_rel=self.motriz_confianca.avaliar(journal,motor,origem_id,dados_id,bruto)
            preaceita=bool(preaceita and permitido)
        try:
            acc = nota(item,prova)
        except (ValueError,TypeError,KeyError,OverflowError):
            return concluir(None,'nao_sei',motivo='candidato_inaplicavel_na_prova')
        confirma = acc >= .9 and v >= .9 and not conflitos
        if motor=='mre':
            confirma = confirma and all(len({r for _,r in ds}) == 2 for ds in (treino,selecao,prova))
        aceita = bool(preaceita and confirma)
        self._registrar_previsao(conf,confirma)
        journal.append(dict(motor=motor,origem_id=origem_id,dados_id=dados_id,
            bruto=bruto,p=conf,confirmou=int(confirma),aceitou=aceita,
            preaceitou=bool(preaceita),n_cal=n_cal,metodo=metodo))
        self.exp['calibracao_seletiva_v1'] = journal[-5000:]
        extra=dict(via='biblioteca' if j is None else 'busca',nota_holdout=acc,
            acerto_selecao=v,confianca=round(conf,3),n_prova=len(prova),
            confianca_bruta=round(bruto,3),metodo_calibracao=metodo,
            grupos_calibracao=n_cal,preaceitou=bool(preaceita),confirmou_prova=bool(confirma),
            limiar_confianca=LIMIAR_CONFIANCA)
        if motriz_rel is not None: extra['motriz_confianca']=motriz_rel
        if not aceita:
            motivo = 'confianca/qualidade_pre_prova_insuficiente' if not preaceita else 'prova_externa_nao_confirmou'
            return concluir(None,'nao_sei',motivo=motivo,**extra)
        if h:
            h.estado='validado_holdout'
            h.acerto_holdout=acc
            self._guardar(motor,h,origem)
            return concluir(h,'validado_holdout',**extra)
        self._guardar_uso(motor,item,origem)
        self.exp['contagem']['transferencias'] += 1
        return concluir(('biblioteca',item,acc),'validado_holdout',**extra)

    def _guardar_uso(self, motor, item, origem):
        item['usos'] = item.get('usos', 1) + 1
        item.setdefault('origens', []).append(origem)
        item['origens'] = item['origens'][-20:]

    def resumo(self):
        return {'contagem': self.exp['contagem'], 'calibracao': self.calibracao(),
                'calibracao_seletiva': metricas(self.exp['calibracao_seletiva_v1']),
                'melhor_estrategia': {m: max(bs, key=lambda b: b['soma'] / max(1, b['n']))['config'] for m, bs in self.exp['bracos'].items()},
                'bracos': {m: [{'config': b['config'], 'n': b['n'], 'media': round(b['soma'] / max(1, b['n']), 4)} for b in bs]
                           for m, bs in self.exp['bracos'].items()},
                'biblioteca': {m: len(v) for m, v in self.exp['biblioteca'].items()}}


def _expr_para_json(e):
    return {'op': e.op, 'val': e.val, 'args': [_expr_para_json(a) for a in e.args]}


def _expr_de_json(d):
    return mfo.Expr(d['op'], tuple(_expr_de_json(a) for a in d['args']), d['val'])

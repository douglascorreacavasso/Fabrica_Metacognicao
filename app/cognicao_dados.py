"""Hipóteses observacionais e feedback explícito de métodos, sem promoção semântica automática."""
import json, math, time
from pathlib import Path
from collections import Counter
METHODS={
 'texto':('frequencia_lexical','cobertura_textual'),
 'imagem':('perfil_rgb','contraste_visual'),
 'audio':('nivel_sinal','cobertura_temporal'),
 'video':('amostragem_temporal','variacao_visual'),
 'grafo':('integridade_referencial','inventario_topologico'),
 'sqlite':('inventario_esquema',),
 'desconhecido':('solicitar_adaptador',)}

def hypotheses(r):
    o=r['observacoes']; k=r['modalidade']; out=[]
    def add(method,desc,evidence,status='observado'):
        out.append({'metodo':method,'proposicao':desc,'evidencia':evidence,'estado':status,'fonte_sha256':r['sha256'],'limite':'Escopo da fonte/amostra; sem inferir causalidade ou verdade geral.'})
    if r['estado']!='observado':
        add('solicitar_adaptador','Extração incompleta; revisar formato ou dependência.',o,'diagnostico');return out
    if k=='texto':
        if o.get('frequencias'):add('frequencia_lexical','Termos mais frequentes na amostra.',{'frequencias':o['frequencias'][:5]})
        if 'palavras_amostra' in o:add('cobertura_textual','Cobertura lexical da amostra.',{'palavras':o['palavras_amostra'],'vocabulario':o['vocabulario_amostra'],'truncado':o['truncado']})
    if k=='imagem':
        add('perfil_rgb','Média cromática da amostra.',{'rgb':o['media_rgb']});add('contraste_visual','Dispersão dos canais de cor.',{'desvio':o['contraste_amostra']})
    if k=='audio':
        add('nivel_sinal','Amplitude medida na janela.',{'rms':o['rms'],'pico':o['pico']});add('cobertura_temporal','Fração temporal examinada.',{'amostra_s':o['amostra_s'],'duracao_s':o['duracao_s']})
    if k=='video':
        add('amostragem_temporal','Quadros decodificados.',{'amostras':len(o['amostras']),'frames_reportados':o['frames_reportados']})
        a=[x['rgb_medio'] for x in o['amostras']];d=[sum(abs(x-y) for x,y in zip(u,v))/3 for u,v in zip(a,a[1:])];
        if d:add('variacao_visual','Variação cromática entre quadros amostrados, não é detecção de cenas.',{'diferenca_media':sum(d)/len(d)})
    if k=='grafo':
        add('integridade_referencial','Verificação estrutural de identificadores e relações.',{key:o[key] for key in ('ids_duplicados','arestas_orfas','arestas_invalidas') if key in o});add('inventario_topologico','Inventário de nós e arestas.',{key:o[key] for key in ('nos','arestas','componentes_fracas','isolados') if key in o})
    if k=='sqlite':add('inventario_esquema','Tabelas identificadas no esquema.',{'tabelas':o['tabelas']})
    return out

def setup(db):
    db.execute('CREATE TABLE IF NOT EXISTS feedback_metodos(id INTEGER PRIMARY KEY, modalidade TEXT NOT NULL, metodo TEXT NOT NULL, util INTEGER NOT NULL CHECK(util IN (0,1)), nota TEXT NOT NULL, instante REAL NOT NULL)')
def feedback(db,modalidade,metodo,util,nota=''):
    if metodo not in METHODS.get(modalidade,()) or type(util) is not bool:raise ValueError('Feedback inválido')
    with db:db.execute('INSERT INTO feedback_metodos(modalidade,metodo,util,nota,instante) VALUES (?,?,?,?,?)',(modalidade,metodo,int(util),str(nota)[:1000],time.time()))
def recommend(db,modalidade):
    options=[]
    for m in METHODS.get(modalidade,('solicitar_adaptador',)):
        n,s=db.execute('SELECT COUNT(*),COALESCE(SUM(util),0) FROM feedback_metodos WHERE modalidade=? AND metodo=?',(modalidade,m)).fetchone();options.append({'metodo':m,'feedbacks':n,'utilidades_positivas':s,'estimativa_utilidade':(s+1)/(n+2)})
    return sorted(options,key=lambda x:-x['estimativa_utilidade'])

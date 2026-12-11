"""Cenários didáticos executados pelo motor real em uma memória descartável."""
from pathlib import Path
import json, tempfile, sqlite3, wave, math, struct
from fabrica import run, digest, Memory
from cognicao31 import retrieve

SCENARIOS = {
 'texto': ('01 · Texto e memória', 'Imagine que uma IA recebeu uma anotação sobre energia solar. Vamos registrar e recuperar o trecho.', 'Deve identificar texto e recuperar a palavra energia.', 'energia'),
 'duplicatas': ('02 · Informações repetidas', 'A IA recebeu duas cópias do mesmo texto. Duas cópias não são duas fontes independentes.', '2 fontes, 1 conteúdo único e alerta de duplicidade.', ''),
 'imagem': ('03 · Imagem', 'Uma câmera forneceu uma imagem vermelha de 80 por 60 pixels. A fábrica analisa suas propriedades, não seu significado.', 'Imagem observada, largura 80 e altura 60.', ''),
 'audio': ('04 · Áudio', 'Um sensor gravou um sinal de um segundo. Vamos identificar duração, canais e frequência.', 'Áudio mono, 8.000 Hz, duração 1 segundo.', ''),
 'video': ('05 · Vídeo', 'Um vídeo fictício de dez quadros muda de intensidade. A fábrica amostra quadros sem interpretar ações.', 'Vídeo observado, com amostras de quadros.', ''),
 'grafo': ('06 · Grafo de memória', 'Um conhecimento aponta para outro que não existe. A fábrica deve encontrar a relação quebrada.', '2 nós, 1 aresta órfã e alerta de integridade.', ''),
 'sqlite': ('07 · Banco de memória', 'Uma IA mantém sua memória em SQLite. A fábrica inspeciona uma cópia de laboratório em leitura.', '2 nós, 2 arestas, 1 aresta órfã; arquivo intacto.', ''),
 'falha': ('08 · Fonte danificada', 'Um arquivo parece uma imagem PNG, mas está corrompido. O programa deve reconhecer que não consegue extrair dados.', 'Falha de extração, diagnóstico e nenhuma evidência inventada.', ''),
 'misto': ('09 · Lote multimodal', 'Uma IA recebe uma anotação, uma imagem, um áudio, um vídeo e um grafo. Vamos analisar o conjunto e comparar métodos.', '5 fontes, 5 modalidades, alerta de grafo e receitas por modalidade.', 'energia'),
}

def generate(key, folder):
    if key not in SCENARIOS: raise ValueError('Cenário desconhecido')
    p=Path(folder); p.mkdir(parents=True,exist_ok=True)
    files=[]
    def text(name='anotacao.txt'):
        f=p/name; f.write_text('Energia solar transforma luz em eletricidade.\nA memória registra a fonte desta observação.\n',encoding='utf-8'); files.append(f)
    def image():
        from PIL import Image
        f=p/'camera.png'; Image.new('RGB',(80,60),(240,20,20)).save(f); files.append(f)
    def audio():
        f=p/'sinal.wav'
        with wave.open(str(f),'wb') as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000)
            w.writeframes(b''.join(struct.pack('<h',int(5000*math.sin(2*math.pi*440*i/8000))) for i in range(8000)))
        files.append(f)
    def video():
        import cv2, numpy as np
        f=p/'quadros.avi'; w=cv2.VideoWriter(str(f),cv2.VideoWriter_fourcc(*'MJPG'),5,(64,64))
        try:
            if not w.isOpened(): raise RuntimeError('Codec MJPG indisponível; cenário de vídeo não executado.')
            for i in range(10): w.write(np.full((64,64,3),i*20,dtype=np.uint8))
        finally: w.release()
        files.append(f)
    def graph():
        f=p/'memoria.json'; f.write_text(json.dumps({'nodes':['energia','sol'],'edges':[{'source':'energia','target':'ausente'}]}),encoding='utf-8');files.append(f)
    if key in ('texto','duplicatas','misto'): text()
    if key=='duplicatas': text('copia.txt')
    if key in ('imagem','misto'): image()
    if key in ('audio','misto'): audio()
    if key in ('video','misto'): video()
    if key in ('grafo','misto'): graph()
    if key=='sqlite':
        f=p/'origem.sqlite'; c=sqlite3.connect(f)
        try:
            c.executescript('CREATE TABLE nodes(id PRIMARY KEY); CREATE TABLE edges(source,target); INSERT INTO nodes VALUES (1),(2); INSERT INTO edges VALUES (1,2),(2,3);');c.commit()
        finally:c.close()
        files.append(f)
    if key=='falha':
        f=p/'danificada.png';f.write_bytes(b'\x89PNG\r\n\x1a\ninvalid');files.append(f)
    return files

def execute(key,files,db):
    """Verificações explícitas: nunca grava resultados da aula na memória pessoal."""
    files=[Path(f) for f in files]; before={str(f):digest(f) for f in files}
    result=run(files,db); after={str(f):digest(f) for f in files}
    search=[]; q=SCENARIOS[key][3]
    if q:
        m=Memory(db)
        try: search=retrieve(m.db,q)
        finally:m.close()
    checks=[]
    def add(name,ok,actual):checks.append({'teste':name,'aprovado':bool(ok),'observado':actual})
    rows=result['observacoes']; kinds=result['modalidades']; profiles={r['modalidade']:r['observacoes'] for r in rows}
    add('Arquivos de origem intactos',before==after,before==after)
    expected=5 if key=='misto' else 2 if key=='duplicatas' else 1
    add('Quantidade de fontes',result['fontes']==expected,result['fontes'])
    add('Estado de extração',result['estados']==({'falha_extracao':1} if key=='falha' else {'observado':expected}),result['estados'])
    if key in ('texto','duplicatas','misto'):
        add('Identificação de texto','texto' in kinds,kinds)
    if key=='duplicatas':add('Deduplicação e alerta',result['conteudos_unicos']==1 and any('deduplicar' in x['acao'] for x in result['diagnosticos']),{'unicos':result['conteudos_unicos'],'alertas':result['diagnosticos']})
    if key in ('imagem','misto'):
        d=profiles.get('imagem',{});add('Dimensões da imagem',(d.get('largura'),d.get('altura'))==(80,60),d)
    if key in ('audio','misto'):
        d=profiles.get('audio',{});add('Sinal de áudio',d.get('duracao_s')==1 and d.get('canais')==1 and d.get('frequencia_hz')==8000,d)
    if key in ('video','misto'):
        d=profiles.get('video',{});add('Quadros de vídeo',d.get('frames_reportados')==10 and bool(d.get('amostras')),d)
    if key in ('grafo','sqlite','misto'):
        d=profiles.get('grafo',{});add('Relação órfã',d.get('nos')==2 and d.get('arestas_orfas')==1 and d.get('arestas')==(2 if key=='sqlite' else 1),d)
        add('Alerta de integridade',any('referencial' in x['acao'] for x in result['diagnosticos']),result['diagnosticos'])
    if key=='falha':add('Sem evidência inventada',result['metacognicao_v31']['evidencias_indexadas_no_lote']==0 and bool(result['diagnosticos']),result['diagnosticos'])
    if key=='misto':add('Cinco modalidades e planos',set(kinds)=={'texto','imagem','audio','video','grafo'} and set(result['metacognicao_v31']['receitas_sintetizadas'])==set(kinds),kinds)
    if q:add('Recuperação na memória',any(q in r['texto'].casefold() for r in search),search)
    return {'cenario':key,'titulo':SCENARIOS[key][0],'esperado':SCENARIOS[key][2],'aprovado':all(c['aprovado'] for c in checks),'verificacoes':checks,'busca':search,'relatorio_motor':result,'memoria':'laboratório isolado; não é a memória pessoal'}

def self_test_all():
    out={}
    for key in SCENARIOS:
        with tempfile.TemporaryDirectory(prefix='mmc-aula-') as t:
            p=Path(t);out[key]=execute(key,generate(key,p/'fontes'),p/'teste.sqlite')
    return out

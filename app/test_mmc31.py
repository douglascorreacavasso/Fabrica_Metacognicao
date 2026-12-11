import unittest, sqlite3, tempfile, json
from contextlib import closing
from pathlib import Path
import cognicao31 as c, fabrica, evolucao as e
class MMC31(unittest.TestCase):
    def test_index_reopen(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);f=p/'a.txt';f.write_text('Memória cognitiva\nOutra linha',encoding='utf-8');db=p/'db.sqlite';r=fabrica.run([f],db);self.assertEqual(r['metacognicao_v31']['evidencias_indexadas_no_lote'],2);fabrica.run([f],db);m=fabrica.Memory(db)
            try:
                hits=c.retrieve(m.db,'MEMÓRIA');self.assertEqual(len(hits),1);self.assertEqual(hits[0]['localizador'],'linha_amostra:1');self.assertEqual(hits[0]['fonte'],fabrica.digest(f));self.assertEqual(len(c.export(m.db)['evidencias']),2)
            finally:m.close()
    def test_source_links(self):
        with closing(sqlite3.connect(':memory:')) as db:
            c.setup(db);c.record(db,'a'*64,'imagem','regiao:1','rótulo de imagem','obj:1');c.record(db,'b'*64,'audio','0s-1s','rótulo de áudio','obj:1');self.assertEqual(len(c.links(db,'obj:1')['evidencias']),2);self.assertEqual(c.links(db,'obj:2')['evidencias'],[])
    def test_injection_is_data(self):
        with closing(sqlite3.connect(':memory:')) as db:
            c.setup(db);c.record(db,'a'*64,'texto','linha','DROP TABLE mmc31_evidence;');self.assertEqual(len(c.retrieve(db,'DROP TABLE')),1);self.assertEqual(db.execute('SELECT COUNT(*) FROM mmc31_evidence').fetchone()[0],1)
    def test_causal_bounds(self):
        a=c.causal_graph(['x','y','z'],[('x','z')],'x','y');self.assertFalse(a['caminho_dirigido']);self.assertIsNone(a['efeito_estimado']);self.assertRaises(ValueError,c.causal_graph,['x','y'],[('x','y'),('y','x')],'x','y')
    def test_planning(self):
        for goal in ('perfil','revisao','candidato'):
            for limited in (True,False):
                p=c.plan(goal,limited);self.assertTrue(e.validate(p['passos'],goal)[0]);self.assertEqual('extrair_limitado' in p['passos'],limited)
        self.assertEqual(c.plan(budget=1)['estado'],'limite')
    def test_typed_edges(self):
        a=fabrica.graph_profile({'nodes':[1,2],'edges':[{'source':True,'target':2},{'source':'1','target':2}]});self.assertEqual(a['arestas_invalidas'],2);self.assertEqual(a['isolados'],2)
    def test_pagination(self):
        with closing(sqlite3.connect(':memory:')) as db:
            c.setup(db);keys=[c.record(db,'a'*64,'texto',str(i),f't{i}') for i in range(7)];allids=[];after=''
            while after is not None:
                page=c.export(db,3,after);allids.extend(x['id'] for x in page['evidencias']);after=page['proximo']
            self.assertEqual(allids,sorted(keys))
    def test_multimodal_index(self):
        from PIL import Image
        import wave,struct
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);a=p/'a.png';Image.new('RGB',(8,8),'red').save(a);b=p/'b.wav'
            with wave.open(str(b),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes(struct.pack('<100h',*range(100)))
            g=p/'g.json';g.write_text(json.dumps({'nodes':['a','b'],'edges':[{'source':'a','target':'b'}]}));r=fabrica.run([a,b,g],p/'mem.sqlite');self.assertEqual(r['metacognicao_v31']['evidencias_indexadas_no_lote'],3);self.assertEqual(r['metacognicao_v31']['conhecimentos_promovidos'],[])
if __name__=='__main__':unittest.main()

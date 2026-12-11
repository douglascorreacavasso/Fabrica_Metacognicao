from contextlib import closing
import unittest, tempfile, json, sqlite3
from pathlib import Path
import fabrica, evolucao as e
class Evolution(unittest.TestCase):
    def test_batch_order(self):
        rows=[{'sha256':'a','modalidade':'texto','estado':'observado','observacoes':{}},{'sha256':'b','modalidade':'texto','estado':'falha_extracao','observacoes':{}}]
        with closing(sqlite3.connect(':memory:')) as db, db:
            e.setup(db);a=e.process(db,rows);b=e.process(db,rows[::-1]);self.assertEqual(a['receitas'],b['receitas']);self.assertIn('extrair_limitado',a['receitas']['texto']['escolhida']['passos']);self.assertEqual(e.export(db)['falhas'][0]['ocorrencias'],2)
    def test_persistent_migration(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);db=p/'old.sqlite';f=p/'x.txt';f.write_text('texto de teste',encoding='utf-8')
            with closing(sqlite3.connect(db)) as c, c:c.execute('CREATE TABLE fontes(id TEXT PRIMARY KEY, perfil TEXT NOT NULL)')
            r=fabrica.run([f],db);self.assertIn('metacognicao_v30',r);self.assertTrue(r['metacognicao_v30']['receitas']);m=fabrica.Memory(db)
            with m.db:e.assertion(m.db,'x','p','v',0,10,'origem')
            m.close();m=fabrica.Memory(db);x=m.export();self.assertEqual(len(x['evolucao']['episodios']),1);self.assertEqual(x['evolucao']['afirmacoes'][0]['valor'],'v');self.assertEqual(e.at(m.db,'x','p',10)['estado'],'desconhecido');m.close()
    def test_graph_types(self):
        for nodes in ([1,'1'],[{'id':None}],[True],[' ']):
            with self.assertRaises(ValueError):fabrica.graph_profile({'nodes':nodes,'edges':[]})
    def test_recipe_constraint(self):
        for flag in (True,False):
            x=e.choose_recipe(flag);self.assertEqual(len(x['variacoes']),6);self.assertTrue(e.validate(x['escolhida']['passos'])[0]);self.assertEqual('extrair_limitado' in x['escolhida']['passos'],flag)
    def test_no_truth_promotion(self):
        with closing(sqlite3.connect(':memory:')) as db, db:
            e.setup(db);e.assertion(db,'s','p','a',0,None,'f1');e.assertion(db,'s','p','b',1,None,'f2');self.assertEqual(e.at(db,'s','p',1)['estado'],'conflito');self.assertEqual(e.at(db,'s','p',0)['estado'],'candidato')
if __name__=='__main__':unittest.main()

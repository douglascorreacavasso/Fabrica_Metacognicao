from contextlib import closing
import json, tempfile, unittest, sqlite3, wave
from pathlib import Path
import numpy as np
from PIL import Image
import cv2
import fabrica, meta, mfo, mre
class Integration(unittest.TestCase):
    def test_multimodal(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); (p/'texto.txt').write_text('memória dados memória',encoding='utf-8');Image.new('RGB',(80,60),(255,0,0)).save(p/'foto.png')
            with wave.open(str(p/'audio.wav'),'wb') as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes((np.sin(np.arange(8000)*.2)*1000).astype('<i2').tobytes())
            writer=cv2.VideoWriter(str(p/'video.avi'),cv2.VideoWriter_fourcc(*'MJPG'),5,(64,64));self.assertTrue(writer.isOpened())
            for i in range(10):writer.write(np.full((64,64,3),i*20,dtype=np.uint8))
            writer.release();(p/'grafo.json').write_text(json.dumps({'nodes':['a','b'],'edges':[{'source':'a','target':'x'}]}));
            db=p/'origem.db'
            with closing(sqlite3.connect(db)) as c, c:c.executescript('CREATE TABLE nodes(id PRIMARY KEY); CREATE TABLE edges(source,target); INSERT INTO nodes VALUES (1),(2); INSERT INTO edges VALUES (1,2),(2,3);')
            before=fabrica.digest(db); result=fabrica.run([p],p/'mem.sqlite');self.assertEqual(result['estados'],{'observado':6});self.assertEqual(result['modalidades'],{'texto':1,'imagem':1,'audio':1,'video':1,'grafo':2});self.assertEqual(fabrica.digest(db),before);self.assertEqual(len(result['diagnosticos']),2)
            m=fabrica.Memory(p/'mem.sqlite');self.assertEqual(len(m.export()['observacoes']),6);m.close()
    def test_damaged(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'x.png';p.write_bytes(b'\x89PNG\r\n\x1a\ninvalid');self.assertEqual(fabrica.analyze(p)['estado'],'falha_extracao')
    def test_independent_promotion(self):
        m=meta.Metacognicao();h,r=m.resolver('mfo',[(x,3*x+2) for x in range(30)]);self.assertEqual(r['estado'],'validado_holdout');self.assertEqual(r['n_prova'],6);self.assertEqual(len(m.exp['biblioteca']['mfo']),1)
    def test_conflicting(self):
        m=meta.Metacognicao();h,r=m.resolver('mfo',[(x,2*x) for x in range(30)]+[(2,500)]);self.assertNotEqual(r['estado'],'validado_holdout');self.assertEqual(r['entradas_conflitantes'],1)
    def test_library_no_shortcut(self):
        m=meta.Metacognicao();m.exp['biblioteca']['mfo']=[{'expr':meta._expr_para_json(mfo.C(2)),'texto':'2'}];h,r=m.resolver('mfo',[(x,2) for x in range(3)]*10);self.assertIsNone(h);self.assertEqual(r['estado'],'nao_sei')
    def test_no_trivial_rule(self):
        h=mre.MotorRegras().induzir([({'x':bool(i%2)},False) for i in range(30)]);self.assertNotEqual(h.estado,'validado_holdout')
    def test_feedback_persistent(self):
        import cognicao_dados as cog
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'mem.sqlite';m=fabrica.Memory(p)
            m.feedback('texto','cobertura_textual',True);m.feedback('texto','frequencia_lexical',False);m.close()
            m=fabrica.Memory(p);self.assertEqual(cog.recommend(m.db,'texto')[0]['metodo'],'cobertura_textual');self.assertEqual(len(m.export()['feedback_metodos']),2);m.close()
    def test_unsupported(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.bin';p.write_bytes(b'\x00\x01\x02\x03');self.assertEqual(fabrica.analyze(p)['estado'],'nao_suportado')
if __name__=='__main__':unittest.main()

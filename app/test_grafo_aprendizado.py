import json, tempfile, unittest
from pathlib import Path
from fabrica import run, uso_da_memoria


class GrafoTest(unittest.TestCase):
    def test_leituras_ensinam_reabrem_sugerem_e_exportam(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / 'memoria.sqlite'
            fonte = Path(d) / 'segredo.txt'; fonte.write_text('um texto de exemplo', encoding='utf-8')
            r = run([fonte, Path(d) / 'nao_existe.txt'], db)
            e = uso_da_memoria(db).exportar_mnemos()
            self.assertEqual([x['y'] for x in e], [o['estado'] == 'observado' for o in r['observacoes']])
            self.assertIn(True, [x['y'] for x in e]); self.assertIn(False, [x['y'] for x in e])
            self.assertTrue(uso_da_memoria(db).sugerir('fonte')[0]['acertos'])
            self.assertEqual({'project','task','schema_id','x','y','event_id','source'}-set(e[0]), set())
            self.assertNotIn('segredo', json.dumps(e))


if __name__ == '__main__': unittest.main()

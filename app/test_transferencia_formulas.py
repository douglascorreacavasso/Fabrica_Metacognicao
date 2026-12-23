"""Contrato sintético; nenhum CSV privado ou Nerael necessário."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from meta import Metacognicao
from transferencia_formulas import (CHAVE,PIN,preparar_candidato,importar_candidato,
    avaliar_candidato,rascunho_para_revisao,_digest)

def exemplo():
    # Lei sintética congelada, com 13 entradas e três conjuntos disjuntos.
    pontos=list(range(13))
    def y(x):return .1*x**3+2
    def med(a):
        errors=[abs((.1*x**3+2)-y(x)) for x in a]
        return {"distintos":len(a),"acerto":1.0,"mae":sum(errors)/len(errors),"invalidos":0}
    r={"estado":"validada_empiricamente","variaveis":["x"],"dominio_observado":{"x":[0,12]},
       "expressao":"0.1*x**3+2","familia":"cúbica","tolerancias":{"abs":.001,"rel":.001},
       "treino":med(pontos[:7]),"selecao":med(pontos[7:10]),"teste":med(pontos[10:])}
    fresh=[(x+.5,y(x+.5)) for x in range(12)]
    return r,pontos,fresh

class TransferTests(unittest.TestCase):
    def setUp(self):
        self.r,self.x,self.fresh=exemplo()
        self.units={"x":"mm","y":"mm"};self.context={"modelo":"fixture-viga","forca_n":10}
        self.packet=preparar_candidato(self.r,self.x,unidades=self.units,contexto=self.context)
        self.m=Metacognicao();self.bib=copy.deepcopy(self.m.exp["biblioteca"])
        self.id=importar_candidato(self.m,self.packet)
    def evaluate(self,rows=None,units=None,context=None):
        return avaliar_candidato(self.m,self.id,rows if rows is not None else self.fresh,
            unidades=units if units is not None else self.units,contexto=context if context is not None else self.context)
    def assert_abstain(self,r,motivo):
        self.assertEqual(r["estado"],"nao_sei");self.assertEqual(r["motivo"],motivo)
        self.assertFalse(r["promovido"]);self.assertEqual(self.m.exp["biblioteca"],self.bib)

    def test_transfer_positive_real_meta(self):
        r=self.evaluate()
        self.assertEqual(r["estado"],"apta_para_revisao")
        self.assertEqual(r["metricas"]["acerto"],1.0)
        self.assertLess(r["metricas"]["mae"],1e-12)
        self.assertEqual(self.m.exp[CHAVE][self.id]["estado"],"candidata")
        self.assertEqual(self.m.exp["biblioteca"],self.bib)
        self.assertIsNone(self.m._testar_biblioteca("mfo",self.fresh))
        draft=rascunho_para_revisao(self.m,self.id)
        self.assertEqual(draft["estado"],"candidata")
        self.assertFalse(draft["promovido"])
        self.assertEqual(self.m.exp["biblioteca"],self.bib)
    def test_idempotent_import(self):
        self.assertEqual(importar_candidato(self.m,self.packet),self.id)
        self.assertEqual(len(self.m.exp[CHAVE]),1)
    def test_wrong_values(self):
        self.assert_abstain(self.evaluate([(x,2*y) for x,y in self.fresh]),"contraevidencia_local")
        with self.assertRaises(ValueError):rascunho_para_revisao(self.m,self.id)
    def test_units_mismatch(self):
        self.assert_abstain(self.evaluate(units={"x":"cm","y":"mm"}),"unidades_incompativeis")
    def test_context_mismatch(self):
        self.assert_abstain(self.evaluate(context={"modelo":"fixture-viga","forca_n":20}),"contexto_incompativel")
    def test_domain_mismatch(self):
        self.assert_abstain(self.evaluate(self.fresh+[(20.,800.)]),"fora_do_dominio")
    def test_training_reuse(self):
        self.assert_abstain(self.evaluate(self.fresh+[(7.,36.3)]),"entradas_ja_utilizadas")
    def test_repeat_proof(self):
        self.assertEqual(self.evaluate()["estado"],"apta_para_revisao")
        self.assert_abstain(self.evaluate(),"entradas_ja_utilizadas")
    def test_duplicate(self):
        self.assert_abstain(self.evaluate(self.fresh+[self.fresh[0]]),"entradas_duplicadas")
    def test_insufficient(self):
        self.assert_abstain(self.evaluate(self.fresh[:3]),"amostra_insuficiente")
    def test_narrow_coverage(self):
        self.assert_abstain(self.evaluate([(1.1+i*.1,2.) for i in range(6)]),"cobertura_insuficiente")
    def test_nondiscriminant(self):
        self.assert_abstain(self.evaluate([(x,1.) for x,_ in self.fresh]),"tolerancia_sem_poder_discriminante")
    def test_invalid_numeric(self):
        self.assert_abstain(self.evaluate(self.fresh[:-1]+[(11.5,float("nan"))]),"dados_invalidos")
    def test_tampered_digest(self):
        p=copy.deepcopy(self.packet);p["expressao"]="x*x"
        with self.assertRaises(ValueError):importar_candidato(self.m,p)
    def test_untrusted_pin(self):
        p=copy.deepcopy(self.packet);p["origem"]["commit"]="0"*40
        p["id"]=_digest({k:v for k,v in p.items() if k!="id"})
        with self.assertRaises(ValueError):importar_candidato(self.m,p)
    def test_bad_ast(self):
        for expr in ("__import__('os')","x**100","x/y","sin(x)","x*x*x*x"):
            r=dict(self.r,expressao=expr)
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):preparar_candidato(r,self.x,unidades=self.units,contexto=self.context)
    def test_unproven_donor(self):
        with self.assertRaises(ValueError):preparar_candidato(dict(self.r,estado="candidata"),self.x,unidades=self.units,contexto=self.context)
        with self.assertRaises(ValueError):preparar_candidato(dict(self.r,teste={"distintos":2,"acerto":1,"mae":0,"invalidos":0}),self.x,unidades=self.units,contexto=self.context)
    def test_wrong_count(self):
        with self.assertRaises(ValueError):preparar_candidato(self.r,self.x[:5]+self.x[-1:],unidades=self.units,contexto=self.context)
    def test_broad_rel(self):
        with self.assertRaises(ValueError):preparar_candidato(dict(self.r,tolerancias={"abs":1,"rel":.3}),self.x,unidades=self.units,contexto=self.context)
    def test_persistence_and_existing_library(self):
        # Only a temporary QA file. Existing item is deliberately opaque to adapter.
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"memory.json"; m=Metacognicao(path)
            m.exp["biblioteca"]["mfo"].append({"texto":"sentinela","expr":{"op":"x","val":0,"args":[]},"usos":2,"origens":["qa"]})
            before=copy.deepcopy(m.exp["biblioteca"])
            import_id=importar_candidato(m,self.packet)
            self.assertEqual(avaliar_candidato(m,import_id,self.fresh,unidades=self.units,contexto=self.context)["estado"],"apta_para_revisao")
            m.salvar()
            restored=Metacognicao(path)
            self.assertEqual(restored.exp["biblioteca"],before)
            self.assertEqual(restored.exp[CHAVE][import_id]["estado"],"candidata")
            raw=json.dumps(restored.exp[CHAVE][import_id],allow_nan=False)
            self.assertNotIn('"dados":',raw)
            self.assertNotIn('"respostas":',raw)

if __name__=="__main__":unittest.main()

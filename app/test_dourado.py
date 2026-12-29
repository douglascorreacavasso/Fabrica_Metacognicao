# -*- coding: utf-8 -*-
"""Caso dourado (PLANO-MELHORIAS-2026-12-21): congela a saída de fabrica.run() para um texto fixo.
Campos voláteis (datas, tempos, caminhos) e a pasta temporária são ignorados. Avisa se uma mudança alterar a saída sem querer.
Mudou de propósito? Regere: set DOURADO_REGERAR=1 e rode este teste (suba o JSON novo)."""
import hashlib, json, os, sys, tempfile, unittest
from pathlib import Path
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import fabrica  # noqa: E402

ARQ = os.path.join(AQUI, "dourado", "metacognicao_v1.json")
VERSAO_PAYLOAD = 1
TEXTO = "Memória cognitiva\nSe chove então molha.\nOutra linha"
VOLATEIS = {"criado", "criado_em", "data", "tempo", "duracao_ms", "segundos", "caminho", "arquivo", "timestamp",
            "gerado_em", "inicio", "fim", "quando", "db", "banco"}


def _limpa(o, td):
    if isinstance(o, dict):
        return {k: _limpa(v, td) for k, v in o.items() if k not in VOLATEIS}
    if isinstance(o, list):
        return [_limpa(v, td) for v in o]
    if isinstance(o, str):
        return o.replace(td, "<TMP>").replace("\\", "/")
    return o


def _caso():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); f = p / "a.txt"; f.write_bytes(TEXTO.encode("utf-8"))
        r = fabrica.run([f], p / "db.sqlite")
        return hashlib.sha256(json.dumps(_limpa(r, td), ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()


class TestDourado(unittest.TestCase):
    def test_saida_igual_ao_dourado(self):
        atual = {"texto_fixo": _caso()}
        if os.environ.get("DOURADO_REGERAR") == "1" or not os.path.exists(ARQ):
            os.makedirs(os.path.dirname(ARQ), exist_ok=True)
            with open(ARQ, "w", encoding="utf-8", newline="\n") as fh:
                json.dump({"versao_payload": VERSAO_PAYLOAD, "casos": atual}, fh, indent=1, sort_keys=True)
            self.skipTest("dourado (re)gerado")
        with open(ARQ, encoding="utf-8") as fh:
            dourado = json.load(fh)
        self.assertEqual(dourado["versao_payload"], VERSAO_PAYLOAD)
        self.assertEqual(dourado["casos"], atual, "saída de fabrica.run() mudou")


if __name__ == "__main__":
    unittest.main()

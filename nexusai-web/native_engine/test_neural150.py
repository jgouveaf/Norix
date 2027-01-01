import unittest
from unittest.mock import patch
from native_engine.server import neural_ready
from native_engine.neural150 import solve


class NeuralTests(unittest.TestCase):
    def test_boundaries(self):
        for text in ("Inverta a palavra pêssego","Inverta a palavra Exemplo",
                     "Qual o menor entre -12 e 91?", "Qual o maior entre 99 e 33? Explique.",
                     "Não inverta a palavra exemplo", "Qual o menor entre 9 e 10?"):
            self.assertIsNone(solve(text))

    def test_provenance(self):
        with patch("mini_llm_scratch.src.lab150.answer",return_value="falha"):
            self.assertEqual(solve("Qual o menor entre 27 e 35?"),("27","logic"))
        with patch("mini_llm_scratch.src.lab150.answer",return_value="27"):
            self.assertEqual(solve("Qual o menor entre 27 e 35?"),("27","verified"))

    @unittest.skipUnless(neural_ready(),"Treine lab150")
    def test_loaded(self):
        self.assertEqual(solve("Inverta a palavra vidraca")[0],"acardiv")

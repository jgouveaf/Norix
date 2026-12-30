import ast
import unittest
from native_engine.server import percent_ready


@unittest.skipUnless(percent_ready(), "Treine src.lab100 antes dos testes de integração")
class PercentTests(unittest.TestCase):
    def test_values(self):
        from mini_llm_scratch.src.percent100 import reply
        for q, expected in [
            ("Quanto é 17% de 350?", "59,50"),
            ("Aplique 12,5% de desconto em 240", "210,00"),
            ("Aumente 480 em 15%", "552,00"),
            ("De 80 para 108, qual a variação percentual?", "35,00%"),
            ("42 representa quantos por cento de 140?", "30,00%"),
            ("Variação percentual de 125 para 100", "-20,00%"),
            ("1 é quantos por cento de 3?", "≈ **33,33%"),
            ("Quanto é 0,5% de 1?", "0,01"),
            ("Quanto é 0% de 43?", "0,00"),
            ("5 representa quantos por cento de 0?", "zero"),
            ("Aplique 140% de desconto em 18", "negativo"),
        ]:
            with self.subTest(q=q):
                self.assertIn(expected, reply(q) or "")

    def test_context(self):
        from mini_llm_scratch.src.percent100 import reply
        task = "Aplique 12,5% de desconto em 240"
        self.assertIn("192,00", reply("E se for 20%?",task))
        code = reply("Agora em Python",task).split("~~~")[1].removeprefix("python")
        ast.parse(code)
        corrected = reply("Agora em Python", "E com 20%?", [task, "E com 20%?"])
        self.assertIn("calcular(240, 20)", corrected)
        self.assertIsNone(reply("Agora em Python", "oi", [task, "oi"]))
        self.assertIn("calcular(240, 12.5)",code)

    def test_abstain(self):
        from mini_llm_scratch.src.percent100 import reply
        for q in ["quero somar 2 e 7", "Quanto é 30% de 80 mais juros?",
                  "Explique porcentagem", "E com 40%?", "30% de 1.500", "Não aumente 48 em 15%",
                  "40% de 1234567890", "Aumente 14 em 30% e 10%", "15% de 8.5"]:
            self.assertIsNone(reply(q), q)

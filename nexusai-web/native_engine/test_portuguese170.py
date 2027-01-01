import unittest
from unittest.mock import patch
from native_engine.server import generalization_ready
from native_engine.portuguese170 import inspect, reply


class Portuguese170Tests(unittest.TestCase):
    def test_ambiguity(self):
        for text in ["Não quero convidar Bruno pra reunião de quinta",
                     "Se eu perdi o livro no mercado, o que acontece?",
                     "Chame João e Ana para a viagem de sábado",
                     "Esqueci o estojo na escola ou na faculdade",
                     "Não estou ansiosa com a viagem de quarta",
                     "Traduza a frase perdi o telefone no aeroporto"]:
            self.assertIsNone(inspect(text),text)

    def test_bad_time(self):
        with patch("mini_llm_scratch.src.lab170.generate",return_value=["Entendo sua preocupação com a aula de cada vez."]):
            self.assertIsNone(reply("A aula me deixa preocupado"))

    def test_invention(self):
        with patch("mini_llm_scratch.src.lab170.generate",return_value=["Você usou o livro na praia?"]):
            self.assertIsNone(reply("Perdi o telefone na praia"))
            self.assertIsNone(reply("Perdi o livro no aeroporto"))

    @unittest.skipUnless(generalization_ready(),"Treine lab170")
    def test_model(self):
        self.assertIn("telefone",reply("Perdi o telefone na praia"))
        self.assertIn("Lucas",reply("Queria convidar Lucas para a oficina de sexta"))

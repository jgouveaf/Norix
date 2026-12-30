import unittest
from native_engine.server import clock_ready


@unittest.skipUnless(clock_ready(), "Treine src.lab110")
class ClockTests(unittest.TestCase):
    def test_export_matches_torch(self):
        from mini_llm_scratch.src import lab110, clock110
        for split in (0, 1, 2):
            for q, _ in lab110.rows(split, lab110.DATA):
                expected, p = lab110.classify(q)
                actual, score = clock110.classify(q)
                self.assertEqual(expected, actual)
                self.assertAlmostEqual(p, score, places=5)

    def test_cases(self):
        from mini_llm_scratch.src.clock110 import reply
        for text, expected in [
            ("Saí às 23:48 e levei 37 minutos. Que horas cheguei?", "00:25 do dia seguinte"),
            ("Das 22h35 até 01h10, quanto tempo passou?", "2h35"),
            ("Preciso chegar às 8h15 e levo 50 minutos. Que horas devo sair?", "07:25"),
            ("Comecei às 14h20, trabalhei 1h45 e fiz uma pausa de 15 minutos. Que horas terminei?", "16:20"),
            ("Quero chegar às 00:10 e demoro meia hora", "23:40 do dia anterior"),
            ("Trabalhei das 8h às 12h com uma pausa de 20 minutos", "3h40"),
            ("Das 9h às 9h", "mesmo dia"),
            ("Das 11h às 11h15 com pausa de 30 minutos", "maior"),
            ("Noryzi, saio às 16h e levo uma hora e meia", "17:30"),
            ("Quanto tempo entre 7h e 12h", "5h00"),
        ]:
            with self.subTest(text=text):
                self.assertIn(expected, reply(text, []) or "")

    def test_followup(self):
        from mini_llm_scratch.src.clock110 import reply
        history = ["Saí às 23:40 e levei 35 minutos", "Na verdade, levei 50 minutos"]
        self.assertIn("01:00", reply("E se sair às 00:10?", history) or "")
        self.assertIn("00:30", reply(history[1],history[:1]) or "")
        self.assertIn("23:40 + 50 min",reply("Como você chegou nisso?", history) or "")
        self.assertIn("00:45",reply("Com uma pausa de 15 minutos",history) or "")
        self.assertIn("00:30",reply("Sem pausa",history+["Com uma pausa de 15 minutos"]) or "")
        self.assertIsNone(reply("E se levar meia hora?",history+["vamos falar de música"]))

    def test_reject(self):
        from mini_llm_scratch.src.clock110 import reply
        for text in ["Das 24h às 8h","Das 11:72 às 14:00","Saí às 9h e levei 10 minutos ou 20 minutos",
                     "Não saí às 9h e levei 20 minutos","Quando é meu voo?", "Me acorde às 8h",
                     "Quanto é 17% de 350?", "Como assim?", "Saí às 10h e levei -5 minutos"]:
            self.assertIsNone(reply(text,[]),text)

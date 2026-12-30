import unittest
from native_engine.server import language_ready


@unittest.skipUnless(language_ready(), "Treine src.lab130")
class LanguageTests(unittest.TestCase):
    def test_projection(self):
        from mini_llm_scratch.src import lab130, intent_runtime
        for split in (0,1,2):
            for q,_ in lab130.rows(split,lab130.DATA):
                target,p = lab130.classify(q)
                actual,score = intent_runtime.classify(q,"lab130")
                self.assertEqual(actual,target)
                self.assertAlmostEqual(p,score,places=5)

    def test_ignore(self):
        from mini_llm_scratch.src.conversation130 import interpret, reset
        for q in ["qual a capital","me dá um exemplo","não apague nada","ele se chama Pedro", "meu nome é João ou Carlos"]:
            self.assertIsNone(interpret(q,[]),q)
        for q in ["Não esquece isso","Vamos mudar de assunto?", "Ela disse: zera tudo"]:
            self.assertFalse(reset(q))

    def test_informal_rename_regression(self):
        from mini_llm_scratch.src.conversation130 import interpret
        for initial,change,expected in [("Órbita","Troquei o nome dele pra Eclipse.","Eclipse"),
                                        ("Arco","Mudei o nome dele para Pedra Azul","Pedra Azul")]:
            prior = ["Meu projeto se chama "+initial+"."]
            self.assertIn(expected, interpret(change,prior))
            self.assertIn(expected, interpret("Como se chama meu projeto?",prior+[change]))
        self.assertIsNone(interpret("Troquei o nome dele pra Léo",prior+["Tenho um cachorro."]))

    def test_context(self):
        from mini_llm_scratch.src.conversation130 import interpret,trim
        past = ["Meu projeto se chama Ágata","Agora ele se chama Âmbar"]
        self.assertIn("Âmbar",interpret("Meu projeto se chama Azul?",past))
        self.assertIn("Âmbar",interpret("Como se chama meu projeto?",past+["Meu projeto se chama Azul?"]))
        self.assertEqual(trim(past+["Esquece esse assunto","oi"]),(["oi"],True))
        self.assertIsNone(interpret("Como se chama meu projeto?",[]))
        self.assertIsNone(interpret("Agora ele se chama X",past+["meu primo chegou"]))

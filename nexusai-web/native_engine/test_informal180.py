import unittest
from native_engine.server import informal_ready
from native_engine.informal180 import reply
from mini_llm_scratch.src.lab180 import load,examples,reserved


@unittest.skipUnless(informal_ready(),"Treine lab180")
class InformalTests(unittest.TestCase):
    def test_round_trip(self):
        tok,_=load()
        for text in ("Pô, cê tá bem? 🥶", "漢字\n  não", "ôxi, cadê o Wi-Fi?"):
            self.assertEqual(tok.decode(tok.encode(text).ids),text)

    def test_unseen(self):
        self.assertTrue(reserved().isdisjoint(q for q,_ in examples()))

    def test_guard(self):
        for text in ("não convide João", "se eu perder o telefone", "traduza valeu",
                     "esqueci o fone ou a mala", "meu irmão largou o livro", "se eu passei na prova"):
            self.assertIsNone(reply(text,[]))

    def test_before_legacy(self):
        from native_engine.informal180 import expand_time, translation
        self.assertEqual(expand_time("viagem de HJ"),"viagem de hoje")
        self.assertTrue(translation("pfv traduz pra mim tô cansado"))
        self.assertFalse(translation("Entrevista de hoje"))

    def test_model_loaded_once(self):
        self.assertIs(load()[1],load()[1])

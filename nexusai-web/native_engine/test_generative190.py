import unittest
from unittest.mock import patch
from native_engine.server import generative_ready
from native_engine.generative190 import load,parse,reply
from mini_llm_scratch.src.lab190 import pack,tokenizer


class GenerativeTests(unittest.TestCase):
    def test_answer_only_loss(self):
        tok=tokenizer()
        prefix=tok.encode("Pergunta\n").ids
        x,y=pack(tok,[("Pergunta","Uma frase.")])
        self.assertEqual(x[0,:len(prefix)].tolist(),prefix)
        self.assertEqual(y[0,:len(prefix)-1].tolist(),[-100]*(len(prefix)-1))
        self.assertEqual(y[y!=-100].tolist(),tok.encode("Uma frase.").ids+[0])

    def test_scope(self):
        for q in ("Não escreva um conto com lua e sol","Um verso com rio e mar sem usar rio",
                  "Se João chegou antes de Ana, quem chegou depois?",
                  "Um poema sobre a lua, o livro e a noite"):
            self.assertIsNone(parse(q))

    def test_swapped_order(self):
        with patch("native_engine.generative190.generate",return_value="Lia chegou primeiro."):
            self.assertIsNone(reply("Lia chegou depois de Sofia. Quem chegou primeiro?"))

    def test_missing_subject(self):
        with patch("native_engine.generative190.generate",return_value="O céu acordou."):
            self.assertIsNone(reply("Uma história sobre um gato e uma porta"))

    @unittest.skipUnless(generative_ready(),"Treine lab190")
    def test_inference(self):
        net,tok=load()
        self.assertEqual(net.config.vocab_size,tok.get_vocab_size())
        self.assertIs(net,load()[0])
        self.assertFalse(net.training)

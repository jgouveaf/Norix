import unittest
from native_engine.server import personal_ready
from mini_llm_scratch.src.conversation140 import interpret


@unittest.skipUnless(personal_ready(), "Treine src.lab140")
class PersonalTests(unittest.TestCase):
    def test_export(self):
        import torch
        import json
        from mini_llm_scratch.src.lab140 import ROOT, DATA, model, encode, rows
        from mini_llm_scratch.src.intent_runtime import classify
        vocab=json.loads((ROOT/"vocab.json").read_text())
        net=model(len(vocab), DATA)
        net.load_state_dict(torch.load(ROOT/"best.pt",map_location="cpu",weights_only=True))
        for text,_ in rows(2, DATA):
            pred=net(torch.tensor([encode(text,vocab)])).softmax(1)[0]
            label,p=classify(text,"lab140")
            self.assertEqual(label,list(DATA)[int(pred.argmax())])
            self.assertAlmostEqual(p,float(pred.max().detach()),places=5)

    def test_context(self):
        history=["Minha série preferida é Dark.", "Minha série favorita é Arcane?",
                 "Minha prima adora Duna."]
        self.assertIn("Dark",interpret("Qual minha série favorita?",history))
        self.assertIsNone(interpret("Qual minha série favorita?",[]))
        self.assertIsNone(interpret("Traduza isso",history))

    def test_ambiguous(self):
        for prompt in ("Não consegui a vaga", "Minha amiga está exausta",
                       "Traduza estou triste", "Como falar que estou cansado?",
                       "Se eu ganhei a bolsa, como pago?", "Moro em Lisboa?"):
            self.assertIsNone(interpret(prompt,[]),prompt)
        self.assertIn("idioma",interpret("traduz pfvr",[]))

    def test_arithmetic(self):
        self.assertIn("Mediana = 3,5",interpret("Mediana de -2, 3, 4, 22",[]))
        self.assertIn("125",interpret("Sequência 1, 5, 25",[]))
        self.assertIsNone(interpret("Sequência 1, 2, 5, 19",[]))
        self.assertIsNone(interpret("Divida 10 moedas entre 0 amigos. Quantas pra cada?",[]))

import unittest
from native_engine.review099 import review


class ReviewTests(unittest.TestCase):
    def report(self,source):
        return review("Revise o programa\n~~~python\n"+source+"\n~~~")

    def test_multiple(self):
        result = self.report("def test(:\n~~~\n~~~py\ndef contar(a,b): return a+b\ncontar(1)")
        self.assertIn("Erro de sintaxe",result)
        self.assertIn("Bloco 2",result)
        self.assertIn("faltam argumentos b",result)

    def test_dead_duplicate(self):
        result = self.report("def f():\n    return 2\n    print(1)\ndef f(): pass")
        self.assertIn("inalcançável",result)
        self.assertIn("substitui",result)

    def test_args(self):
        result = self.report("def f(x,*,z): return x\nf(1,2,x=5,y=3)")
        for problem in ("faltam argumentos z","em excesso","inesperados y","duas vezes"):
            self.assertIn(problem,result)

    def test_legal(self):
        result = self.report("def f(a,/,b=2,*args,c=4,**kw): return a\nf(1,a=3)\nf(*itens)\nf(1,3,4,c=1)")
        self.assertNotIn("Confira a chamada",result)

    def test_static(self):
        self.assertIn("zero literal",self.report("raise RuntimeError()\nx=5/0"))
        self.assertEqual(review("Escreva em Java\n~~~java\nthrow X;\n~~~"),"")
        self.assertEqual(review("Traduza para JS\n~~~python\nx=1\n~~~"),"")

    def test_whole_file(self):
        source = "def combinar(a,b): return a+b\n"+"# linha\n"*510+"combinar(1)"
        self.assertIn("Linha 512",review(source,True))

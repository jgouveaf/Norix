import unittest

from native_engine.code_analysis import analyze, chat_report


class CodeAnalysisTests(unittest.TestCase):
    def test_chat_only_checks_first_explicit_python_block(self):
        other = "Exemplo\n```js\nalert()\n```\n"
        self.assertEqual(chat_report(other), "")
        self.assertEqual(chat_report("def f()"), "")
        report = chat_report(other + "```Py\r\ndef soma(a,b)\r\n    return a+b\r\n```\r\n```python\n1/0\n```")
        self.assertIn("Linha 1", report)
        self.assertNotIn("Divisão", report)

    def test_reports_syntax_error_with_line(self):
        report = analyze("def soma(a, b)\n    return a + b")
        self.assertIn("Erro de sintaxe", report)
        self.assertIn("Linha 1", report)
        self.assertIn("`:`", report)

    def test_reports_mutable_default_and_literal_zero_division(self):
        report = analyze("def f(items=[]):\n    return 1 / 0\n")
        self.assertIn("Argumento padrão mutável", report)
        self.assertIn("Divisão ou módulo por zero literal", report)

    def test_reports_valid_code_without_claiming_it_works(self):
        report = analyze("def soma(a, b):\n    return a + b\n")
        self.assertIn("Sintaxe válida", report)
        self.assertIn("não comprova", report)

    def test_accepts_fenced_code_without_executing_it(self):
        report = analyze("Veja: ```python\nraise RuntimeError('não executar')\n```")
        self.assertIn("Sintaxe válida", report)

    def test_rejects_oversized_code(self):
        with self.assertRaises(ValueError):
            analyze("x = 1\n" * 2001)


if __name__ == "__main__":
    unittest.main()

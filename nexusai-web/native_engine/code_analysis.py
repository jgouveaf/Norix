"""Análise estática limitada de Python; nunca executa o código recebido."""
import ast
import re


MODEL_ID = "nexus-code-static-v1"
MAX_CODE_CHARS = 12000


def chat_report(text: str) -> str:
    """No chat só analise blocos explicitamente identificados como Python."""
    match = re.search(r"^[ \t]*```(?:python|py)[ \t]*\r?\n(.*?)^[ \t]*```[ \t]*\r?$",
                      text, re.IGNORECASE | re.MULTILINE | re.DOTALL)
    if not match or not match[1].strip():
        return ""
    try:
        report = analyze(match[1])
    except (RecursionError, ValueError):
        return "Não consegui analisar o bloco Python. Envie um trecho menor e válido."
    if len(report) > 1200:
        return report[:1200].rsplit("\n", 1)[0] + "\n\nRelatório parcial. Código não executado."
    return report


def extract_code(text: str) -> str:
    match = re.search(r"```(?:python|py)?\s*\n(.*?)```", text, re.IGNORECASE | re.DOTALL)
    return match.group(1) if match else text


def analyze(text: str) -> str:
    code = extract_code(text).strip("\n")
    if not code.strip():
        raise ValueError("Cole um trecho de código Python para analisar.")
    if len(code) > MAX_CODE_CHARS:
        raise ValueError("O código deve ter no máximo 12.000 caracteres.")
    if "\x00" in code:
        raise ValueError("O código contém um caractere inválido.")

    try:
        tree = ast.parse(code, filename="trecho_enviado.py")
    except SyntaxError as error:
        line = error.lineno or 1
        column = error.offset or 1
        detail = error.msg or "erro de sintaxe"
        suggestions = {
            "expected ':'": "Verifique se falta `:` ao fim de um `if`, `for`, `while`, `def`, `class` ou `try`.",
            "expected an indented block": "Indente o bloco abaixo da linha indicada.",
            "unexpected indent": "Revise a indentação desta linha em relação ao bloco anterior.",
            "'(' was never closed": "Feche o parêntese aberto antes desta posição.",
            "'[' was never closed": "Feche o colchete aberto antes desta posição.",
            "'{' was never closed": "Feche a chave aberta antes desta posição.",
        }
        suggestion = next((value for key, value in suggestions.items() if key in detail),
                          "Revise a sintaxe nessa linha; a localização pode ser posterior à causa real.")
        source_line = code.splitlines()[line - 1] if line <= len(code.splitlines()) else ""
        return ("### Erro de sintaxe\n\n"
                f"- Linha {line}, coluna {column}: `{detail}`.\n"
                f"- Trecho: `{source_line.strip()[:120]}`\n"
                f"- Próximo passo: {suggestion}\n\n"
                "**Limite:** a análise não executou o programa; outras falhas podem aparecer depois de corrigir esta.")

    findings: list[tuple[int, str, str]] = []
    functions = sum(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) for node in ast.walk(tree))
    classes = sum(isinstance(node, ast.ClassDef) for node in ast.walk(tree))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for default in (*node.args.defaults, *[item for item in node.args.kw_defaults if item is not None]):
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    findings.append((default.lineno, "Padrão arriscado", "Argumento padrão mutável pode ser compartilhado entre chamadas. Use `None` e crie a lista/dicionário dentro da função."))
        if isinstance(node, ast.ExceptHandler):
            if node.type is None:
                findings.append((node.lineno, "Padrão arriscado", "`except:` captura até interrupções do programa. Capture a exceção específica que você espera."))
            if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                findings.append((node.lineno, "Padrão arriscado", "`except ...: pass` esconde falhas. Trate a exceção ou registre o erro antes de continuar."))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
            findings.append((node.lineno, "Atenção", f"`{node.func.id}` executa código dinamicamente. Se a entrada não for controlada, remova essa chamada."))
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)) and isinstance(node.right, ast.Constant) and node.right.value == 0:
            findings.append((node.lineno, "Erro certo", "Divisão ou módulo por zero literal falhará quando esta expressão for avaliada."))
        if isinstance(node, ast.Compare) and any(isinstance(item, (ast.Eq, ast.NotEq)) for item in node.ops) and any(isinstance(item, ast.Constant) and item.value is None for item in (node.left, *node.comparators)):
            findings.append((node.lineno, "Estilo", "Para comparar com `None`, prefira `is None` ou `is not None`."))
        if isinstance(node, ast.AsyncFunctionDef):
            for child in ast.walk(node):
                if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute) and isinstance(child.func.value, ast.Name) and child.func.value.id == "time" and child.func.attr == "sleep":
                    findings.append((child.lineno, "Possível bloqueio", "`time.sleep` dentro de `async def` bloqueia a thread; em código assíncrono, use `await asyncio.sleep(...)` quando apropriado."))

    findings.sort(key=lambda item: (item[0], item[1], item[2]))
    header = f"### Análise estática de Python\n\nSintaxe válida. Encontrei {functions} função(ões) e {classes} classe(s)."
    if findings:
        details = "\n".join(f"- **Linha {line} — {kind}:** {message}" for line, kind, message in findings)
        return f"{header}\n\n{details}\n\n**Limite:** o código não foi executado; revise a lógica e rode testes em um ambiente apropriado."
    return f"{header}\n\nNenhum dos padrões verificados foi encontrado. **Isso não comprova que o programa funciona ou resolve o problema.**"

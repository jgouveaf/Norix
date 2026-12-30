"""Revisão de módulos Python sem importar ou executar o código recebido."""
import ast
import re
from .code_analysis import analyze

FENCE = re.compile(r"^ *(?P<f>~{3}|```)(?:py|python) *\r?\n(.*?)^ *(?P=f) *\r?$",re.I|re.M|re.S)
FUNCTION = (ast.FunctionDef,ast.AsyncFunctionDef)


def checks(tree):
    findings = []
    defs = {}
    ambiguous = set()
    for node in tree.body:
        if isinstance(node,FUNCTION):
            if node.name in defs:
                findings.append((node.lineno,f"A função {node.name} substitui a definição da linha {defs[node.name].lineno}. Confira os nomes."))
                ambiguous.add(node.name)
            defs[node.name] = node
    for node in ast.walk(tree):
        if isinstance(node,ast.Name) and isinstance(node.ctx,ast.Store):
            ambiguous.add(node.id)
        if isinstance(node,ast.arg):
            ambiguous.add(node.arg)
        for field in ("body","orelse","finalbody"):
            nodes = getattr(node,field,None)
            if isinstance(nodes,list):
                for a,b in zip(nodes,nodes[1:]):
                    if isinstance(a,(ast.Return,ast.Raise,ast.Continue,ast.Break)):
                        findings.append((b.lineno,f"Trecho inalcançável após a linha {a.lineno}. Mova ou remova o trecho."))
                        break
    for call in ast.walk(tree):
        if not isinstance(call,ast.Call) or not isinstance(call.func,ast.Name):
            continue
        name = call.func.id
        if name not in defs or name in ambiguous or defs[name].decorator_list:
            continue
        if any(isinstance(x,ast.Starred) for x in call.args) or any(k.arg is None for k in call.keywords):
            continue
        a = defs[name].args
        pos = [v.arg for v in a.posonlyargs+a.args]
        given = set(pos[:len(call.args)])
        keywords = {k.arg for k in call.keywords}
        allowed = {v.arg for v in a.args+a.kwonlyargs}
        required = set(pos[:len(pos)-len(a.defaults)]) | {v.arg for v,d in zip(a.kwonlyargs,a.kw_defaults) if d is None}
        missing = required-given-(keywords & allowed)
        issues = []
        if missing:
            issues.append("faltam argumentos "+", ".join(sorted(missing)))
        if not a.vararg and len(call.args)>len(pos):
            issues.append("argumentos posicionais em excesso")
        if not a.kwarg and keywords-allowed:
            issues.append("nomes inesperados "+", ".join(sorted(keywords-allowed)))
        if given & keywords & allowed:
            issues.append("argumento fornecido duas vezes")
        if issues:
            findings.append((call.lineno,f"Confira a chamada de {name} com a definição da linha {defs[name].lineno}. "+". ".join(issues)+"."))
    return sorted(findings)


def review(text,module=False):
    blocks = [text] if module else [m[2] for m in FENCE.finditer(text)]
    if not blocks:
        return ""
    prefix = text.split("\n",1)[0].lower()
    if not module and not re.search(r"revis|analis|analiz|verifi|confir|corrij|erros?|bugs?|checa|avalie",prefix) and not FENCE.match(text):
        return ""
    reports = ["### Revisão local de Python\n\nAnálise estática. Não executei o programa. Cada bloco é verificado separadamente."]
    for i,code in enumerate(blocks[:8],1):
        try:
            tree = compile(code,"modulo.py","exec",ast.PyCF_ONLY_AST)
            compile(tree,"modulo.py","exec")
            findings = checks(tree)
            base = analyze(code).replace("### Análise estática de Python","").strip()
            if findings:
                base = base.split("Nenhum dos padrões")[0].strip()
            extra = "\n".join(f"- **Linha {line}** — {detail}" for line,detail in findings[:15])
            if len(findings)>15:
                extra+="\n\nMostrando os primeiros 15 avisos adicionais."
            report = base+"\n\n"+extra
        except SyntaxError as exc:
            report = f"Erro de sintaxe na linha {exc.lineno}. {exc.msg}"
        except (ValueError,RecursionError,OverflowError):
            report = "Não consegui analisar este bloco. Confira o tamanho e a estrutura."
        if len(report)>3000:
            report = report[:3000]+"\n\nRelatório parcial."
        reports.append(f"#### Bloco {i}\n\n"+report.strip())
    if len(blocks)>8:
        reports.append("Limite de oito blocos. Envie os demais em outra mensagem.")
    return "\n\n".join(reports)

"""Plano de cálculo limitado a listas. O chat não executa o Python exibido."""
import ast
import re
from fractions import Fraction
from .lab099 import classify
from .logic098 import condition, checked, matches, normalize, reply as earlier

LIST = re.compile(r"^(?:(?:tenho|use|na|com|pegue|considere|pra|para|nessa|a|uma|lista|os|numeros|valores) +)*(\[ *-?\d{1,6}(?: *, *-?\d{1,6}){0,59} *\])")
RULES = {
    "double": ("dobre",r"(?:dobra|dobre|duplique|multiplique por 2|(?:calcule |quero )?o dobro)"),
    "square": ("eleve ao quadrado",r"(?:(?:eleva|eleve)(?: tudo)? ao quadrado|(?:quero |calcule )?os quadrados)"),
    "unique": ("remova duplicados",r"(?:remova|retire|tire|tira|elimine) (?:os )?(?:repetidos|duplicados|duplicatas)|sem (?:repetir|duplicatas)"),
    "sum": ("some",r"some|soma|(?:faca |calcule )?a soma|(?:qual |me da )?o total"),
    "mean": ("calcule a media",r"(?:(?:tire|calcule|quero|me da|qual|faca) )?(?:a )?media"),
    "count": ("conte",r"conte|quantos (?:sobraram|ficaram|restaram)|quantidade"),
    "code": ("em python",r"(?:(?:me manda|transforme|faz|faca|mostra|gere) (?:isso )?)?(?:em python|o codigo)"),
}
TERMINAL = {"sum","mean","count"}


def text(s):
    s = " ".join(normalize(s).split())
    return re.sub(r"^(?:(?:nexus|oi|por favor|pfvr|voce pode|vc pode|pode|consegue|primeiro|agora|depois|no fim|por fim|entao|ai|e) +|(?:nexus|oi|por favor|primeiro), *)+","",s)


def stage(s):
    s = text(s)
    short = re.sub(r" (?:tudo|os numeros|os valores|os que sobraram|o que sobrou|o resultado|os restantes)$","",s)
    for op,(canonical,rule) in RULES.items():
        if re.fullmatch(rule,short):
            for phrase in (s,canonical):
                pred,p = classify(phrase)
                if pred==op and p>=.4:
                    return (op,None)
            return None
    part = re.sub(r"^(?:(?:separe|pegue|filtre|mantenha|quero|fica|fique|deixe|separa|pega|filtra|selecione|com|so|apenas|somente) +)+","",s)
    part = re.sub(r"^(?:os |numeros |valores )+","",part)
    part = {"positivos":"maiores que 0","negativos":"menores que 0"}.get(part,part)
    c = condition(part)
    if c and classify("filtre os "+part)[0]=="filter":
        return ("filter",c)
    return None


def plan(turns):
    values,steps,code = None,[],False
    for raw in turns:
        s = text(raw)
        if not s or len(s)>650:
            return None
        m = LIST.match(s)
        if m:
            values = [int(x) for x in m[1][1:-1].split(",")]
            s = s[m.end():].strip(", :.")
            if not s:
                continue
        if s in ("desfaca a ultima etapa","desfaz a ultima etapa","volta um passo"):
            if not steps:
                return None
            steps.pop()
            continue
        if s in ("como chegou nisso","explique o resultado","mostra as etapas"):
            continue
        if s.startswith(("na verdade ","na verdade, ","troque a ultima etapa por ")):
            if not steps:
                return None
            steps.pop()
            s = re.sub(r"^(?:na verdade,?|troque a ultima etapa por) ","",s)
        s = re.sub(r"\b(e|depois|entao) +(?:depois|entao) ",r"\1 ",s)
        s = re.sub(r"\b(depois|entao|por fim|primeiro), +",r"\1 ",s)
        for clause in re.split(r" *[,;] *|\. +| (?:e |depois |entao )",s):
            op = stage(clause)
            if not op:
                return None
            if op[0]=="code":
                code = True
                continue
            if steps and steps[-1][0] in TERMINAL:
                return None
            steps.append(op)
            if len(steps)>8:
                return None
    if values is None or not steps:
        return None
    return values,steps,code


def solve(values,steps,code):
    lines = ["def transformar(numeros):","    dados = list(numeros)",
             "    if any(type(x) is not int for x in dados):",'        raise TypeError("Use inteiros")']
    trace = []
    data = values[:]
    result = None
    for op,c in steps:
        if op=="filter":
            expr,_ = checked([c],True,data)
            if not expr:
                return None
            data = [x for x in data if matches(*c[:2],x)]
            lines.append(f"    dados = [x for x in dados if {expr}]")
            label = "Filtro "+expr
        elif op=="unique":
            data = list(dict.fromkeys(data))
            lines.append("    dados = list(dict.fromkeys(dados))")
            label = "Sem repetições"
        elif op in ("square","double"):
            square = op=="square"
            data = [x*x if square else x*2 for x in data]
            if any(abs(x)>10**18 for x in data):
                return None
            lines.append("    dados = [x ** 2 for x in dados]" if square else "    dados = [x * 2 for x in dados]")
            label = "Quadrados" if square else "Dobros"
        else:
            break
        trace.append(f"{len(trace)+1}. {label} → {data}")
    final = steps[-1][0]
    bodies = {"sum":"sum(dados)","count":"len(dados)","mean":"sum(dados) / len(dados) if dados else None"}
    if code:
        lines.extend(["    return dados","","","def resolver(numeros):","    dados = transformar(numeros)",
                      "    return "+bodies.get(final,"dados"),"",f"print(resolver({values!r}))"])
        source = "\n".join(lines)
        ast.parse(source)
        return "A primeira função transforma a lista. A segunda calcula o resultado.\n\n~~~python\n"+source+"\n~~~"
    if final=="mean" and not data:
        return "Não há valores para calcular a média.\n\n"+"\n".join(trace)
    if final in TERMINAL:
        result = sum(data) if final=="sum" else len(data) if final=="count" else Fraction(sum(data),len(data))
        label = {"mean":"Média","sum":"Soma","count":"Quantidade"}[final]
        trace.append(f"{len(trace)+1}. {label} → {result}")
    return f"O resultado é **{result if result is not None else data}**.\n\n"+"\n".join(trace)


def reply(prompt,recent,previous=""):
    turns = [*recent[-8:],prompt]
    for i in range(len(turns)-1,-1,-1):
        if LIST.match(text(turns[i])):
            try:
                task = plan(turns[i:])
                if task and (len(turns)-i>1 or len(task[1])>1):
                    if all(op=="filter" for op,_ in task[1]) and len(task[1])>1 and " e " in turns[i] and len(turns)-i<=2:
                        break
                    return solve(*task)
            except FileNotFoundError:
                pass
            break
    return earlier(prompt,recent,previous)

"""Condições em português e revisão de expressões internas."""
import ast
import operator
import re
from .lab098 import classify
from .compose096 import normalize
from .reason097 import reply as previous_reply

RULES = {
    "gt": r"maior(?:es)? (?:do )?que|acima de|mais de|superior a",
    "ge": r"pelo menos|ao menos|maior ou igual a|maiores ou iguais a|no minimo|a partir de",
    "lt": r"menor(?:es)? (?:do )?que|abaixo de|menos de|inferior a",
    "le": r"ate|no maximo|menor ou igual a|menores ou iguais a",
    "eq": r"igual a|iguais a|exatamente",
    "ne": r"diferente de|diferentes de|exceto",
    "div": r"divisivel por|divisiveis por|multiplo de|multiplos de",
}
SYMBOL = dict(gt=">",ge=">=",lt="<",le="<=",eq="==",ne="!=")
OPS = {v:getattr(operator,k) for k,v in SYMBOL.items()}


def condition(part):
    part = re.sub(r"^(?:(?:os|numeros|valores|que|sejam|sao|for) )+","",part)
    if part in ("par","pares","impar","impares"):
        expected = "odd" if part.startswith("im") else "even"
        value = 2
    else:
        for expected,pattern in RULES.items():
            m = re.fullmatch(r"(?:"+pattern+r") (-?\d{1,6})",part)
            if m:
                value = int(m[1])
                if expected=="div" and value<=0:
                    return None
                break
        else:
            return None
    pred,p = classify(part)
    if p<.6:
        return None
    if pred!=expected:
        # Releia o limite usando um sinônimo antes de aceitar a correção.
        alt = part.replace("ao menos","pelo menos").replace(" do que "," que ")
        fixed,confidence = classify(alt)
        if fixed!=expected or confidence<.6:
            return None
    return expected,value,pred


def parse(text):
    s = " ".join(normalize(text).split())
    if len(s)>650:
        return None
    code = re.match(r"^(?:(?:crie|faca|gere|escreva) (?:uma funcao|um programa|um codigo) em )?python\b",s)
    if code:
        s = re.sub(r"^(?:que |para )?","",s[code.end():].strip(": "))
    data = None
    m = re.match(r"^(?:(?:na |da |nessa )?lista )?(\[ *-?\d{1,6}(?: *, *-?\d{1,6}){0,59} *\])",s)
    if m:
        data = [int(n) for n in m[1][1:-1].split(",")]
        s = s[m.end():].strip(" ,:")
    if data is None and not code:
        return None
    s = re.sub(r"^(?:filtre|selecione|mantenha|pegue|mostre|quero|liste|filtrar|selecionar|quais sao) (?:apenas |so )?","",s)
    s = re.sub(r" ou (?=igua(?:l|is) a )","_ou_",s)
    parts = re.split(r" (e|ou) ",s)
    if not 3<=len(parts)<=11 or len(set(parts[1::2]))!=1:
        return None
    conditions = [condition(item.replace("_ou_"," ou ")) for item in parts[::2]]
    if not all(conditions):
        return None
    return bool(code),data,conditions,parts[1]=="e"


def matches(key,n,x):
    if key in SYMBOL:
        return getattr(operator,key)(x,n)
    return x%n==int(key=="odd")


def expression(key,n):
    if key in SYMBOL:
        return f"x {SYMBOL[key]} {n}"
    if key in ("even","odd","div") and n>0:
        return f"x % {n} == {int(key=='odd')}"
    return ""


def valid(expr,key,n,values):
    # Apenas a gramática fechada abaixo pode chegar ao código exibido.
    m = re.fullmatch(r"x(?: % ([1-9]\d*))? (==|!=|>=|<=|<|>) (-?\d+)",expr)
    if not m:
        return False
    mod,op,k = m.groups()
    cases = set(values or []) | {-n,n-1,n,n+1,0,1,-1,2*n}
    return all(OPS[op](x%int(mod) if mod else x,int(k))==matches(key,n,x) for x in cases)


def checked(conditions,conjunction,values):
    terms = []
    repaired = False
    for key,n,pred in conditions:
        draft = expression(pred,n)
        if not valid(draft,key,n,values) or pred!=key:
            repaired = True
            draft = expression(key,n)
            if not valid(draft,key,n,values):
                return None,False
        terms.append(draft)
    return (" and " if conjunction else " or ").join(terms),repaired


def reply(text,recent,previous=""):
    follow = normalize(text) in ("agora em python","em python","me manda o codigo","corrija o codigo","revise o codigo")
    task = recent[-1] if follow and recent else text
    if follow and len(recent)>1 and normalize(task) in ("agora em python","em python"):
        task = recent[-2]
    try:
        result = parse(task)
    except FileNotFoundError:
        result = None
    if not result:
        return previous_reply(text,recent,previous)
    code,data,conditions,conjunction = result
    expr,repaired = checked(conditions,conjunction,data)
    if not expr:
        return "Não consegui validar as condições. Confira os limites e os conectivos."
    prefix = "Corrigi a condição e repeti a verificação. " if repaired else ""
    if code or follow:
        source = f"""def atende(x):
    if type(x) is not int:
        raise TypeError("Use inteiros")
    return {expr}


def analisar(numeros):
    selecionados = [n for n in numeros if atende(n)]
    return {{
        "valores": selecionados,
        "quantidade": len(selecionados),
        "soma": sum(selecionados),
        "media": sum(selecionados) / len(selecionados) if selecionados else None,
    }}"""
        ast.parse(source)
        return prefix+"Conferi a condição em casos de fronteira. A média fica vazia se nenhum valor passar.\n\n~~~python\n"+source+"\n~~~"
    selected = [x for x in data if (all if conjunction else any)(matches(k,n,x) for k,n,_ in conditions)]
    mode = "todas as condições" if conjunction else "pelo menos uma condição"
    proof = "\n".join(f"- {expression(k,n)} aceita {sum(matches(k,n,x) for x in data)} de {len(data)}." for k,n,_ in conditions)
    return prefix+f"Passam **{selected}**. Cada valor precisa satisfazer {mode}.\n\n"+proof

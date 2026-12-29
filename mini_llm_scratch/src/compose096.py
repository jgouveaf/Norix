"""Interpretação de listas em português e síntese de Python por composição."""
import ast
from fractions import Fraction
import re
import unicodedata
from .lab096 import classify
from .context095 import reply as previous_reply

FILTER = {"even":"n % 2 == 0", "odd":"n % 2 != 0", "positive":"n > 0",
          "negative":"n < 0", "above":"n > {}", "below":"n < {}"}
END = {"sum", "count", "mean"}
GUARDS = {
    "even":r"pares", "odd":r"impares", "positive":r"positivos", "negative":r"negativos",
    "above":r"maiores|acima", "below":r"menores|abaixo", "unique":r"repetidos|repeticoes|duplicados|duplicatas|unicos",
    "asc":r"crescente|ordene|menor para o maior", "desc":r"decrescente|maior para o menor",
    "square":r"quadrados?", "double":r"dobro|dobre|duplique", "sum":r"some|soma|total",
    "mean":r"media", "count":r"conte|quantidade|quantos"
}


def normalize(s):
    return "".join(c for c in unicodedata.normalize("NFD",s.lower()) if not unicodedata.combining(c)).strip(" .!?")


def operation(s):
    s = re.sub(r"^(?:(?:depois|agora|entao|tambem|e|por favor|no final) +)+","",s)
    s = re.sub(r"^(?:que |para )?(?:filtrar|filtra|filtre|separar|separe) +","",s)
    s = re.sub(r"^(?:remover|remova|retire|elimine) (?:os )?(?:valores )?(?:repetidos|duplicados|duplicatas)$","remova duplicados",s)
    s = re.sub(r"^(?:somar|soma|some)(?: tudo| os valores| o resultado)?$","some",s)
    s = re.sub(r"^ordenar\b","ordene",s)
    if not s or re.search(r"\b(nao|exceto|ou|inverta|sem contar|ignorar|primeiros|ultimos|segundo|terceiro)\b",s):
        return None
    if re.fullmatch(r"(?:(?:organize|ordene) )?do menor para o maior",s):
        s = "crescente"
    elif re.fullmatch(r"(?:(?:organize|ordene) )?do maior para o menor",s):
        s = "decrescente"
    s = re.sub(r"^(?:filtre|mantenha|pegue|selecione|deixe|use|quero|retorne|fique com) +","",s)
    s = re.sub(r"^(?:(?:so|apenas|somente|os|as|a|o|numeros|valores) +)+","",s)
    s = re.sub(r"^(some|conte|dobre) (?:os valores|os itens|os numeros|tudo|o resultado|o restante)$",r"\1",s)
    if s in ("multiplique por dois","dobre cada valor"):
        s = "dobre"
    if s in ("tire a media","faca a media"):
        s = "media"
    if s in ("retire as duplicatas","sem repetir","sem duplicatas","sem repeticoes"):
        s = "remova duplicados"
    s = s.replace("acima de zero","positivos").replace("abaixo de zero","negativos")
    if s in ("maiores que zero","menores que zero"):
        s = "positivos" if s.startswith("maiores") else "negativos"
    if re.search(r"\b(?:remova|tire|retire|elimine|sem)\b",s) and not re.search(r"duplic|repet",s):
        return None
    if not set(re.findall(r"[a-z]+",s)) <= set(("pares impares negativos positivos numeros valores maiores menores que do acima abaixo de sem repeticoes duplicados repetidos duplicatas unicos remova retire tirar remover tire elimine ordene organize classifique crescente decrescente ordem em forma quadrados quadrado eleve elevar ao cada um calcule a o dobro dobre duplique soma some total faca media aritmetica conte quantidade quantos sobraram todos").split()):
        return None
    if len(s)>65 or re.search(r"[^\w -]",s):
        return None
    keys = [k for k,v in GUARDS.items() if re.search(r"\b(?:"+v+r")\b",s)]
    if "desc" in keys and "ordene" in s and not re.search(r"\bcrescente\b",s):
        keys.remove("asc")
    if len(keys)!=1:
        return None
    key = keys[0]
    arg = None
    if key in ("above","below"):
        found = re.fullmatch(r"(?:maiores (?:do )?que|menores (?:do )?que|acima de|abaixo de) (-?\d{1,6})",s)
        if not found:
            return None
        arg = int(found[1])
    elif re.search(r"\d",s):
        return None
    pred,p = classify(s)
    if pred!=key or p < .55:
        return None
    return key,arg


def parse(text):
    s = normalize(text)
    if len(s)>650 or re.search(r"\b(nao|nunca|javascript|java|excel|sql|csv|arquivo|ignore|remova os pares|remova os impares)\b",s):
        return None
    code = bool(re.search(r"\b(python|funcao|codigo|script|programa)\b",s))
    numbers = None
    match = re.search(r"\[\s*-?\d{1,6}(?:\s*,\s*-?\d{1,6}){0,59}\s*\]",s)
    if match:
        numbers = [int(v) for v in match[0][1:-1].split(",")]
        s = s[:match.start()]+s[match.end():]
    if code:
        if not re.match(r"^(?:(?:por favor|me|eu|preciso|de|quero|um|uma|crie|cria|gere|faz|faca|escreva|monte|em|pode|voce|vc|consegue|escrever|criar|fazer|o|a) +)*(?:python|funcao|codigo|script|programa)\b",s):
            return None
        if ":" in s:
            prefix,s = s.split(":",1)
            if len(prefix)>120 or any(re.search(r"\b(?:"+v+r")\b",prefix) for v in GUARDS.values()):
                return None
        else:
            s = re.sub(r"^.*?\b(?:em python|python|funcao|codigo|programa|script)\b *(?:em python *)?(?:(?:para|que|pra) +)?","",s)
    else:
        s = re.sub(r"^(?:(?:na|da|com a|nessa|esta|a|tenho uma) )?(?:lista|numeros|valores) *","",s)
    s = s.strip(" :,")
    s = re.sub(r"\s+"," ",s)
    s = re.sub(r" (?:da|na|dessa|nessa) lista$","",s)
    # Em perguntas, a operação externa costuma vir antes do filtro.
    question = re.fullmatch(
        r"(?:(?:qual (?:e |seria )?|calcule |me diga |quero )?(?:a |o )?"
        r"(media|soma|dobro|quadrado|quantidade|total) (?:de|dos) |"
        r"(some|conte|dobre) (?:os )?|(quantos) )"
        r"((?:numeros |valores )?(?:impares|pares|positivos|negativos|maiores que -?\d+|menores que -?\d+))"
        r"( sem (?:repetir|duplicatas|repeticoes))?(?: tem| ha| sobraram)?",s)
    if question:
        agg,verb,count,group,unique = question.groups()
        s = group + (", remova duplicados" if unique else "") + ", " + (agg or verb or "conte")
    if not s and numbers is not None:
        return code,numbers,[]
    clauses = re.split(r"\s*[,;:]\s*|\s+(?:e|depois|entao)\s+",s)
    if not 1<=len(clauses)<=7:
        return None
    steps = []
    for part in clauses:
        op = operation(part)
        if not op or (steps and steps[-1][0] in END):
            return None
        steps.append(op)
    return code,numbers,steps


def program(steps):
    lines = ["def processar(numeros):","    dados = list(numeros)"]
    for op,value in steps:
        if op in FILTER:
            condition = FILTER[op].format(value)
            lines.append(f"    dados = [n for n in dados if {condition}]")
        elif op in ("square","double"):
            expr = "n ** 2" if op=="square" else "n * 2"
            lines.append(f"    dados = [{expr} for n in dados]")
        elif op=="unique":
            lines.append("    dados = list(dict.fromkeys(dados))")
        elif op in ("asc","desc"):
            lines.append("    dados.sort(reverse=True)" if op=="desc" else "    dados.sort()")
        elif op=="mean":
            lines.extend(["    if not dados:",'        raise ValueError("Média sem elementos")',"    return sum(dados) / len(dados)"])
        elif op in ("count","sum"):
            lines.append("    return len(dados)" if op=="count" else "    return sum(dados)")
    if steps[-1][0] not in END:
        lines.append("    return dados")
    source = "\n".join(lines)
    ast.parse(source)
    return source


def calculate(values,steps):
    data = values[:]
    for key,k in steps:
        if key in FILTER:
            data = [n for n in data if {"even":n%2==0,"odd":n%2!=0,"positive":n>0,"negative":n<0,
                    "above":n>(k or 0),"below":n<(k or 0)}[key]]
        elif key=="square":
            data = [n*n for n in data]
        elif key=="double":
            data = [n*2 for n in data]
        elif key=="unique":
            data = list(dict.fromkeys(data))
        elif key in ("asc","desc"):
            data = sorted(data,reverse=key=="desc")
        elif key=="mean":
            return Fraction(sum(data),len(data)) if data else None
        elif key=="sum":
            return sum(data)
        elif key=="count":
            return len(data)
        if any(abs(n)>10**18 for n in data):
            raise OverflowError()
    return data


def reply(text,recent,previous=""):
    clean = normalize(text)
    explicit_code = clean in ("agora em python","em python","transforme isso em python","me manda o codigo","faz o codigo","e o codigo")
    parsed = None if explicit_code else parse(text)
    if explicit_code or parsed:
        code,values,steps = parsed or (True,None,[])
        if (not code and values is None) or explicit_code:
            for raw in reversed(recent[-5:]):
                if normalize(raw) in ("valeu","obrigado","ok","agora em python","e o codigo"):
                    continue
                past = parse(raw)
                if not past:
                    break
                code = code or past[0]
                if past[2] and steps and past[2][-1][0] in END:
                    break
                steps = past[2]+steps
                if past[1] is not None or past[0]:
                    values = past[1]
                    break
        if steps and len(steps)<=7 and (code or values is not None):
            if code:
                return "A função aplica as operações na ordem pedida, sem alterar a lista original.\n\n~~~python\n"+program(steps)+"\n~~~"
            try:
                result = calculate(values,steps)
            except OverflowError:
                return None
            if result is None:
                return "Não há elementos para calcular a média depois dos filtros."
            return f"O resultado é **{result}**."
        if values is not None and not steps:
            return "Recebi a lista. O que você quer calcular ou transformar?"
    if (re.search(r"\[\s*-?\d",clean) or re.search(r"\b(pares|impares|duplicatas)\b",clean)) and not ("len(" in clean or "resuma" in clean):
        return None
    return previous_reply(text,recent,previous)

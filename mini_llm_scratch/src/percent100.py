"""Interpretação neural com verificação dos argumentos antes de calcular."""
import re
import unicodedata
from decimal import Decimal, ROUND_HALF_UP, localcontext
from .lab100 import classify

N = r"([0-9]{1,9}(?:,[0-9]{1,4})?)"
P = N + " por cento"
# Cada padrão informa se a base aparece antes da taxa ou do valor comparado.
RULES = {
    "part": [(rf"(?:quanto (?:e|da|vale|seria) |calcule |qual o valor de )?{P} de {N}", False)],
    "discount": [(rf"(?:aplique )?(?:desconto de {P} em |{P} de desconto em ){N}", False),
                 (rf"{N} com (?:desconto de {P}|{P} de desconto)", True),
                 (rf"(?:reduza|diminua) {N} em {P}", True)],
    "increase": [(rf"(?:aumente|reajuste) {N} em {P}", True),
                 (rf"{N} com (?:aumento de {P}|{P} de acrescimo)", True),
                 (rf"(?:aumento de {P} em |acrescente {P} a ){N}", False)],
    "ratio": [(rf"{N} (?:e|sao|representa|corresponde a|equivale a) quantos por cento de {N}", False),
              (rf"que porcentagem de {N} (?:e|corresponde a) {N}", True)],
    "change": [(rf"(?:qual (?:foi )?a )?(?:variacao|mudanca) percentual de {N} para {N}", True),
               (rf"de {N} para {N},? qual (?:foi )?a variacao percentual", True)],
}
FORMULAS = {
    "part": "base * valor / 100",
    "discount": "base * (100 - valor) / 100",
    "increase": "base * (100 + valor) / 100",
    "ratio": "valor * 100 / base",
    "change": "(valor - base) * 100 / base",
}


def normalize(s):
    s = unicodedata.normalize("NFKD", s.casefold())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = " ".join(s.replace("%", " por cento ").split()).strip(" ?!.")
    return re.sub(r"^(?:(?:noryzi|nivulora),? |por favor,? |me diga )+", "", s)


def parse(s):
    label, confidence = classify(s)
    if confidence < .45:
        return None
    for pattern, base_first in RULES.get(label, ()):
        match = re.fullmatch(pattern, s)
        if match:
            a, b = [Decimal(x.replace(",", ".")) for x in match.groups() if x]
            return (label, a, b) if base_first else (label, b, a)
    return None


CHANGE_RATE = re.compile(r"(?:e se (?:for|fosse)|e com|agora com|na verdade,?) " + P)


def reply(prompt, previous="", recent=()):
    if len(prompt) > 240:
        return None
    s = normalize(prompt)
    code = s in ("agora em python", "em python", "me manda isso em python", "mostra o codigo")
    correction = CHANGE_RATE.fullmatch(s)
    if code or correction:
        if len(previous) > 240:
            return None
        s = normalize(previous)
        if recent and recent[-1] == previous:
            for earlier in reversed(recent[:-1]):
                change = CHANGE_RATE.fullmatch(s)
                if not change:
                    break
                correction = correction or change
                s = normalize(earlier)
    if not any(word in s for word in ("por cento", "porcentagem", "percentual")):
        return None
    task = parse(s)
    if not task:
        return None
    label, base, value = task
    percent = label in ("ratio", "change")
    if correction:
        if percent:
            return None
        value = Decimal(correction[1].replace(",", "."))
    if percent and not base:
        return "A base é zero. Não há como dividir por zero para calcular essa porcentagem."
    if label == "discount" and value > 100:
        return "O desconto passa de 100%. Você quer permitir um preço negativo?"
    expr = FORMULAS[label]
    if code:
        guard = "    if base == 0:\n        raise ValueError('Base zero')\n" if percent else ""
        return f"~~~python\ndef calcular(base, valor):\n{guard}    return {expr}\n\nprint(calcular({base}, {value}))\n~~~"
    with localcontext() as ctx:
        ctx.prec = 36
        result = {"part": lambda: base * value / 100,
                  "increase": lambda: base * (100 + value) / 100,
                  "discount": lambda: base * (100 - value) / 100,
                  "ratio": lambda: value * 100 / base,
                  "change": lambda: (value - base) * 100 / base}[label]()
        rounded = result.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    calculation = expr.replace("base", str(base)).replace("valor", str(value)).replace(".", ",")
    answer = format(rounded, "f").replace(".", ",") + ("%" if percent else "")
    return f"{calculation} {'=' if result == rounded else '≈'} **{answer}**."

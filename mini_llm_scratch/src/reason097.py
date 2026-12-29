"""Compras em centavos. O modelo propõe a classe e a gramática valida os números."""
from dataclasses import dataclass, field
import ast
import re
from .compose096 import normalize, reply as earlier
from .lab097 import classify

MONEY = r"(?:r\$ *)?(\d{1,6}(?:,\d{1,2})?)(?: reais)?"
RULES = {
    "item": rf"(?:comprei |quero comprar |vou comprar )?([1-9]\d{{0,2}}) [a-z]+ (?:de |a |por (?=.* cada$)){MONEY}(?: cada)?",
    "budget": rf"(?:tenho|(?:meu )?orcamento(?: e)?(?: de)?|meu limite e|posso gastar(?: ate)?) {MONEY}",
    "discount": r"(?:(?:desconto|cupom)(?: de)? (\d{1,3})%|(\d{1,3})% (?:de desconto|off))",
    "shipping": rf"(?:(?:frete|envio|entrega)(?: de)? {MONEY}|{MONEY} de frete|(?:frete|entrega) gratis)",
    "split": r"(?:(?:divida |parcele |dividir )?em )?([1-9]\d?) (?:parcelas|vezes)(?: sem juros)?",
}


def cents(s):
    whole,_,fraction = s.partition(",")
    return int(whole)*100 + int(fraction.ljust(2,"0"))


def money(n):
    return f"R$ {n//100},{n%100:02}"


@dataclass
class Order:
    items: list = field(default_factory=list)
    options: dict = field(default_factory=dict)

    def explain(self):
        lines = [f"{qty} × {money(price)} = {money(qty*price)}" for qty,price in self.items]
        subtotal = sum(q*p for q,p in self.items)
        lines.append("Subtotal de "+money(subtotal))
        pct = self.options.get("discount",0)
        discount = (subtotal*pct+50)//100
        fee = self.options.get("shipping",0)
        total = subtotal-discount+fee
        if pct:
            lines.append(f"Desconto de {pct}% sobre os produtos, antes do frete, reduz {money(discount)}.")
        if fee:
            lines.append("Frete de "+money(fee))
        lines.append(f"Total de **{money(total)}**.")
        if "budget" in self.options:
            diff = self.options["budget"]-total
            lines.append(("Sobram " if diff>=0 else "Faltam ")+money(abs(diff))+".")
        if "split" in self.options:
            n = self.options["split"]
            base,extra = divmod(total,n)
            amounts = ([f"{extra} × {money(base+1)}"] if extra else [])+[f"{n-extra} × {money(base)}"]
            lines.append("Sem juros, pague "+" e ".join(amounts)+".")
        return "\n\n".join(lines)

    def code(self):
        args = ["itens"]+[f"{name}={self.options[key]}" for key,name in
                [("discount","desconto"),("shipping","frete"),("budget","orcamento"),("split","parcelas")]
                if key in self.options]
        lines = ["# Valores monetários em centavos. Cada item é (quantidade, preço unitário).",
                 f"def compra({', '.join(args)}):",
                 "    total = 0",
                 "    for qtd, preco in itens:",
                 "        if type(qtd) is not int or type(preco) is not int or qtd < 1 or preco < 0:",
                 '            raise ValueError("Item inválido")',
                 "        total += qtd * preco"]
        for name,limit in [("desconto","0 <= desconto <= 100"),("frete","frete >= 0"),
                           ("orcamento","orcamento >= 0"),("parcelas","1 <= parcelas <= 99")]:
            if any(arg.startswith(name+"=") for arg in args):
                lines.extend([f"    if type({name}) is not int or not ({limit}):",
                              f'        raise ValueError("{name} inválido")'])
        if "discount" in self.options:
            lines.append("    total -= (total * desconto + 50) // 100")
        if "shipping" in self.options:
            lines.append("    total += frete")
        lines.append('    resultado = {"total": total}')
        if "budget" in self.options:
            lines.append('    resultado["saldo"] = orcamento - total')
        if "split" in self.options:
            lines.extend(["    base, sobra = divmod(total, parcelas)",
                          '    resultado["parcelas"] = [base + int(i < sobra) for i in range(parcelas)]'])
        lines.extend(["    return resultado","",f"print(compra({self.items!r}))"])
        source = "\n".join(lines)
        ast.parse(source)
        return "A função usa centavos inteiros e aplica o desconto antes do frete quando ambos existem.\n\n~~~python\n"+source+"\n~~~"


def parse(text):
    s = normalize(text)
    if len(s)>650 or not re.search(r"\d",s):
        return None
    s = re.sub(r"\s+"," ",s).replace(", e ",", ").replace(", com ",", ")
    parts = re.split(r"(?:[,;.](?!\d) *)| +(?:e|mais|com) +",s)
    order = Order()
    for part in parts:
        part = part.strip()
        if part in ("quanto sobra","quanto fica","quanto vou pagar","quanto pago","qual o total","quanto falta","cabe no orcamento"):
            continue
        key,confidence = classify(part)
        if key not in RULES or confidence<.65 or key in order.options:
            return None
        match = re.fullmatch(RULES[key],part)
        if not match:
            return None
        args = [value for value in match.groups() if value]
        if key=="item":
            order.items.append((int(args[0]),cents(args[1])))
        elif key in ("discount","split"):
            if int(args[0])>100:
                return None
            order.options[key] = int(args[0])
        else:
            order.options[key] = cents(args[0]) if args else 0
    if not order.options and not re.search(r"reais|r\$|comprei|comprar",s):
        return None
    return order if order.items else None


def reply(text,recent,previous=""):
    clean = normalize(text)
    code = clean in ("agora em python","em python","faz o codigo","me manda o codigo","transforme isso em python")
    explain = clean in ("como chegou nisso","explique a conta","me explica a conta")
    query = recent[-1] if (code or explain) and recent else text
    if code and len(recent)>1 and normalize(query) in ("como chegou nisso","explique a conta","me explica a conta"):
        query = recent[-2]
    direct = re.fullmatch(r"(?:crie|gere|faca|escreva) (?:uma funcao|um codigo|um programa) em python(?: para)?[ :]+(.+)",clean)
    if direct:
        code,query = True,direct[1]
    scenario = re.fullmatch(r"e se (?:o |a )?(frete|desconto) (?:for|fosse|mudar para) (.+)",clean)
    if scenario and recent:
        query = recent[-1]
    if code and len(recent)>1 and normalize(query).startswith("e se "):
        scenario = re.fullmatch(r"e se (?:o |a )?(frete|desconto) (?:for|fosse|mudar para) (.+)",normalize(query))
        if scenario:
            query = recent[-2]
    if re.search(r"\b\d+ [a-z]+ (?:de|a|por) ",normalize(query)):
        try:
            order = parse(query)
        except FileNotFoundError:
            return earlier(text,recent,previous)
        if order:
            if scenario:
                key = "shipping" if scenario[1]=="frete" else "discount"
                clause = scenario[1]+" de "+scenario[2]
                match = re.fullmatch(RULES[key],clause)
                if not match:
                    return None
                if key=="discount" and int(match[1])>100:
                    return None
                order.options[key] = cents(match[1]) if key=="shipping" else int(match[1])
                if code:
                    return order.code()
                return "Simulação com "+clause+".\n\n"+order.explain()
            return order.code() if code else order.explain()
        if re.search(r"\b(frete|desconto|parcelas|orcamento)\b",normalize(query)):
            return None
    return earlier(text,recent,previous)

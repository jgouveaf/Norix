"""Contexto reconstruído por conversa. Sem estado global de usuários."""
import ast
import re
from dataclasses import dataclass, field
from .dialogue import respond, write
from .lab095 import BLOCKS, ROOT

MONEY = r"(?:r\$\s*)?(\d{1,7}(?:,\d{1,2})?)(?: reais)?"
ITEM = r"([a-zà-ú0-9]+(?: [a-zà-ú0-9]+){0,4})"
PROGRAM = {"notas":"Notas de 0 a 10, com média e aprovação a partir de 7.",
           "palavras":"A contagem ignora caixa, pontuação e números.",
           "gastos":"Informe pares de categoria e valor em centavos inteiros."}


def cents(s):
    whole, _, part = s.partition(",")
    return int(whole)*100 + int(part.ljust(2,"0"))


def money(n):
    return f"{n//100},{n%100:02}"


def phrase(key, **values):
    template = write(key, ROOT, 240)
    if not template or set(re.findall(r"\{(\w+)\}",template)) != set(values):
        return None
    return template.format(**values)


@dataclass
class Context:
    budget: int | None = None
    expenses: dict = field(default_factory=dict)
    project: str = ""
    deadline: str = ""
    program: str = ""
    extended: bool = False
    tests: bool = False

    def update(self, raw):
        text = raw.strip().lower().strip("!?. ")
        if len(text)>280:
            return None
        if text in ("esqueça o assunto","começar de novo","zera tudo","mudar de assunto"):
            self.__init__()
            return "reset"
        m = re.fullmatch(r"(?:meu orçamento é(?: de)?|tenho|orçamento(?: de)?|posso gastar até) "+MONEY+r"(?: para gastar)?",text)
        if m:
            self.budget = cents(m[1])
            self.expenses.clear()
            return "saldo"
        m = re.fullmatch(r"(?:gastei|paguei|mais|e mais|também gastei) "+MONEY+r" (?:com|em|de|por) "+ITEM,text)
        if m and self.budget is not None:
            self.expenses[m[2]] = self.expenses.get(m[2],0)+cents(m[1])
            return "saldo"
        m = re.fullmatch(r"(?:corrige|corrija|na verdade,?) "+ITEM+r" (?:para|foi|custou) "+MONEY,text)
        if m and m[1] in self.expenses:
            self.expenses[m[1]] = cents(m[2])
            return "saldo"
        m = re.fullmatch(r"(?:remova|tire|retire) (?:o gasto com )?"+ITEM,text)
        if m and m[1] in self.expenses:
            del self.expenses[m[1]]
            return "saldo"
        m = re.fullmatch(r"(?:meu projeto (?:é|se chama)|o projeto se chama|renomeie o projeto para) ([\wÀ-ú -]{1,40})",text)
        if m:
            if not text.startswith("renomeie"):
                self.deadline = ""
            self.project = raw.strip().strip("!?. ")[m.start(1):]
            return "projeto"
        m = re.fullmatch(r"(?:o prazo é|o prazo mudou para|entrego|mude o prazo para) ([\wÀ-ú /-]{1,32})",text)
        if m and self.project:
            self.deadline = m[1]
            return "prazo"
        if re.match(r"^(?:crie|cria|faça|faz|gere|quero|preciso|escreva|monte)\b",text) and re.search(r"\b(python|programa|script|função|código)\b",text):
            hints = [k for k in PROGRAM if re.search(r"\b"+k+r"\b", text)]
            self.program = ""
            if len(hints)!=1 or re.search(r"\b(csv|banco|arquivo|web|java|interface|não|ponderada|mediana|pdf|excel|javascript|html|pesos|gráfico)\b|\d",text):
                return None
            if hints[0]=="notas" and ("orden" in text or "ranking" in text):
                return None
            self.program = hints[0]
            self.tests = "teste" in text
            self.extended = ("turma" in text if self.program=="notas" else "orden" in text or "ranking" in text)
            return "code"
        if self.program:
            if re.fullmatch(r"(?:agora |e )?(?:adicione|inclua|coloca|coloque|com|crie|acrescente|faça) (?:os |uns )?testes(?: também)?",text):
                self.tests = True
                return "code"
            if self.program=="notas" and re.fullmatch(r"(?:agora |e )?(?:para |inclua |adicione |faça para )?(?:a |uma )?turma(?: inteira)?",text):
                self.extended = True
                return "code"
            if self.program!="notas" and re.fullmatch(r"(?:agora |e )?(?:ordene|ordena|adicione um ranking|mostre o ranking)(?: do maior para o menor| por quantidade)?",text):
                self.extended = True
                return "code"
        return None

    def balance(self, extra=0):
        total = self.budget
        used = sum(self.expenses.values())+extra
        return phrase("saldo" if used<=total else "excesso",total=money(total),usado=money(used),livre=money(abs(total-used)))

    def code(self):
        keys = [self.program]
        if self.extended:
            keys.append("turma" if self.program=="notas" else "ordenar")
        if self.tests:
            keys.append("teste "+self.program)
        blocks = []
        for key in keys:
            code = write(key, ROOT, 240)
            try:
                if ast.dump(ast.parse(code)) != ast.dump(ast.parse(BLOCKS[key])):
                    return None
            except (SyntaxError, ValueError):
                return None
            blocks.append(code)
        return PROGRAM[self.program] + "\n\n~~~python\n" + "\n\n".join(blocks) + "\n~~~"


def reply(prompt, recent, previous=""):
    state = Context()
    for past in recent[-16:]:
        state.update(past)
    action = state.update(prompt)
    text = prompt.strip().lower().strip("!?. ")
    if action=="code":
        return state.code()
    if action=="reset":
        return "Certo. Vamos começar outro assunto."
    if state.project:
        if action=="prazo" or (state.deadline and text in ("quando entrego","qual o prazo","e o prazo","quando é a entrega")):
            return phrase("prazo",nome=state.project,data=state.deadline)
        if action=="projeto" or text in ("qual o nome do projeto","qual é o meu projeto","como se chama meu projeto"):
            return phrase("projeto",nome=state.project)
    if not action and re.fullmatch(r"(?:quanto sobrou|quanto resta|qual o saldo|quanto gastei|qual o saldo atual|e o saldo)",text) and state.budget is None:
        return "Qual era o orçamento inicial e quais gastos devo considerar?"
    if state.budget is not None:
        if action=="saldo" or text in ("quanto sobrou","quanto resta","qual o saldo","qual o saldo atual","quanto ainda posso gastar","e o saldo","quanto gastei"):
            return state.balance()
        if text in ("detalhe os gastos","liste os gastos","onde gastei","mostre os gastos","detalha"):
            return "\n\n".join(filter(None,[phrase("detalhar"),"\n".join(f"- {k}: R$ {money(v)}" for k,v in state.expenses.items()),state.balance()]))
        m = re.fullmatch(r"e se eu gastar (?:mais )?"+MONEY,text)
        if m:
            amount = cents(m[1])
            result = phrase("simular",extra=money(amount),novo=money(sum(state.expenses.values())+amount))
            if result:
                return result+" "+(state.balance(amount) or "")
    # Ao retomar uma conta ou um texto, ignore intervenções sociais curtas.
    if text in ("explica a conta","me explica a conta","como chegou nesse resultado","explique o cálculo"):
        from .dialogue import calculation
        for past in reversed(recent):
            result = calculation(past.strip().lower(),detail=True)
            if result:
                return result
            if past.lower().strip() in ("mudar de assunto","zera tudo","começar de novo","esqueça o assunto"):
                break
    return respond(prompt, previous or (recent[-1] if recent else ""))

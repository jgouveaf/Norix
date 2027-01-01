"""Interpretação por turno. Nunca altera o histórico original nem grava memória."""
import re
from difflib import get_close_matches
from .intent_runtime import classify
from .language import normalize

SHORT = {"qnt":"quanto", "qto":"quanto", "qt":"quanto", "q":"que", "vc":"voce",
         "msm":"mesmo", "dnv":"de novo", "n":"nao", "nn":"nao", "pfv":"por favor",
         "pfvr":"por favor", "d":"de", "pq":"por que", "tb":"tambem", "cm":"como"}
VOCAB = ("projeto", "apelido", "entendi", "explica", "quanto", "sobrou", "orcamento",
         "dinheiro", "novamente", "chamar", "chama", "lembra")
RESET = re.compile(r"(?:vamos )?(?:esque(?:ca|ce) (?:esse |este |o )?(?:assunto|papo|isso)|(?:mudar?|trocar?) de assunto|(?:zera|zere) (?:tudo|o contexto)|outro assunto|comecar de novo|recomecar|deixa (?:isso|esse assunto) pra la)")
PERSON = re.compile(r"(?:(?:eu )?me chamo|meu nome [eé]|(?:pode )?me (?:chame|chama|chamar) de|meu apelido [eé]) ([a-zà-ú]{2,24}(?: [a-zà-ú]{2,24})?)", re.I)
PROJECT = re.compile(r"(?:(?:(?:o )?meu projeto|o projeto|ele) (?:agora )?(?:se chama|chama-se|vai se chamar)|renomeie o projeto para) ([\wÀ-ú -]{1,40})",re.I)


def cleaned(text):
    s = normalize(text)
    if len(s)>180:
        return ""
    words = []
    for word in s.replace(","," ").split():
        if 5 <= len(word) <= 13 and word.isalpha() and word not in VOCAB:
            word = next(iter(get_close_matches(word,VOCAB,n=1,cutoff=.84)),word)
        words.append(SHORT.get(word,word))
    return re.sub(r"(?: por favor| mesmo| ai)+$", "", " ".join(words))


def intent(s):
    if not s:
        return None
    label, score = classify(s, "lab130")
    return label if score >= .60 else None


def reset(text):
    s = cleaned(text)
    return bool(not text.rstrip().endswith("?") and RESET.fullmatch(s) and (intent(s) == "reset" or s in ("zera tudo","comecar de novo")))


def trim(recent):
    for i in reversed(range(len(recent))):
        if reset(recent[i]):
            return recent[i+1:], True
    return recent, False


def identify(text, focus):
    # Nomes são extraídos do original, sem correção ortográfica.
    raw = re.sub(r"^(?:(?:na real|na verdade|agora|mudei de ideia|corrigindo|noryzi|norix)[, ]+)+",
                 "",text.strip().rstrip(".! "),flags=re.I)
    if re.search(r"\b(?:nao|não|nem|talvez|mas|ou|se fosse|e depois)\b",raw,re.I):
        return None
    rename = re.fullmatch(r"(?:troquei|mudei|alterei) o nome (dele|do (?:meu )?projeto) (?:pra|para) ([\wÀ-ú -]{1,40})",raw,re.I)
    if rename and (rename[1].lower() != "dele" or focus == "project"):
        return "project", rename[2]
    person = PERSON.fullmatch(raw)
    if person:
        return "user", person[1].title()
    project = PROJECT.fullmatch(raw)
    if project and (not raw.lower().startswith("ele ") or focus == "project"):
        return "project", project[1]
    return None


def interpret(prompt, recent, cleared=False):
    if len(prompt)>280:
        return None
    s = cleaned(prompt)
    if reset(prompt):
        return "Vamos mudar de assunto. O histórico continua salvo."
    if not recent and re.fullmatch(r"(?:da pra|pode|consegue|voce pode) (?:melhorar isso|deixar isso melhor|corrigir isso|arrumar isso)(?: pra mim)?",s):
        return "O que você quer que eu melhore? Pode colar o texto ou explicar o que quer mudar."
    known = {}
    focus = None
    for turn in recent:
        fact = identify(turn,focus)
        if fact:
            focus,value = fact
            known[focus] = value
        elif cleaned(turn) not in ("ok","obrigado","valeu","beleza"):
            focus = None
    new = identify(prompt,focus)
    if prompt.rstrip().endswith("?") and re.match(r"^(?:o )?meu (?:nome e|projeto se chama) ", s):
        key = "project" if "projeto" in s else "user"
        if key in known:
            return ("O projeto se chama " if key=="project" else "Você se apresentou como ")+known[key]+"."
        return "Ainda não tenho essa informação nesta conversa. Qual nome devo usar?"
    if new and new[0]=="user" and ("user" in known or not s.startswith(("me chamo ","meu nome e ","pode me chamar de "))):
        return f"Vou te chamar de {new[1]}."
    if new and new[0]=="project":
        return f"O projeto se chama {new[1]}."
    if not re.search(r"\b(?:nome|chamo|chamar|apelido|projeto|sobrou|resta|saldo|gastar|entendi|explica|saquei|chama)\b",s):
        return None
    label = intent(s)
    if label == "user" and re.fullmatch(r"(?:e |lembra |qual (?:e |era )?|diz |fala |sabe )?(?:o )?meu (?:nome|apelido)(?: lembra)?|como (?:eu me chamo|me chamo|(?:voce |ce )?vai me chamar)",s):
        if "user" in known:
            return "Você pediu para eu te chamar de "+known["user"]+"."
        if cleared:
            return "Como você prefere que eu te chame agora?"
    if label == "project" and re.fullmatch(r"(?:(?:qual|como|lembra|me diz|fala|e|diz) )?(?:e |era |se chama |chama )?(?:o )?(?:nome d[oe] )?(?:meu |o )?projeto(?: atual)?",s):
        if "project" in known:
            return "O projeto se chama "+known["project"]+"."
        if cleared:
            return "De qual projeto você quer falar agora?"
    if label == "balance" and re.fullmatch(r"(?:e )?(?:quanto ainda posso gastar|quanto (?:me )?(?:sobrou|resta)(?: de dinheiro)?|sobrou quanto|qual (?:e )?(?:o |meu )?saldo)",s):
        from .context095 import reply
        return reply("qual o saldo",recent)
    if label == "explain" and re.fullmatch(r"(?:(?:nao entendi|nao saquei) )?(?:me )?explica(?: de novo| melhor| novamente| a conta| passo a passo)?",s):
        from .dialogue import calculation
        for turn in reversed(recent):
            if cleaned(turn) not in ("ok","valeu","obrigado"):
                return calculation(turn.lower().strip(),detail=True)
    return None

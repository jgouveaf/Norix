"""Recursos locais conservadores. Sem estado global de conversas."""
import re
from fractions import Fraction
from statistics import median
from .intent_runtime import classify
from .language import normalize

PETS = "gato|gata|cachorro|cachorra|cao|cadela|coelho|papagaio"
PREF = "cor|jogo|filme|comida|banda|livro|musica|serie|esporte|fruta|animal|time|prato|personagem"
FIELD = rf"(?:{PETS}|{PREF}|cidade|meta|objetivo)"
FAV = r"(?: favorit[oa]| preferid[oa])?"
VALUE = r"([\wÀ-ú]+(?:[ -][\wÀ-ú]+){0,5})"


def fact(text):
    if "?" in text or len(text)>130:
        return None
    text = re.sub(r"^(?:na verdade|na real|agora)[, ]+", "", text.strip().rstrip(".!"), flags=re.I)
    m = re.fullmatch(rf"(?:eu )?moro em {VALUE}", text, re.I)
    if m:
        return "cidade", m[1]
    m = re.fullmatch(rf"(?:o |a )?m(?:eu|inha) ([\wÀ-ú]+){FAV} (?:é|se chama) {VALUE}", text, re.I)
    if not m or not re.fullmatch(FIELD, normalize(m[1])):
        return None
    key = normalize(m[1])
    if re.fullmatch(PETS, key) and "se chama" not in text.lower():
        return None
    if re.search(r"\b(nao|talvez|ou|mas|se|e|acho|seria|tambem)\b",normalize(m[2])):
        return None
    return key, m[2]


def recall(s, recent):
    q = re.sub(r"^(?:e |vc |voce )+", "", re.sub(r" (?:msm|mesmo)$", "", s))
    m = re.fullmatch(rf"(?:(?:qual|lembra|como|como se|o que eu disse sobre) )?(?:e |chama |o nome d[ao] )?(?:a |o )?m(?:eu|inha) ({FIELD}){FAV}",q)
    key = m[1] if m else None
    for pattern, slot in [(r"(?:em )?que cidade (?:eu )?moro","cidade"),
                          (r"por qual time (?:eu )?torco","time"),
                          (rf"qual ({PREF}) (?:eu )?mais gosto",None)]:
        match = re.fullmatch(pattern,q)
        if match:
            key = slot or match[1]
    if not key:
        return None
    for turn in reversed(recent):
        pair = fact(turn)
        if pair and pair[0] == key:
            return f"Você disse que mora em {pair[1]}." if key=="cidade" else f"Você me contou que é {pair[1]}."
    return None


def numbers(s):
    m = re.fullmatch(r"(?:qual (?:a |o )?|calcule (?:a |o )?|complete (?:a )?|coloque em |ordene em |ordene )?(media|mediana|(?:ordem )?crescente|(?:ordem )?decrescente|(?:proximo (?:numero|termo) da )?sequencia|proximo termo)(?: de)?[: ]+(-?\d{1,8}(?:(?:, | e )-?\d{1,8}){1,49})(?:\? explique)?",s)
    if m:
        op, digits = m.groups()
        items = list(map(int,re.findall(r"-?\d+",digits)))
        if op in ("media","mediana"):
            f = Fraction(sum(items),len(items)) if op=="media" else Fraction(median(items))
            return f"{'Média' if op=='media' else 'Mediana'} = {str(f) if 10 % f.denominator else str(float(f)).removesuffix('.0').replace('.',',')}."
        if "crescente" in op:
            return ", ".join(map(str,sorted(items,reverse="decrescente" in op)))
        if len(items)>=3:
            pairs = list(zip(items,items[1:]))
            diff = {b-a for a,b in pairs}
            if len(diff)==1:
                step = diff.pop()
                return f"Seguindo a diferença constante de {step}, o próximo termo seria {items[-1]+step}."
            if all(a and b%a==0 for a,b in pairs):
                ratios = {b//a for a,b in pairs}
                if len(ratios)==1:
                    r = ratios.pop()
                    return f"Multiplicando cada termo por {r}, o próximo seria {items[-1]*r}."
    m = re.fullmatch(r"(?:tenho |divida |reparta )?(\d{1,8}) [a-z]+(?: igualmente)? (?:entre|para|pra|por) (\d{1,8}) [a-z]+(?: sem partir [a-z]+)?[.?] (?:quant[ao]s? (?:cabe )?(?:pra|para|a) cada(?: um)?)(?: e (?:quant[oa]s? sobra[m]?|qual o resto))?",s)
    if m and int(m[2]):
        q,r=divmod(int(m[1]),int(m[2]))
        return f"Cada um recebe {q}. Resto de {r}. Conferindo, {m[2]} × {q} + {r} = {m[1]}."
    return None


def social(s):
    if len(s)>90 or re.search(r'[?"\d]|\b(?:ele|ela|meu|minha|se|mas|como|porque|pq|escreva|traduza|me ajuda|faca|diz|explica|conte|quero que)\b',s):
        return None
    label,p=classify(s,"lab140")
    if p<.80:
        return None
    if label=="pause" and re.search(r"nao quero (?:mais )?(?:conversar|falar|papo)|quero ficar quiet",s):
        return "Tudo bem. A gente continua quando você quiser."
    if "nao" in s:
        return None
    if label=="listen" and re.search(r"desabafar|me (?:ouve|escuta)|sem conselhos?",s):
        return "Tô aqui pra te ouvir. Pode falar no seu ritmo."
    if label=="celebrate" and re.search(r"passei|consegui|conquistei|deu (?:tudo )?certo|fui aprovad|venci",s):
        return "Aí sim, parabéns! Como foi pra você conseguir isso?"
    if label=="hard" and re.search(r"\b(?:to|estou|ando|me sinto|fiquei)\b",s) and re.search(r"cansad|triste|exaust|esgotad|nervos|preocupad|ansios|pra baixo|desanimad",s):
        return "Poxa, parece que tá pesado pra você. Quer me contar o que aconteceu?"
    return None


def interpret(prompt,recent,facts=None):
    if not prompt.strip() or len(prompt)>320:
        return None
    s = normalize(prompt)
    pair = fact(prompt)
    if pair:
        return f"Entendi, você mora em {pair[1]}." if pair[0]=="cidade" else f"Entendi! {pair[0].capitalize()}: {pair[1]}."
    answer = recall(s,recent)
    if answer:
        return answer
    if not recent and not facts:
        task = re.fullmatch(r"(?:voce pode |vc pode |da pra )?(resume|resumir|traduz|traduzir|melhora|arruma|continua|corrige|faz|fazer)(?: isso| ai| pra mim| igual ao anterior| o segundo| de onde parou| mano| rapidinho| pfv| pfvr| por favor)*",s)
        if task:
            if task[1].startswith("traduz"):
                return "Qual trecho você quer traduzir e para qual idioma?"
            if task[1].startswith("resum"):
                return "Pode mandar o texto que você quer resumir?"
            return "Pode me mostrar o material ou a referência que você quer que eu use?"
        if re.fullmatch(r"qual (?:dos dois|das duas) (?:e )?melhor(?: pra mim)?",s):
            return "Quais são as duas opções e o que mais importa pra você?"
    return numbers(s) or (social(s) if "?" not in prompt else None)

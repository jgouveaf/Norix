import re
import unicodedata


def features(text):
    text = unicodedata.normalize("NFD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"""(['"]).*?\1""", " valor ", text)
    # Mantenha o sinal e a presença dos números, sem usar seus valores.
    text = re.sub(r"\d+", " numero ", text)
    words = re.findall(r"[a-z]+|[+*/\[\]-]", text)
    result = []
    for word in words:
        result.extend([word] * (10 if word in "+-*/" else 2))
        padded = "^" + word + "$"
        result += ["#" + padded[i:i+3] for i in range(len(padded)-2)]
    return result


def normalize(s):
    s = unicodedata.normalize("NFKD", s.casefold())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = " ".join(s.replace("%", " por cento ").split()).strip(" ?!.")
    return re.sub(r"^(?:(?:norix|noryzi|nivulora),? |por favor,? |me diga )+", "", s)

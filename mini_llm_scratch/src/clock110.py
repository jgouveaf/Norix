"""Problemas de relógio em horário civil, com contexto limitado e sem executar ações."""
import re
from dataclasses import dataclass, replace
import json
import math
from functools import lru_cache
from pathlib import Path
from .language import normalize, features


@lru_cache(maxsize=1)
def weights():
    path = Path(__file__).resolve().parents[1]/"outputs/lab110/inference.json"
    return json.loads(path.read_text(encoding="utf8"))


def classify(text):
    data = weights()
    ids = [data["vocab"][w] for w in features(text) if w in data["vocab"]]
    scores = list(data["bias"])
    if ids:
        for k in range(len(scores)):
            scores[k] += sum(data["scores"][i][k] for i in ids) / len(ids)
    peak = max(scores)
    return data["labels"][scores.index(peak)], 1 / sum(math.exp(x - peak) for x in scores)


TIME = r"(?:[01]?\d|2[0-3])(?::[0-5]\d|h(?:[0-5]\d)?)"
MIN = r"\d{1,3} *(?:minutos?|min)"
DUR = rf"(?:{MIN}|\d{{1,2}}h(?:[0-5]\d)?|(?:\d{{1,2}}|uma) horas?(?: e (?:meia|{MIN}))?|meia hora)"
PAUSE = rf"(?: (?:e fiz |com )?(?:uma? )?(?:pausa|intervalo) de (?P<pause>{DUR}))?"
FORMS = {
    "end": rf"(?:se eu )?(?:sai|saio|sair|parti|comecei|iniciei) as (?P<at>{TIME}) (?:e )?(?:levei|levo|levar|demorei|demoro|trabalhei|estudei) (?P<span>{DUR}){PAUSE}(?: (?:que horas|quando) (?:eu )?(?:cheguei|chego|termino|terminei))?",
    "start": rf"(?:preciso|quero|tenho que|pra|para) chegar as (?P<at>{TIME}) (?:e )?(?:levo|demoro|levar) (?P<span>{DUR}){PAUSE}(?: (?:que horas|quando) (?:eu )?(?:devo sair|saio|preciso sair))?",
    "elapsed": rf"(?:quanto tempo (?:passou )?|trabalhei )?(?:(?:das|de) {TIME} (?:ate |ate as |as |a ){TIME}|entre {TIME} e {TIME}){PAUSE}(?: quanto tempo (?:passou|deu))?",
}
WHY = re.compile(r"(?:como (?:voce |vc )?(?:chegou (?:nisso|nesse resultado)|calculou|assim)|por que|pq|(?:me )?(?:mostra|mostre|explica|explique)(?: a conta| o calculo| melhor| os passos)?(?: pra mim)?)")
FIX = re.compile(rf"(?:na verdade |e se |corrigindo |agora )?(?P<what>levei|demorei|levar|demorar|trabalhei|estudei|a pausa foi de|com uma pausa de|com|for) (?P<value>{DUR})")


@dataclass(frozen=True)
class Task:
    kind: str
    at: int
    span: int
    pause: int
    until: int = 0


def minutes(s):
    if not s:
        return 0
    s = s.replace("uma", "1").replace("meia hora", "30 min").replace("meia", "30 min")
    nums = list(map(int, re.findall(r"\d+", s)))
    if "h" not in s and ":" not in s:
        return nums[0]
    return nums[0]*60 + (nums[1] if len(nums)>1 else 0)


NEW_TIME = re.compile(rf"(?:na verdade |e se |corrigindo )?(sai|sair|comecei|chegar|preciso chegar) as ({TIME})")


def clean(text):
    return re.sub(r"[,.] +", " ", normalize(text))


def parse(s):
    if not re.search(TIME, s):
        return None
    kind, score = classify(s)
    if score < .50 or kind not in FORMS:
        return None
    m = re.fullmatch(FORMS[kind], s)
    if not m:
        return None
    pause = minutes(m["pause"])
    if kind == "elapsed":
        at, until = map(minutes, re.findall(TIME, s)[:2])
        return Task(kind, at, (until-at) % 1440, pause, until)
    return Task(kind, minutes(m["at"]), minutes(m["span"]), pause)


def stamp(n):
    day, minute = divmod(n, 1440)
    suffix = {0:"", 1:" do dia seguinte", -1:" do dia anterior"}.get(day, f" ({day:+d} dias)")
    return f"{minute//60:02d}:{minute%60:02d}" + suffix


def duration(n):
    hours, mins = divmod(n, 60)
    return f"{hours}h{mins:02d}" if hours else f"{mins} min"


def solve(t, explain):
    if t.kind == "elapsed":
        if t.at == t.until:
            return "Os horários são iguais. Foi no mesmo dia ou no dia seguinte?"
        if t.pause > t.span:
            return "A pausa é maior que o intervalo inteiro. Qual foi a duração correta?"
        result = t.span - t.pause
        answer = f"Passaram **{duration(result)}**" + (" descontando a pausa." if t.pause else ".")
        trace = f"De {stamp(t.at)} até {stamp(t.at+t.span)} são {t.span} minutos."
        if t.pause:
            trace += f" Descontei {t.pause} minutos de pausa, sobrando {result} minutos."
    else:
        sign = -1 if t.kind == "start" else 1
        total = t.span + t.pause
        result = t.at + sign * total
        answer = ("Você deve sair às " if sign < 0 else "O horário final é ") + f"**{stamp(result)}**."
        trace = f"Somei {t.span} minutos e {t.pause} de pausa. " if t.pause else ""
        trace += f"{stamp(t.at)} {'+' if sign > 0 else '−'} {total} min = {stamp(result)}."
    return answer + ("\n\n" + trace if explain or t.pause else "")


def reply(prompt, recent):
    if len(prompt)>280:
        return None
    s = clean(prompt)
    if not (WHY.fullmatch(s) or NEW_TIME.fullmatch(s) or FIX.fullmatch(s) or s == "sem pausa"):
        task = parse(s)
        return solve(task, False) if task else None
    chain = []
    for text in [s, *(clean(q) for q in reversed(recent[-8:]))]:
        if WHY.fullmatch(text) or NEW_TIME.fullmatch(text) or FIX.fullmatch(text) or text == "sem pausa":
            chain.append(text)
            continue
        task = parse(text)
        if not task:
            return None
        for turn in reversed(chain):
            fix = FIX.fullmatch(turn)
            if changed := NEW_TIME.fullmatch(turn):
                if task.kind == "elapsed" or ("chegar" in changed[1]) != (task.kind == "start"):
                    return None
                task = replace(task, at=minutes(changed[2]))
            elif turn == "sem pausa":
                task = replace(task, pause=0)
            elif fix:
                value = minutes(fix["value"])
                if "pausa" in fix["what"]:
                    task = replace(task, pause=value)
                elif task.kind != "elapsed":
                    task = replace(task, span=value)
                else:
                    return None
            elif turn == s and classify(turn)[0] != "explain":
                return None
        return solve(task, bool(WHY.fullmatch(s)))
    return None

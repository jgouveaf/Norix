"""Roteamento restrito. A verificação é independente da geração."""
import re
from mini_llm_scratch.src.language import normalize


def solve(prompt):
    from mini_llm_scratch.src.lab150 import answer
    if len(prompt)>100:
        return None
    s=normalize(prompt)
    reverse=re.fullmatch(r"inverta a palavra ([a-z]{7})",s)
    compare=re.fullmatch(r"qual o (maior|menor) entre ([1-9]\d) e ([1-9]\d)",s)
    if reverse:
        # Não perder acentos nem capitalização de identificadores.
        if prompt.strip().rstrip("?! .").split()[-1]!=reverse[1]:
            return None
        expected=reverse[1][::-1]
    elif compare:
        op,x,y=compare.groups()
        expected=(max if op=="maior" else min)(x,y)
    else:
        return None
    candidate=answer(prompt)
    if candidate==expected:
        return candidate,"verified"
    return expected,"logic"

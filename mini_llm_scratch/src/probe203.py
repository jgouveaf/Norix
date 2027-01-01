"""Diagnóstico reservado da etapa 3. Não importar no treinamento."""
import random

PEOPLE = "Zelira Távino Mirelu Ruvani Yelmo Dárila Quirino Naiomi Leomar Késia Ítalo Zuleica".split()
ITEMS = "o zentil|a fumera|o calimbo|a navora|o torquímetro|a espátula|o xilofone|a bússola|o diapasão|a catraca|o alicate|a ampulheta".split("|")


def probes():
    rng = random.Random(330)
    rows = []
    for i in range(20):
        a,b,c = rng.sample(PEOPLE,3)
        obj = ITEMS[i%len(ITEMS)]
        for rel,who in [("antes",a),("depois",b)]:
            rows.append(("nomes",f"{a} chegou {rel} de {b} no setor {i}. Quem chegou primeiro?",f"{who} chegou primeiro."))
        for x,y in [("Leo","Bia"),("Bia","Leo")]:
            rows.append(("objetos",f"{x} entregou {obj} para {y} no setor {i}. Quem recebeu {obj}?",f"{y} recebeu {obj}."))
        for x,y in [(a,b),(b,a)]:
            rows.append(("informal",f"ó, {x} passou {obj} pra {y} lá no setor {i}. quem ficou com isso?",f"{y} recebeu {obj}."))
        for x,y in [(b,c),(c,b)]:
            rows.append(("cadeia",f"{a} deu {obj} para {x}. Depois {x} deu {obj} para {y}. Quem ficou com {obj}?",f"{y} ficou com {obj}."))
        for x,y in [(a,c),(c,a)]:
            rows.append(("inferência",f"{b} chegou depois de {x}. {y} chegou depois de {b}. Quem chegou primeiro?",f"{x} chegou primeiro."))
    assert len({q for _,q,_ in rows})==len(rows)
    return rows

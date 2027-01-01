"""Intenções sociais. Exporta a projeção da EmbeddingBag para CPU."""
import json
from pathlib import Path
import torch
from .lab096 import model, train, rows, encode

ROOT = Path(__file__).resolve().parents[1]/"outputs/lab140"
DATA = {
    "celebrate": ("ganhei a bolsa|passei no vestibular|consegui a vaga|terminei meu curso|deu certo enfim|conquistei o prêmio|tô feliz demais|que alegria consegui|fui aprovado|finalmente terminei|venci a competição|deu tudo certo", "passei no concurso", "fui aprovado na seleção|ganhei a disputa"),
    "listen": ("preciso desabafar|só quero falar|me escuta um pouco|só ouve|quero ser ouvido|não quero dicas|só preciso falar|quero desabafar contigo|escuta sem opinar|sem conselhos por favor", "só me escuta", "me deixa desabafar|preciso que me ouça"),
    "hard": ("ando triste|to mal hoje|tô bem cansado|foi um dia difícil|estou exausto|tô esgotada|que dia cansativo|estou frustrado|tô desanimado|tô pra baixo|estou preocupado|me sinto ansiosa|tô nervosa|que dia ruim", "estou bem triste", "to preocupado demais|estou muito cansada"),
    "pause": ("prefiro ficar quieto|não quero falar agora|não quero papo|vou ficar sozinho|não quero mais conversar|me dá um tempo|vamos parar por aqui|preciso de silêncio", "não quero conversar hoje", "prefiro não falar|me deixe quieto"),
    "other": ("traduza a frase|não consegui|não deu certo|escreva sobre tristeza|me faça uma lista|ouvir música|oi|por que estou cansado|explica ansiedade|ganhei quanto|como falar|meu amigo passou|feliz aniversário|crie uma história|não estou triste|o que é felicidade|quero ajuda", "quem conseguiu", "ela ficou feliz|calcule o troco")
}
if __name__ == "__main__":
    train(DATA, ROOT)
    vocab = json.loads((ROOT/"vocab.json").read_text())
    net = model(len(vocab), DATA)
    net.load_state_dict(torch.load(ROOT/"best.pt", map_location="cpu", weights_only=True))
    with torch.inference_mode():
        scores = net[0].weight @ net[1].weight.T
        data = dict(labels=list(DATA), vocab=vocab, scores=scores.tolist(), bias=net[1].bias.tolist())
        test = list(rows(2, DATA))
        print("Teste interno", sum(int(net(torch.tensor([encode(q,vocab)])).argmax()) == i for q,i in test), len(test))
    tmp = ROOT/"inference.tmp"
    tmp.write_text(json.dumps(data), encoding="utf8")
    tmp.replace(ROOT/"inference.json")

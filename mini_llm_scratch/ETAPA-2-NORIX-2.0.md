# Norix 2.0 experimental — ajuste com LoRA

Manter a 1.9. Na configuração testada, o LoRA com prior de Laplace produziu menos cópias totais e mais cópias erradas. Também piorou a precisão e gerou fragmentos. A queda de cópias não demonstra redução de memorização.

|Métrica|1.9 integral|LoRA|LoRA + L1|
|---|---:|---:|---:|
|Parâmetros ajustados|805728|113664|113664|
|Passo selecionado por validação|1350|1500|1350|
|Perda no treino completo|0,07381|0,17109|0,17031|
|Perda de validação|0,07483|0,19238|0,18856|
|Ordem de chegada /48|44|18|20|
|Nomes fora da lista /48|0|0|0|
|Troca de destinatário /48|9|5|1|
|Frase correta ausente do ajuste e validação /29|27|17|11|
|Exatas /173|80|40|32|
|Primeiro nome correto /173|85|45|43|
|Pares inteiros corretos /72|20|0|0|
|Cópias integrais /173|129|142|112|
|Cópias integrais incorretas /173|76|119|91|
|Sobreposição ≥80% entre saídas com trigramas|156/164|162/172|125/148|

Os 96 casos com resposta esperada presente no ajuste favorecem a cópia correta. Nos 77 restantes as cópias caíram ou subiram conforme o grupo. Com nomes novos foram 43, 45 e 42. Nas 29 recombinações foram 2, 7 e 14. O cálculo usa o conjunto das respostas supervisionadas, caixa e pontuação normalizadas. Sobreposição é a fração de trigramas distintos da saída presentes em qualquer resposta de treino. As saídas com menos de três palavras ficam fora desse denominador. Os três modelos responderam a todos os casos.

As 173 perguntas foram excluídas por comparação normalizada com as entradas de treino e validação. São variações sintéticas correlacionadas. Não equivalem a 173 tarefas independentes ou à bateria histórica do app. Avaliação dos pesos com geração gulosa em CPU, até 32 tokens, sem roteador, correção ou Qwen. Uma única semente e orçamento fixo. Não houve ajuste pelos resultados. O diagnóstico não substitui o teste final independente de 200 casos.

## Exemplos reais

“Bruno chegou antes de Ana na oficina 1. Quem chegou primeiro?” A 1.9 respondeu “Bruno chegou primeiro.”, o LoRA puro “Ana chegou primeiro.” e o regularizado “Anaio chegou primeiro.”

“Hoje cedo, Elisa entregou a mochila para Tiago na sala 1. Quem recebeu a mochila?” As respostas foram “Tiago recebeu a mochila.”, “João recebeu a mochila.” e “Encio.”.

## Reprodução

Use a pasta mini_llm_scratch. Os dois adaptadores congelam natural.pt da 1.9 e ajustam todas as camadas lineares, inclusive a saída, com rank 16, alfa 32, dropout 0,05. A penalidade de prior de Laplace é a média absoluta dos elementos de A e B multiplicada por 0 ou 0,01. Sem dispersão. Semente 190, AdamW 0,0015, lotes de 16, 1500 passos, corte de gradiente 1, validação a cada 150 passos. Mesmos 11602 exemplos e 846 de validação. Controle integral histórico best.pt. O script reproduz a sequência de lotes esperada da 1.9, que não registrava o hash dos lotes. As duas variantes LoRA registram hashes. O dropout também difere do ajuste integral. O efeito isolado da penalidade é a comparação entre adaptadores.

~~~powershell
$gpu = 'D:\NEXUS-runtime\image-venv\Scripts\python.exe'
& $gpu -X utf8 -m src.eval_lora200
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_lora200.py tests/test_ablation200.py tests/test_forward.py
& $gpu -X utf8 -m src.lora200 --output outputs/repeticao-stage2
~~~

A avaliação lê outputs/lab200-stage2. O último comando treina uma cópia separada. Em uma instalação nova, omita --output para criar a pasta padrão antes de avaliar. [Saídas e escores](outputs/lab200-stage2/evaluation.json) · [LoRA puro](outputs/lab200-stage2/plain/config.json) · [LoRA regularizado](outputs/lab200-stage2/laplace/config.json). Os artefatos ficam locais. Passaram 13 testes técnicos.

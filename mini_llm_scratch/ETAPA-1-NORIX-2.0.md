# Norix 2.0 experimental — dispersão no pré-treino

Mantive a 1.9 no app. A penalidade reduziu o alinhamento quadrático médio entre embeddings em 34,75%. A perda de validação piorou nas três sementes. Recomendo manter o peso em zero na comparação seguinte.

|Semente|Perda base|Perda com dispersão|Cos² base|Cos² com dispersão|
|---|---:|---:|---:|---:|
|190|4,928504|4,941460|0,0211474|0,0138008|
|191|4,927062|4,927557|0,0212142|0,0136955|
|192|4,932467|4,938337|0,0204566|0,0134913|
|Média|4,929344|4,935785|0,0209394|0,0136626|

A implementação usa uma variante local de regularização geométrica. Normaliza as linhas da tabela de tokens e calcula a média do quadrado do cosseno entre pares distintos. Penaliza também vetores opostos. Usa o produto transposto de dimensões 96 × 96 para evitar uma matriz 2.400 × 2.400. A perda de treino soma à entropia cruzada essa média multiplicada por 96 e por lambda. A validação mede apenas entropia cruzada. Nenhum parâmetro extra.

Cada par começou com pesos e lotes de hashes iguais. Mesmos 805.728 parâmetros, BPE, Machado de Assis, divisão da 1.9, AdamW, 16 sequências por passo e 450 passos. A semente 190 reproduziu as três perdas históricas na precisão publicada. Os pesos do controle diferiram do arquivo histórico em 0,00791% na norma L2 relativa. A causa dessa pequena diferença não foi isolada. A comparação usa os controles treinados agora. Três sementes e uma divisão do mesmo livro são evidência limitada.

Na GTX 1660 Ti o tempo médio do loop foi 10,57 s e 11,26 s respectivamente. O pico de memória de tensores do PyTorch foi 102,26 e 103,18 MB. Não inclui o contexto CUDA. Os 11 testes passaram. Houve um aviso de depreciação de anyio. Sem ajuste supervisionado, avaliação de conversa ou mudança no servidor nesta etapa.

## Reproduzir na pasta mini_llm_scratch

~~~powershell
& 'D:\NEXUS-runtime\image-venv\Scripts\python.exe' -X utf8 -m src.ablation200 --lambda-dispersion 0.01 --seeds 190 191 192 --output outputs/repeticao200
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_ablation200.py tests/test_forward.py
~~~

Use uma pasta nova por execução. Peso zero executa só o controle. Os arquivos originais outputs/lab190/config.json, outputs/lab180 e outputs/pg54829.txt precisam estar presentes. [Medições locais](outputs/lab200-stage1/report.json) e [diff](etapa1.diff).

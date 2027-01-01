# Norix 2.0 experimental — etapa 3

[Comparação das 373 perguntas, saídas e critérios](RESULTADOS-203.md)

Mantive a 1.9 em produção. O ajuste integral do MiniGPT partiu de lab190/natural.pt com o mesmo BPE, sem Qwen, LoRA ou dispersão. Foram 44.151 exemplos de ajuste, dos quais 11.602 da 1.9. Acrescentei nomes e objetos sintéticos, inversões de papéis, paráfrases, perguntas com suposições falsas e correções, transferências sucessivas com explicações curtas e algumas associações criativas. A resposta criativa não recebeu avaliação independente nesta etapa. O vocabulário reservado foi verificado contra o ajuste e as validações, sem garantia de ausência no livro do pré-treino.

A seleção usou a média das perdas em 846 exemplos de validação históricos e 1.409 adicionais. A cada 300 passos foi salvo o melhor. A perda histórica final de 0,11552 supera os 0,07483 da 1.9. Em 1.500 passos a etapa 3 fez 64/173, abaixo dos 80 da 1.9. Após 3.000 passos, 104/173. Apenas uma semente. Sem repetir a receita antiga por 3.000 passos, não podemos atribuir o ganho só aos dados. Foram 96,7 s de loop e 91,62 MB de pico em tensores CUDA.

O maior avanço foi identificar quem recebeu um objeto conhecido, de 9 para 31 em 48. Em ordem de chegada com nomes conhecidos houve queda de 44 para 43. Uma das 29 recombinações do teste antigo passou a ter resposta no ajuste, caso 163. Ambas acertaram esse caso. Os acertos inéditos nesse subgrupo continuam em 27 para a nova versão.

Nas 200 perguntas reservadas a versão experimental acertou somente 3, sempre com a resposta “Zelira chegou primeiro.”. Nenhum par teve os dois lados corretos. Nos casos 334 e 335 a resposta não mudou ao inverter antes e depois. Nos 40 casos de objetos o primeiro nome estava correto em 21, mas nenhuma frase inteira estava correta. Os itens de inferência também exigem reproduzir nomes novos, por isso o zero não isola raciocínio de erro de escrita. As menores taxas de cópia também incluem respostas malformadas.

Próximo experimento sugerido: testar a reprodução literal de um único nome ou objeto do pedido antes de medir a escolha entre alternativas. Separar a avaliação de seleção da de escrita. Usar outros itens reservados no próximo teste.

## Reprodução em mini_llm_scratch

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_stage203.py tests/test_forward.py tests/test_lora200.py tests/test_ablation200.py
.\.venv\Scripts\python.exe -X utf8 -m src.eval203
.\.venv\Scripts\python.exe -X utf8 -m src.report203
& 'D:\NEXUS-runtime\image-venv\Scripts\python.exe' -X utf8 -m src.stage203 --output outputs/repeticao-stage3
~~~

Os 16 testes passaram. O comando de treino cria uma cópia separada. Para reproduzir do início com os artefatos da 1.9 e sem outputs/lab200-stage3, execute primeiro o treino sem --output. A avaliação usa essa pasta padrão e espera o checkpoint do passo 1.500. [Configuração e perdas](outputs/lab200-stage3/config.json) e [respostas brutas](outputs/lab200-stage3/evaluation.json) ficam no disco local.

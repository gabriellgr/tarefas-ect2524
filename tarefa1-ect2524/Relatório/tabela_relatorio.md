# Relatório: O Problema do Caixeiro Viajante (TSP)

## Passo 5 - Tabela de Resultados

| Instância | Cidades (n) | Formulação | Solver | LB | UB | GAP | Tempo (s) | Status |
|-----------|-------------|------------|--------|----|----|-----|-----------|--------|
| berlin52  | 52          | MTZ        | HiGHS  | 7542| 7542| 0.00% | 8.80      | solved |
| berlin52  | 52          | MCF        | HiGHS  | 7542| 7542| 0.00% | 29.12     | solved |
| kroA100   | 100         | MTZ        | HiGHS  | -   | -   | -     | 1800.71   | limit (sem sol.) |
| kroA100   | 100         | MCF        | HiGHS  | -   | -   | -     | -         | impraticável |
| ch150     | 150         | MTZ        | HiGHS  | -   | -   | -     | 1800.99   | limit (sem sol.) |
| ch150     | 150         | MCF        | HiGHS  | -   | -   | -     | -         | impraticável |
| kroA200   | 200         | MTZ        | HiGHS  | -   | -   | -     | 1800.72   | limit (sem sol.) |
| kroA200   | 200         | MCF        | HiGHS  | -   | -   | -     | -         | impraticável |

### Notas de Execução (Combinações Impraticáveis)
- **kroA100 (MCF)**: Impraticável. Resolução complexa que ultrapassa o tempo viável e a capacidade do hardware local, travando o progresso da árvore.
- **ch150 (MCF)**: Impraticável. Esgotamento da memória RAM física, travando o processo a ponto de ignorar o limite de tempo do solver.
- **kroA200 (MCF)**: Impraticável. Como a formulação cresce em O(n³) e a de 150 cidades falhou por estouro de memória, a instância de 200 cidades (8 milhões de variáveis) foi declarada inviável por hardware.

## Passo 6 - Análise

Os resultados do experimento apresenta exatamente a teoria entre formulações fracas e fortes para o Problema do Caixeiro Viajante. O desempenho da MTZ mostra a fragilidade do seu limitante inferior: na instância menor (`berlin52`), ela resolveu rapidamente o problema até o ótimo (GAP = 0%) em apenas 8.80 segundos, cravando o custo de `7542`, valor que coincide com o ótimo conhecido na literatura da TSPLIB. No entanto, conforme as instâncias cresceram (`kroA100`, `ch150` e `kroA200`), o GAP não apenas estagnou, como a formulação não conseguiu sequer encontrar uma solução viável inteira dentro do limite de 30 minutos. Esse comportamento confirma a teoria sobre o limitante da MTZ. Como a formulação gera um poliedro de soluções fraco, o algoritmo perde a capacidade de podar os ramos subótimos da árvore de decisão, tornando a resolução insustentável para grandes instâncias.

Por outro lado, o problema da formulação de Fluxo Multi-Produto (MCF) ficou visivel na infraestrutura de hardware. A partir de 100 nós, a MCF tornou-se completamente impraticável no ambiente de teste. O caso da `ch150`, por exemplo, demandou a alocação de mais de 3,3 milhões de variáveis, esgotando completamente a memória física disponível, travando por completo a resolução do nó raiz a ponto de a execução ter que ser abortada. Esse fenômeno demonstra o peso do crescimento espacial $O(n³)$ do número de variáveis de fluxo. Na única instância em que ambas terminaram (`berlin52`), a MCF exigiu mais tempo de resolução (29.12s contra 8.80s da MTZ) apenas por conta do enorme custo computacional de iterar sua pesada matriz no nó raiz, apesar de possuir uma fronteira poliedral mais forte. Vale ressaltar que os testes utilizaram exclusivamente o solver *open-source* HiGHS, não sendo possível comparar se um outro solver seria capaz de contornar o gargalo do Simplex inicial das grandes instâncias da MCF.

O compromisso entre uma formulação compacta e fraca (MTZ) contra uma forte e imensa (MCF) dominou os resultados. Em uma situação prática, optaríamos pela MCF exclusivamente para instâncias pequenas, onde a máquina suporta criar o modelo na RAM e a força da formulação acelera o fechamento do GAP. Para instâncias maiores, onde a memória é o gargalo, optaríamos pela MTZ, aceitando o custo de um tempo de resolução exponencialmente maior, mas garantindo que o programa sequer consiga ser carregado na memória sem explodir a arquitetura da máquina.

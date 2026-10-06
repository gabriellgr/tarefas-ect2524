# Relatório — Aula 6: Complexidade, P versus NP e Heurísticas
**Disciplina:** ECT2524 — Introdução à Otimização
**Problema:** Caixeiro-Viajante (TSP) — Heurísticas Construtivas

---

## 1. Tabela de Resultados

| Instância | Cidades ($n$) | Ótimo conhecido | NN Cidade 1 — Custo | NN Cidade 1 — GAP | NN Cidade 1 — Tempo (s) | NN Multi-start — Custo | NN Multi-start — GAP | NN Multi-start — Tempo (s) | Aleatória — Custo Médio | Aleatória — Desvio Padrão | Aleatória — Melhor Custo | Aleatória — GAP (Melhor) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| berlin52 | 52 | 7542 | 8980 | 19.07% | 0.0005 | 8181 | 8.47% | 0.0198 | 29822.3 | 1866.2 | 25860 | 242.88% |
| kroA100 | 100 | 21282 | 27807 | 30.66% | 0.0019 | 24698 | 16.05% | 0.1798 | 168931.3 | 7334.9 | 155458 | 630.47% |
| ch150 | 150 | 6528 | 8191 | 25.47% | 0.0060 | 7113 | 8.96% | 0.8761 | 54010.7 | 1529.4 | 51078 | 682.44% |
| kroA200 | 200 | 29368 | 35859 | 22.10% | 0.0137 | 34543 | 17.62% | 2.7036 | 338205.0 | 12867.3 | 314985 | 972.54% |

---

## 2. Ambiente Computacional

Os experimentos computacionais foram realizados em ambiente sequencial dedicado (1 thread) para assegurar comparabilidade com os tempos das formulações exatas avaliadas na Aula 5:

* **Processador:** 12th Gen Intel® Core™ i5-12450HX
* **Memória RAM:** 16 GiB
* **Sistema Operacional:** Arch Linux (Kernel 6.x / 7.x, 64-bit)
* **Linguagem e Versão:** Python 3.12
* **Bibliotecas utilizadas:** Módulos nativos da Standard Library (`math`, `random`, `time`)
* **Solver de referência (Aula 5):** HiGHS (via API amplpy), configurado com limite de tempo de 1800 s e execução estritamente sequencial (`threads=1`)
* **Paralelismo:** 1 thread (execução estritamente mono-thread)

---

## 3. Análise dos Resultados

Ao confrontar o Upper Bound (UB) produzido pelas heurísticas construtivas com os resultados exatos do solver da Aula 5 (formulações MTZ e MCF), constata-se o clássico *trade-off* entre qualidade da solução e custo computacional. Enquanto o solver, sob as formulações MTZ e MCF (quando viáveis), busca convergir para o ótimo global com GAP nulo ou fornece um UB de alta qualidade comprovada, as heurísticas construtivas operam com GAPs consideravelmente mais elevados. O Vizinho Mais Próximo com partida fixa obteve desvios entre 19,07% e 30,66%, e a variante multi-start alcançou entre 8,47% e 17,62%. Por outro lado, a construção aleatória provou-se totalmente inviável sob o aspecto qualitativo, apresentando GAPs que escalaram de 242,88% até 972,54%, explicitando que a ausência de um critério guloso de conectividade torna as soluções aleatórias ordens de magnitude piores que o UB obtido pelos modelos matemáticos exatos.

A comparação entre o Vizinho Mais Próximo partindo unicamente da cidade 1 e a variante multi-start demonstra com clareza que o custo extra de iterar $n$ vezes compensa amplamente na prática. Na avaliação do grupo, a melhora na qualidade da rota é substancial: o GAP caiu de 19,07% para 8,47% no `berlin52` e de 25,47% para 8,96% no `ch150`. Esse ganho expressivo de eficiência de rota exigiu um acréscimo temporal irrisório para a escala humana — na maior instância avaliada (`kroA200`), o tempo total de execução foi de apenas 2,70 segundos. Como o método multi-start neutraliza a miopia de uma escolha inicial arbitrária e gera rotas muito mais competitivas em frações de segundo, sua adoção é amplamente vantajosa frente ao NN de partida única.

A análise estatística da heurística aleatória explicita a topologia desfavorável do espaço de busca combinatório do TSP. O desvio-padrão amostral obtido (por exemplo, 12.867 no `kroA200` para uma média de 338.205) demonstra que as soluções aleatórias estão fortemente concentradas em uma região de péssima qualidade, onde a dispersão em torno da média é relativamente estreita. A distância colossal entre o custo médio aleatório e o ótimo conhecido evidencia que a probabilidade de encontrar uma boa permutação por mera casualidade no universo de $\frac{(n-1)!}{2}$ ciclos hamiltonianos é desprezível. Assim, constata-se que a qualidade não depende de "sorte" prática: mesmo a melhor amostra obtida em 30 execuções independentes (`314.985` no `kroA200`) permaneceu quase dez vezes pior que o ótimo global (`29.368`).

Por fim, a discrepância na ordem de grandeza temporal entre as abordagens ilustra com precisão os cenários práticos de aplicação de cada paradigma. Enquanto as formulações exatas da Aula 5 demandaram dezenas de segundos a centenas de segundos (com a formulação MCF tornando-se inviável computacionalmente por excesso de restrições de fluxo nas instâncias maiores), as heurísticas construtivas resolveram todas as instâncias em milissegundos ou poucos segundos. Na prática, solvers exatos como HiGHS (com MTZ/MCF) justificam-se quando a garantia matemática de otimalidade é mandatória e há janelas de tempo confortáveis para processamento offline. Em contrapartida, heurísticas construtivas — especialmente o NN Multi-start — são indispensáveis em operações em tempo real, logística dinâmica ou como *warm-start* para alimentar métodos de refinamento local (*2-opt*, *3-opt*) e acelerar o corte em algoritmos de *Branch-and-Bound*.

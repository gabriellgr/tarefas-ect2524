# Relatório — Projeto Final (Unidade 2): Metaheurística para o TSP

**Disciplina:** ECT2524 — Introdução à Otimização (UFRN)
**Projeto:** Opção 1 — Metaheurística para o Problema do Caixeiro Viajante (TSP)
**Integrante:** Gabriell Gregório de Oliveira
**Entrega:** 11/12/2026

---

## 1. Descrição do problema

O Problema do Caixeiro Viajante (TSP) consiste em encontrar o
circuito hamiltoniano de menor custo que visita cada cidade
exatamente uma vez e retorna à cidade de origem. O custo de um
circuito é a soma das distâncias entre cidades consecutivas da
rota. O TSP é NP-difícil: o número de rotas possíveis cresce
fatorialmente com o número de cidades, o que inviabiliza a
enumeração exata em instâncias grandes e justifica o uso de
metaheurísticas, que buscam soluções de boa qualidade em tempo
computacional aceitável, sem garantia de otimalidade.

A motivação prática é a mesma das tarefas anteriores da
disciplina: rotas de entrega, logística e planejamento de
percursos, em que uma rota poucos por cento mais curta representa
economia real de tempo e combustível.

Este projeto dá continuidade às Aulas 6 e 7: na Aula 6 foram
implementadas heurísticas construtivas (Vizinho Mais Próximo com
partida fixa, multi-start e construção aleatória) e na Aula 7 a
busca local 2-opt. O método aqui implementado — Busca Local
Iterada (ILS) — usa exatamente essas duas peças como base e
acrescenta um mecanismo de perturbação para escapar de ótimos
locais.

## 2. A metaheurística implementada: Busca Local Iterada (ILS)

### 2.1 Por que o ILS

O 2-opt sozinho para no primeiro ótimo local que encontra: a
partir dali, nenhum movimento 2-opt melhora a rota, mas pode
existir uma rota melhor em outra região do espaço de busca. O
ILS resolve isso repetindo o ciclo *perturbar → buscar local*:
a perturbação empurra a rota para fora do ótimo local, a busca
local a leva ao ótimo local mais próximo da nova região, e o
melhor resultado é guardado. Foi escolhido por três motivos:
(1) reaproveita diretamente o código das Aulas 6 e 7, já
validado; (2) tem poucos parâmetros e comportamento
interpretável; (3) a perturbação double-bridge é o operador
clássico da literatura de TSP para ILS.

### 2.2 Representação da solução

Uma solução é uma permutação das cidades numeradas de 1 a $n$,
por exemplo `[1, 5, 3, ..., 2]`, interpretada como o circuito
$1 \to 5 \to 3 \to \dots \to 2 \to 1$. O custo é a soma das
distâncias euclidianas arredondadas para o inteiro mais próximo
(ver Seção 3), incluindo o retorno à cidade inicial.

### 2.3 Vizinhança e operadores

- **Vizinhança 2-opt:** remover duas arestas do circuito e
  reconectar os dois segmentos resultantes na ordem inversa.
  Um movimento 2-opt é avaliado pelo delta de custo
  $d(a,c) + d(b,d) - d(a,b) - d(c,d)$, sem recalcular a rota
  inteira. A busca local usa a estratégia **primeira
  aprimorante** (mesma da Aula 7): aplica o primeiro movimento
  de melhora encontrado e recomeça a varredura, até que nenhum
  movimento 2-opt melhore a rota (ótimo local).
- **Perturbação — double-bridge (4-opt):** escolhe 4 pontos de
  corte aleatórios na rota, divide-a em 5 segmentos e os
  reconecta na ordem A + D + C + B + E. É uma perturbação
  forte o bastante para sair do ótimo local e fraca o bastante
  para preservar grande parte da estrutura da boa rota. Um
  único movimento 2-opt não consegue desfazer um double-bridge,
  o que garante que a busca realmente muda de região.

### 2.4 Geração da solução inicial

A solução inicial de cada execução é a melhor rota do Vizinho
Mais Próximo multi-start (NN aplicado a partir de cada uma das
$n$ cidades, ficando com a de menor custo), refinada pelo 2-opt.
Ela é **determinística** — idêntica em todas as 10 réplicas de
uma instância. A aleatoriedade do método está apenas nas
perturbações double-bridge, controladas pela semente de cada
réplica. Custos iniciais (após NN multi-start + 2-opt):

| Instância | Custo inicial | Gap inicial |
| :--- | :---: | :---: |
| berlin52 | 7863 | 4,26% |
| kroA100 | 21733 | 2,12% |
| ch150 | 6769 | 3,69% |
| kroA200 | 31277 | 6,49% |

### 2.5 Critério de aceitação

Após cada perturbação + 2-opt, a nova rota é aceita como rota
corrente se o seu custo for **menor ou igual** ao da rota
corrente (aceitar empates ajuda a atravessar platôs). A melhor
rota encontrada em toda a execução é sempre guardada e é o
resultado final da réplica. Se não houver melhora por 30
iterações consecutivas, a perturbação passa a ser aplicada sobre
a **melhor** rota (em vez da corrente), como forma de
diversificação a partir do melhor ponto conhecido.

### 2.6 Critério de parada e justificativa

O critério de parada é um **número fixo de iterações ILS por
execução**, definido antes dos experimentos:

| Instância | Iterações ILS |
| :--- | :---: |
| berlin52 | 300 |
| kroA100 | 200 |
| ch150 | 150 |
| kroA200 | 120 |

A justificativa é o custo computacional: cada iteração inclui
uma busca local 2-opt de custo $O(n^2)$, de modo que o tempo
por iteração cresce com $n$. O orçamento decrescente equilibra
o tempo total entre as instâncias (cerca de 0,8 s por réplica
em berlin52 e 9,5 s em kroA200), mantendo o experimento
completo em pouco mais de 3 minutos. Um critério por tempo
máximo foi descartado porque tornaria os resultados dependentes
da carga da máquina no momento da execução; um critério por
iterações sem melhora foi descartado como parada principal
porque o limite de 30 iterações já cumpre esse papel como
mecanismo de reinício, e não como parada.

## 3. Instâncias utilizadas

Arquivos `.tsp` da TSPLIB (Reinelt, Heidelberg), já presentes
em `data/` do repositório, com coordenadas euclidianas
(`EUC_2D`); as distâncias são calculadas como a distância
euclidiana arredondada para o inteiro mais próximo, exatamente
como nas Aulas 6 e 7.

| Instância | $n$ (cidades) | Ótimo conhecido | Origem |
| :--- | :---: | :---: | :--- |
| berlin52 | 52 | 7542 | 52 locais em Berlim |
| kroA100 | 100 | 21282 | TSPLIB (Krolak) |
| ch150 | 150 | 6528 | TSPLIB (Churritz) |
| kroA200 | 200 | 29368 | TSPLIB (Krolak) |

## 4. Protocolo experimental

- **Réplicas:** 10 execuções por instância.
- **Sementes:** fixas, de 1 a 10, uma por réplica. A semente
  controla apenas os cortes aleatórios do double-bridge
  (a solução inicial é determinística). Fixar as sementes
  garante que qualquer pessoa que rode o código obtenha
  exatamente os mesmos resultados.
- **Parâmetros (fixados antes dos experimentos, sem ajuste
  observando os resultados):**

| Parâmetro | Valor |
| :--- | :--- |
| Sementes | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| Iterações ILS | 300 / 200 / 150 / 120 (berlin52 / kroA100 / ch150 / kroA200) |
| Perturbação | 1 double-bridge por iteração |
| Limite sem melhora (reinício a partir do melhor) | 30 iterações |
| Aceitação | custo novo ≤ custo corrente |
| Solução inicial | NN multi-start + 2-opt |
| Busca local | 2-opt primeira aprimorante |

- **Métricas por instância:** melhor valor (Best), média dos
  valores finais, desvio padrão (amostral), tempo médio de
  execução e gap em relação ao ótimo conhecido,
  $\text{gap} = \frac{UB - \text{ótimo}}{\text{ótimo}} \times 100$.
- **Reprodução:** `cd projeto-final/codigo && python3 main.py`.
  Os resultados por réplica são gravados em
  `projeto-final/resultados/resultados.csv` e
  `resultados.json` (incluindo as melhores rotas).

### 4.1 Especificações da máquina utilizada

Os experimentos foram executados nesta máquina, em um único
núcleo (execução estritamente sequencial, 1 thread):

- **Processador:** AMD EPYC 9D25 (4 vCPUs disponíveis)
- **Memória RAM:** 7,8 GiB
- **Sistema operacional:** Linux, kernel 7.0.0-56-generic, 64-bit
- **Linguagem:** Python 3.12.3, apenas biblioteca padrão
  (`math`, `random`, `time`, `os`, `json`, `statistics`, `csv`, `sys`)
- **Paralelismo:** 1 thread

## 5. Tabela de resultados

Tempo total do experimento completo (40 execuções): **3 min 7 s**.

| Instância | $n$ | Ótimo | Melhor (Best) | Média | Desvio padrão | Tempo médio (s) | Gap do melhor |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| berlin52 | 52 | 7542 | **7542** | 7564,7 | 55,5 | 0,83 | **0,00%** |
| kroA100 | 100 | 21282 | **21292** | 21338,8 | 46,8 | 3,22 | **0,05%** |
| ch150 | 150 | 6528 | **6558** | 6605,3 | 32,8 | 5,22 | **0,46%** |
| kroA200 | 200 | 29368 | **29964** | 30218,5 | 251,2 | 9,47 | **2,03%** |

Resultados por réplica (custo final de cada semente 1–10):

| Instância | Custos por réplica |
| :--- | :--- |
| berlin52 | 7542, 7715, 7542, 7542, 7542, 7596, 7542, 7542, 7542, 7542 |
| kroA100 | 21379, 21353, 21292, 21292, 21292, 21389, 21406, 21378, 21292, 21315 |
| ch150 | 6580, 6636, 6614, 6652, 6588, 6649, 6616, 6578, 6558, 6582 |
| kroA200 | 30224, 30802, 30483, 29994, 30091, 30172, 30160, 30075, 29964, 30220 |

## 6. Análise dos resultados

### 6.1 Qualidade das soluções (gap)

O ILS atingiu o **ótimo conhecido em berlin52** (7542, gap
0,00%) em 8 das 10 réplicas, e ficou a apenas 10 unidades do
ótimo em kroA100 (21292 contra 21282, gap 0,05%). Em ch150 o
gap do melhor foi de 0,46% (6558 contra 6528) e em kroA200 de
2,03% (29964 contra 29368). O gap cresce com o tamanho da
instância, o que era esperado: o espaço de busca cresce
fatorialmente com $n$, enquanto o orçamento de iterações ILS
foi reduzido nas instâncias maiores para manter o tempo
sob controle. Mesmo assim, o gap médio ficou abaixo de 3% em
todas as instâncias (0,30% em berlin52; 0,27% em kroA100;
1,18% em ch150; 2,90% em kroA200).

### 6.2 Ganho em relação ao ponto de partida

Comparando com a solução inicial (NN multi-start + 2-opt, a
mesma da Aula 7), o ILS melhorou o custo em todas as
instâncias: de 7863 para 7542 em berlin52 (−4,08%), de 21733
para 21292 em kroA100 (−2,03%), de 6769 para 6558 em ch150
(−3,12%) e de 31277 para 29964 em kroA200 (−4,20%). Isso
mostra que a perturbação double-bridge realmente tira a busca
dos ótimos locais do 2-opt — o ganho não veio de mais tempo
de busca local, e sim de explorar outras regiões do espaço.

### 6.3 Estabilidade entre réplicas

O desvio padrão foi pequeno nas três primeiras instâncias
(55,5 em berlin52; 46,8 em kroA100; 32,8 em ch150), ou seja,
o método é estável: quase todas as réplicas chegam perto do
mesmo custo. A exceção é kroA200, com desvio padrão de 251,2
e amplitude de 29964 a 30802 entre réplicas. Nessa instância
o espaço de busca é muito maior, o orçamento de iterações é
o menor (120) e o resultado final depende mais dos cortes
aleatórios do double-bridge. É também a instância em que o
gap do melhor (2,03%) mais se distancia do gap médio (2,90%),
o que indica que nem todas as réplicas convergem para a
mesma região.

### 6.4 Desempenho computacional

O tempo médio por réplica cresce aproximadamente com $n^2$,
como previsto pelo custo do 2-opt: 0,83 s (berlin52), 3,22 s
(kroA100), 5,22 s (ch150) e 9,47 s (kroA200). O experimento
completo levou 3 min 7 s em Python puro, sem nenhuma
biblioteca externa e em um único núcleo. Para efeito de
comparação, as heurísticas construtivas da Aula 6 levavam
menos de 3 s mesmo na maior instância, mas com gaps de 8% a
18%; o ILS troca alguns segundos por uma redução do gap para
0% a 2%.

### 6.5 Dificuldades encontradas

1. **Diversidade limitada da solução inicial:** como o NN
   multi-start é determinístico, todas as réplicas partem do
   mesmo ótimo local do 2-opt; a diversidade vem apenas das
   perturbações. Em kroA200 isso se refletiu na maior
   dispersão entre réplicas.
2. **Orçamento de iterações em kroA200:** com 120 iterações,
   algumas réplicas (por exemplo, a semente 2, custo 30802)
   claramente não tiveram tempo de convergir para a região
   das melhores rotas. Aumentar o orçamento nessa instância
   é o ajuste mais direto para reduzir o gap.
3. **Custo do 2-opt em Python puro:** a busca local
   primeira aprimorante revarre a vizinhança a cada melhora;
   em $n = 200$ isso domina o tempo de execução. Uma
   implementação com avaliação por delta em toda a vizinhança
   (melhor aprimorante com lista de candidatos) poderia
   acelerar, mas mudaria o comportamento validado na Aula 7.

## 7. Contribuições e limitações

**Contribuições:** implementação em Python puro, sem
dependências externas, de um ILS completo para o TSP,
reaproveitando e validando o trabalho das Aulas 6 e 7;
protocolo experimental reprodutível (10 réplicas, sementes
fixas, parâmetros documentados); resultados com gap de 0% a
2,03% nas quatro instâncias da TSPLIB em pouco mais de
3 minutos.

**Limitações:** o método foi avaliado apenas nas quatro
instâncias exigidas; o orçamento de iterações foi fixado por
instância e não foi calibrado por busca de parâmetros; a
solução inicial determinística limita a diversidade entre
réplicas; não há comparação com outras metaheurísticas
(Simulated Annealing, GRASP, Algoritmos Genéticos) no mesmo
protocolo — essa comparação fica como trabalho futuro, assim
como aumentar o orçamento de iterações em kroA200 e testar
perturbações alternativas (por exemplo, 3-opt aleatório).

---

*Código: `projeto-final/codigo/main.py` — Resultados por réplica:
`projeto-final/resultados/resultados.csv` e `resultados.json`.*

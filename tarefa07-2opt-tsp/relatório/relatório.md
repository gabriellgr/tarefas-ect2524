# Relatório — Aula 7: Busca Local e Vizinhança
**Disciplina:** ECT2524 — Introdução à Otimização
**Problema:** Caixeiro-Viajante (TSP) — Busca Local 2-opt

---

## 1. Tabela de Resultados

### Tabela Principal (Passo 4)

A tabela a seguir apresenta os resultados da aplicação da busca local 2-opt (estratégia primeira aprimorante com reinício por tamanho de bloco $k$) sobre as soluções iniciais geradas pelas três heurísticas construtivas da Aula 6. Para a heurística Aleatória, os valores numéricos correspondem à média aritmética de 30 execuções independentes.

| Instância | $n$ | Ótimo | Heurística | Custo inicial | GAP inicial | Custo após 2-opt | GAP após 2-opt | Melhoria (%) | Inversões feitas | Tempo do 2-opt (s) |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| berlin52 | 52 | 7542 | NN cidade 1 | 8980 | 19.07% | 8138 | 7.90% | 9.38% | 15 | 0.0012 |
| berlin52 | 52 | 7542 | NN multi-start | 8181 | 8.47% | 7863 | 4.26% | 3.89% | 8 | 0.0018 |
| berlin52 | 52 | 7542 | Aleatória | 29822.3 | 295.42% | 8402.5 | 11.41% | 71.72% | 182.6 | 0.0052 |
| kroA100 | 100 | 21282 | NN cidade 1 | 27807 | 30.66% | 23190 | 8.97% | 16.60% | 40 | 0.0053 |
| kroA100 | 100 | 21282 | NN multi-start | 24698 | 16.05% | 21733 | 2.12% | 12.01% | 24 | 0.0074 |
| kroA100 | 100 | 21282 | Aleatória | 168931.3 | 693.78% | 23831.1 | 11.98% | 85.87% | 457.1 | 0.0393 |
| ch150 | 150 | 6528 | NN cidade 1 | 8191 | 25.47% | 7112 | 8.95% | 13.17% | 59 | 0.0233 |
| ch150 | 150 | 6528 | NN multi-start | 7113 | 8.96% | 6769 | 3.69% | 4.84% | 21 | 0.0060 |
| ch150 | 150 | 6528 | Aleatória | 54010.7 | 727.37% | 7398.4 | 13.33% | 86.29% | 711.0 | 0.1012 |
| kroA200 | 200 | 29368 | NN cidade 1 | 35859 | 22.10% | 30800 | 4.88% | 14.11% | 95 | 0.0513 |
| kroA200 | 200 | 29368 | NN multi-start | 34543 | 17.62% | 31277 | 6.50% | 9.45% | 42 | 0.0148 |
| kroA200 | 200 | 29368 | Aleatória | 338205.0 | 1051.61% | 33193.3 | 13.03% | 90.17% | 1099.6 | 0.2780 |

---

### Tabela Auxiliar — Heurística Aleatória com 2-opt

Distribuição estatística amostral antes e depois da busca local 2-opt sobre as 30 rotas aleatórias independentes geradas com seeds de 1 a 30:

| Instância | Ótimo | Antes: média | Antes: desvio-padrão | Antes: melhor | GAP do melhor (antes) | Depois: média | Depois: desvio-padrão | Depois: melhor | GAP do melhor (depois) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| berlin52 | 7542 | 29822.3 | 1866.2 | 25860 | 242.88% | 8402.5 | 270.0 | 7937 | 5.24% |
| kroA100 | 21282 | 168931.3 | 7334.9 | 155458 | 630.47% | 23831.1 | 838.5 | 22011 | 3.43% |
| ch150 | 6528 | 54010.7 | 1529.4 | 51078 | 682.44% | 7398.4 | 201.6 | 7096 | 8.70% |
| kroA200 | 29368 | 338205.0 | 12867.3 | 314985 | 972.54% | 33193.3 | 704.9 | 32069 | 9.20% |

---

## 2. Ambiente Computacional

Os experimentos computacionais foram executados de forma estritamente sequencial (1 thread) para preservar a fidelidade das medições de tempo de execução frente aos ensaios anteriores:

- **Processador:** 12th Gen Intel® Core™ i5-12450HX
- **Memória RAM:** 16 GiB
- **Sistema Operacional:** Arch Linux (Kernel 6.x, 64-bit)
- **Linguagem e Versão:** Python 3.12
- **Bibliotecas utilizadas:** Módulos nativos da Standard Library (`math`, `random`, `time`, `os`)
- **Paralelismo:** 1 thread (execução puramente sequencial, sem multiprocessamento ou multithreading)

---

## 3. Análise dos Resultados

A introdução da busca local 2-opt promoveu reduções expressivas de GAP em todas as instâncias e para todas as heurísticas construtivas analisadas. A heurística de **construção aleatória foi indiscutivelmente a mais beneficiada em termos percentuais**, apresentando índices de melhoria que variaram entre 71,72% no `berlin52` e impressionantes 90,17% no `kroA200`. Esse comportamento decorre da própria natureza desordenada das soluções aleatórias, saturadas de cruzamentos de arestas no plano euclidiano e conexões de altíssimo custo. O 2-opt atua de maneira cirúrgica desfazendo progressivamente esses cruzamentos geométricos. Por outro lado, para o *Nearest Neighbor* (NN cidade 1 e NN multi-start), os ganhos percentuais foram mais contidos (entre 3,89% e 16,60%), uma vez que a lógica gulosa já produz rotas estruturalmente mais coesas e com um número muito menor de arestas sobrepostas.

Apesar do salto quantitativo obtido pela rota aleatória com 2-opt, **a escolha da heurística construtiva inicial continua sendo determinante para a qualidade final da solução**. Embora o refinamento diminua drasticamente a distância absoluta entre os métodos, a rota refinada a partir do *Nearest Neighbor multi-start* superou a média da heurística aleatória após o 2-opt em todas as instâncias testadas, alcançando os menores GAPs globais do experimento — notadamente 2,12% no `kroA100` e 3,69% no `ch150`. Isso evidencia a influência das **bacias de atração** no espaço de busca combinatório: iniciar a busca local a partir de uma solução de alta qualidade posiciona o algoritmo em regiões topológicas mais profundas e promissoras, das quais o 2-opt consegue alcançar ótimos locais superiores aos atingidos a partir de configurações puramente estocásticas[cite: 1].

A constatação de que as soluções após o 2-opt permanecem com um GAP estritamente positivo em relação ao ótimo conhecido decorre diretamente da definição formal de **ótimo local relativo a uma vizinhança**[cite: 1]. Um ótimo local sob a vizinhança 2-opt é uma rota na qual nenhum movimento de substituição de 2 arestas com $\Delta < 0$ é possível. Contudo, o espaço de soluções viáveis do TSP é altamente não-convexo e fragmentado em inúmeros vales locais[cite: 1]. Padrões subótimos complexos — como o entrelaçamento de 3 ou mais arestas que requerem reordenamento não-linear — são barreiras intransponíveis para movimentos 2-opt[cite: 1]. Nesses cenários, a busca local atinge convergência estagnada porque não possui mecanismo para aceitar soluções de piora transitória ou para explorar vizinhanças de ordem superior (como 3-opt ou Lin-Kernighan), ficando retida no primeiro ótimo local encontrado[cite: 1].

Por fim, ao confrontar o esforço computacional com o ganho obtido, a busca local 2-opt com cálculo de variação em tempo constante ($O(1)$) consolidou-se como um procedimento de altíssima eficiência. Quando aplicada sobre o *Nearest Neighbor*, a busca exigiu poucas inversões (variando de 8 no `berlin52` a 95 no `kroA200`) e consumiu frações minúsculas de tempo (menos de 0,06 segundo na maior instância). Já sobre rotas aleatórias, o número de inversões superou 1.000 no `kroA200`, elevando o tempo médio da busca para 0,278 segundo. Embora o custo temporal escale de forma perceptível à medida que $n$ cresce (devido à avaliação exaustiva de $\approx \frac{n(n-3)}{2}$ pares a cada reinício de bloco $k$), a magnitude temporal permanece em frações de segundo — ordens de grandeza inferior aos limites de 1800 s impostos aos solvers exatos da Aula 5. O 2-opt confirma-se, portanto, como uma técnica indispensável de pós-processamento, combinando velocidade extrema com forte poder redutor de GAP[cite: 1].

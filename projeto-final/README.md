# Projeto Final — Unidade 2 — ECT2524 Introdução à Otimização

**Disciplina:** ECT2524 — Introdução à Otimização (UFRN)
**Opção:** 1 — Metaheurística para o Problema do Caixeiro Viajante (TSP)
**Integrante:** Gabriell Gregório de Oliveira

## Método

Busca Local Iterada (ILS) para o TSP:

- **Solução inicial:** Vizinho Mais Próximo multi-start (Aula 6) + busca local 2-opt primeira aprimorante (Aula 7).
- **Perturbação:** double-bridge (4-opt) — remove 4 arestas e reconecta os segmentos.
- **Aceitação:** aceita a nova rota se o custo for menor ou igual ao da rota corrente; após 30 iterações sem melhora, perturba a melhor rota.
- **Parada:** número fixo de iterações ILS — 300 (berlin52), 200 (kroA100), 150 (ch150), 120 (kroA200).

## Resultados (10 réplicas por instância, sementes 1–10)

| Instância | n | Ótimo | Melhor | Média | Desvio padrão | Tempo médio (s) | Gap do melhor |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| berlin52 | 52 | 7542 | 7542 | 7564,7 | 55,5 | 0,83 | 0,00% |
| kroA100 | 100 | 21282 | 21292 | 21338,8 | 46,8 | 3,22 | 0,05% |
| ch150 | 150 | 6528 | 6558 | 6605,3 | 32,8 | 5,22 | 0,46% |
| kroA200 | 200 | 29368 | 29964 | 30218,5 | 251,2 | 9,47 | 2,03% |

Tempo total do experimento completo: 3 min 7 s. Detalhes e análise em `relatorio.md`.

## Estrutura

```
projeto-final/
├── README.md               # este arquivo
├── relatorio.md            # relatório completo do projeto
├── apresentacao.pdf        # slides da apresentação (10 min)
├── codigo/
│   └── main.py             # implementação do ILS + experimentos
└── resultados/
    ├── resultados.csv      # custo e tempo de cada réplica
    ├── resultados.json     # resultados completos + parâmetros
    └── experimento.log     # saída completa da execução
```

## Dependências

Nenhuma além do **Python 3.12** (ou superior) com a biblioteca padrão. Não é preciso instalar nada.

## Como executar

A partir da raiz do repositório:

```bash
cd projeto-final/codigo
python3 main.py
```

O script procura as instâncias em `data/` (na raiz do repositório) e grava os resultados em `projeto-final/resultados/`. Para um teste rápido (1 semente por instância):

```bash
python3 main.py --rapido
```

## Como reproduzir os resultados do relatório

1. Certifique-se de que os arquivos `berlin52.tsp`, `kroA100.tsp`, `ch150.tsp` e `kroA200.tsp` estão em `data/` na raiz do repositório.
2. Rode `python3 main.py` dentro de `projeto-final/codigo`.
3. Os parâmetros (sementes 1–10, iterações ILS, limite de 30 iterações sem melhora) já estão fixados no início de `main.py` (`PARAMETROS`) e não precisam ser alterados. Como as sementes são fixas, os resultados são idênticos a cada execução na mesma máquina (os tempos variam conforme o hardware).

# Projeto Final — Unidade 2 — ECT2524 Introdução à Otimização (UFRN)
# Opção 1: Metaheurística para o Problema do Caixeiro Viajante (TSP)
#
# Método: Busca Local Iterada (Iterated Local Search — ILS)
#   - Solução inicial: Vizinho Mais Próximo multi-start (Aula 6)
#     + busca local 2-opt primeira aprimorante (Aula 7).
#   - Perturbação: double-bridge (4-opt): remove 4 arestas da rota
#     e reconecta os 4 segmentos em outra ordem. É a perturbação
#     clássica do TSP: forte o bastante para sair do ótimo local,
#     fraca o bastante para não destruir a estrutura da boa rota.
#   - Busca local: 2-opt primeira aprimorante (mesma da Aula 7).
#   - Aceitação: aceita a nova rota se o custo for menor ou igual
#     ao da rota corrente. Se não houver melhora por 30 iterações,
#     reinicia a perturbação a partir da melhor rota encontrada
#     (diversificação a partir do melhor).
#   - Critério de parada: número fixo de iterações ILS por execução,
#     definido antes dos experimentos (ver PARAMETROS abaixo).
#
# Autor: Gabriell Gregório de Oliveira
# Linguagem: Python 3.12 — apenas módulos da biblioteca padrão
# (math, random, time, os, json, statistics, csv, sys).
#
# Uso:
#   python3 main.py            (roda os experimentos completos)
#   python3 main.py --rapido   (1 semente por instância, para teste)
#
# O script procura as instâncias em ../../data/ (relativo à raiz
# do repositório) e também em ../data/ e ./data/, e grava os
# resultados em ../resultados/resultados.csv e resultados.json.

import csv
import json
import math
import os
import random
import statistics
import sys
import time

# ------------------------------------------------------------------
# Parâmetros fixados ANTES dos experimentos (não foram ajustados
# observando os resultados das instâncias).
# ------------------------------------------------------------------
PARAMETROS = {
    # Sementes fixas das 10 réplicas por instância (reprodutibilidade).
    "sementes": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    # Iterações ILS por execução. Escala decrescente com n porque
    # cada busca local 2-opt custa O(n^2) e o tempo por iteração
    # cresce com o tamanho da instância; o objetivo foi manter o
    # tempo total do experimento em poucos minutos por instância.
    "iteracoes_ils": {"berlin52": 300, "kroA100": 200, "ch150": 150, "kroA200": 120},
    # Iterações sem melhora a partir das quais a perturbação volta
    # a ser aplicada sobre a MELHOR rota (e não sobre a corrente).
    "limite_sem_melhora": 30,
    # Perturbação: 1 double-bridge por iteração ILS.
    "perturbacoes_por_iteracao": 1,
}

INSTANCIAS = [
    ("berlin52", 7542),
    ("kroA100", 21282),
    ("ch150", 6528),
    ("kroA200", 29368),
]


# ------------------------------------------------------------------
# Leitura da instância e matriz de distâncias (igual às Aulas 6 e 7)
# ------------------------------------------------------------------
def ler_instancia(caminho_arquivo):
    """Lê um arquivo .tsp (EUC_2D) e devolve (n, d).

    d é um dicionário d[i][j] com a distância euclidiana entre as
    cidades i e j arredondada para o inteiro mais próximo, como
    define a TSPLIB. As cidades são numeradas de 1 a n.
    """
    arquivo = open(caminho_arquivo, "r")
    linhas = arquivo.readlines()
    arquivo.close()

    n = 0
    coordenadas = {}
    lendo_coordenadas = False

    for linha in linhas:
        linha = linha.strip()

        if linha.startswith("DIMENSION"):
            partes = linha.split()
            n = int(partes[-1])
        elif linha.startswith("NODE_COORD_SECTION"):
            lendo_coordenadas = True
        elif linha.startswith("EOF"):
            break
        elif lendo_coordenadas:
            partes = linha.split()
            if len(partes) >= 3:
                id_cidade = int(partes[0])
                x = float(partes[1])
                y = float(partes[2])
                coordenadas[id_cidade] = (x, y)

    d = {}
    for i in range(1, n + 1):
        d[i] = {}
        for j in range(1, n + 1):
            if i == j:
                d[i][j] = 0
            else:
                x1, y1 = coordenadas[i]
                x2, y2 = coordenadas[j]
                distancia = math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)
                d[i][j] = round(distancia)

    return n, d


def calcular_custo(rota, d):
    """Custo total de uma rota (permutação das cidades 1..n)."""
    custo_total = 0
    n = len(rota)
    for i in range(n - 1):
        custo_total += d[rota[i]][rota[i + 1]]
    custo_total += d[rota[-1]][rota[0]]
    return custo_total


# ------------------------------------------------------------------
# Heurística construtiva: Vizinho Mais Próximo (Aula 6)
# ------------------------------------------------------------------
def vizinho_mais_proximo(d, origem):
    """Constrói uma rota gulosa a partir da cidade `origem`."""
    n = len(d)
    rota = [origem]
    visitadas = {origem}
    cidade_atual = origem

    while len(rota) < n:
        menor_distancia = None
        melhor_cidade = None
        for candidata in range(1, n + 1):
            if candidata not in visitadas:
                distancia = d[cidade_atual][candidata]
                if menor_distancia is None or distancia < menor_distancia:
                    menor_distancia = distancia
                    melhor_cidade = candidata
        rota.append(melhor_cidade)
        visitadas.add(melhor_cidade)
        cidade_atual = melhor_cidade

    return rota


def vizinho_mais_proximo_multistart(d):
    """Melhor rota NN entre todas as n cidades de partida."""
    melhor_custo = None
    melhor_rota = []
    for partida in range(1, len(d) + 1):
        rota = vizinho_mais_proximo(d, partida)
        custo = calcular_custo(rota, d)
        if melhor_custo is None or custo < melhor_custo:
            melhor_custo = custo
            melhor_rota = rota
    return melhor_rota, melhor_custo


# ------------------------------------------------------------------
# Busca local 2-opt, primeira aprimorante (Aula 7)
# ------------------------------------------------------------------
def busca_local_2opt(d, rota_inicial):
    """Aplica 2-opt (primeira melhora) até um ótimo local.

    Devolve (rota, custo, numero_de_inversoes).
    """
    rota = list(rota_inicial)
    n = len(rota)
    custo_acumulado = calcular_custo(rota, d)
    inversoes_feitas = 0

    k = 2
    while k <= n - 2:
        houve_melhoria = False
        for i in range(n - k):
            j = i + k - 1
            a = rota[i - 1] if i > 0 else rota[-1]
            b = rota[i]
            c = rota[j]
            d_no = rota[j + 1] if j + 1 < n else rota[0]
            delta = d[a][c] + d[b][d_no] - d[a][b] - d[c][d_no]
            if delta < 0:
                rota[i:j + 1] = rota[i:j + 1][::-1]
                custo_acumulado += delta
                inversoes_feitas += 1
                houve_melhoria = True
                break
        if houve_melhoria:
            k = 2
        else:
            k += 1

    return rota, custo_acumulado, inversoes_feitas


# ------------------------------------------------------------------
# Perturbação double-bridge (4-opt)
# ------------------------------------------------------------------
def double_bridge(rota, rng):
    """Remove 4 arestas e reconecta os 4 segmentos em outra ordem.

    Escolhe 4 pontos de corte ordenados a < b < c < e < n e devolve
    a rota A + D + C + B (segmentos reordenados), que é uma rota
    válida e diferente da original. É uma perturbação que o 2-opt
    sozinho não consegue desfazer com um único movimento, por isso
    ela tira a busca do ótimo local.
    """
    n = len(rota)
    cortes = sorted(rng.sample(range(1, n), 4))
    a, b, c, e = cortes
    seg_a = rota[0:a]
    seg_b = rota[a:b]
    seg_c = rota[b:c]
    seg_d = rota[c:e]
    seg_e = rota[e:]
    return seg_a + seg_d + seg_c + seg_b + seg_e


# ------------------------------------------------------------------
# Busca Local Iterada (ILS)
# ------------------------------------------------------------------
def ils(d, semente, iteracoes, limite_sem_melhora):
    """Executa o ILS a partir de NN multi-start + 2-opt.

    Devolve (melhor_rota, melhor_custo, custo_inicial_2opt,
    total_de_perturbacoes).
    """
    rng = random.Random(semente)

    rota_inicial, _ = vizinho_mais_proximo_multistart(d)
    rota_corrente, custo_corrente, _ = busca_local_2opt(d, rota_inicial)
    custo_inicial_2opt = custo_corrente
    melhor_rota = list(rota_corrente)
    melhor_custo = custo_corrente

    iteracoes_sem_melhora = 0
    total_perturbacoes = 0

    for _ in range(iteracoes):
        # Sem melhora há muito tempo: perturba a MELHOR rota.
        base = melhor_rota if iteracoes_sem_melhora >= limite_sem_melhora else rota_corrente
        rota_perturbada = double_bridge(base, rng)
        total_perturbacoes += 1
        rota_nova, custo_novo, _ = busca_local_2opt(d, rota_perturbada)

        if custo_novo <= custo_corrente:
            rota_corrente = rota_nova
            custo_corrente = custo_novo
            iteracoes_sem_melhora = 0
        else:
            iteracoes_sem_melhora += 1

        if custo_novo < melhor_custo:
            melhor_rota = list(rota_nova)
            melhor_custo = custo_novo

    return melhor_rota, melhor_custo, custo_inicial_2opt, total_perturbacoes


# ------------------------------------------------------------------
# Protocolo experimental
# ------------------------------------------------------------------
def encontrar_pasta_data():
    """Localiza a pasta data/ do repositório (3 locais possíveis)."""
    pasta_codigo = os.path.dirname(os.path.abspath(__file__))
    candidatos = [
        os.path.abspath(os.path.join(pasta_codigo, "..", "..", "data")),
        os.path.abspath(os.path.join(pasta_codigo, "..", "data")),
        os.path.abspath(os.path.join(pasta_codigo, "data")),
    ]
    for candidato in candidatos:
        if os.path.isdir(candidato):
            return candidato
    return candidatos[0]


def executar_experimentos(rapido=False):
    """Roda 10 réplicas por instância e devolve a lista de resultados."""
    pasta_data = encontrar_pasta_data()
    sementes = PARAMETROS["sementes"]
    if rapido:
        sementes = sementes[:1]

    resultados = []
    for nome, otimo in INSTANCIAS:
        caminho = os.path.join(pasta_data, nome + ".tsp")
        n, d = ler_instancia(caminho)
        iteracoes = PARAMETROS["iteracoes_ils"][nome]
        limite = PARAMETROS["limite_sem_melhora"]

        custos = []
        tempos = []
        custos_iniciais = []
        melhor_rota_geral = None
        melhor_custo_geral = None

        print(f"\n{nome} (n={n}, ótimo={otimo}, {len(sementes)} réplicas, "
              f"{iteracoes} iterações ILS)...", flush=True)
        for semente in sementes:
            inicio = time.time()
            rota, custo, custo_inicial, _ = ils(d, semente, iteracoes, limite)
            tempo = time.time() - inicio
            custos.append(custo)
            tempos.append(tempo)
            custos_iniciais.append(custo_inicial)
            if melhor_custo_geral is None or custo < melhor_custo_geral:
                melhor_custo_geral = custo
                melhor_rota_geral = list(rota)
            gap = (custo - otimo) / otimo * 100
            print(f"  semente {semente:2d}: custo={custo} "
                  f"(gap {gap:.2f}%)  tempo={tempo:.2f}s", flush=True)

        melhor = min(custos)
        media = statistics.mean(custos)
        desvio = statistics.stdev(custos) if len(custos) > 1 else 0.0
        tempo_medio = statistics.mean(tempos)
        gap_melhor = (melhor - otimo) / otimo * 100
        gap_medio = (media - otimo) / otimo * 100

        resultados.append({
            "instancia": nome,
            "n": n,
            "otimo": otimo,
            "sementes": list(sementes),
            "iteracoes_ils": iteracoes,
            "custos": custos,
            "tempos_s": [round(t, 4) for t in tempos],
            "melhor": melhor,
            "media": round(media, 2),
            "desvio_padrao": round(desvio, 2),
            "tempo_medio_s": round(tempo_medio, 4),
            "gap_melhor_pct": round(gap_melhor, 2),
            "gap_medio_pct": round(gap_medio, 2),
            "custo_inicial_medio_2opt": round(statistics.mean(custos_iniciais), 2),
            "melhor_rota": melhor_rota_geral,
        })
        print(f"  => melhor={melhor} (gap {gap_melhor:.2f}%)  "
              f"média={media:.1f}  desvio={desvio:.1f}  "
              f"tempo médio={tempo_medio:.2f}s", flush=True)

    return resultados


def salvar_resultados(resultados):
    """Grava resultados.csv e resultados.json em ../resultados/."""
    pasta_codigo = os.path.dirname(os.path.abspath(__file__))
    pasta_resultados = os.path.abspath(os.path.join(pasta_codigo, "..", "resultados"))
    os.makedirs(pasta_resultados, exist_ok=True)

    caminho_csv = os.path.join(pasta_resultados, "resultados.csv")
    with open(caminho_csv, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["instancia", "n", "otimo", "semente", "custo", "gap_pct", "tempo_s"])
        for r in resultados:
            for semente, custo, tempo in zip(r["sementes"], r["custos"], r["tempos_s"]):
                gap = (custo - r["otimo"]) / r["otimo"] * 100
                escritor.writerow([r["instancia"], r["n"], r["otimo"], semente, custo, f"{gap:.2f}", tempo])

    caminho_json = os.path.join(pasta_resultados, "resultados.json")
    with open(caminho_json, "w", encoding="utf-8") as f:
        json.dump({"parametros": PARAMETROS, "resultados": resultados},
                  f, ensure_ascii=False, indent=2)

    print(f"\nResultados salvos em:\n  {caminho_csv}\n  {caminho_json}")


def imprimir_tabela(resultados):
    print("\n## Tabela de resultados\n")
    print("| Instância | n | Ótimo | Melhor | Média | Desvio padrão | "
          "Tempo médio (s) | Gap do melhor |")
    print("|---|---|---|---|---|---|---|---|")
    for r in resultados:
        print(f"| {r['instancia']} | {r['n']} | {r['otimo']} | {r['melhor']} | "
              f"{r['media']:.1f} | {r['desvio_padrao']:.1f} | "
              f"{r['tempo_medio_s']:.2f} | {r['gap_melhor_pct']:.2f}% |")


if __name__ == "__main__":
    rapido = "--rapido" in sys.argv
    print("Projeto Final — ECT2524 — TSP com Busca Local Iterada (ILS)")
    print(f"Parâmetros: {PARAMETROS}")
    resultados = executar_experimentos(rapido=rapido)
    salvar_resultados(resultados)
    imprimir_tabela(resultados)

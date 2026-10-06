import math
import random
import time


def ler_instancia(caminho_arquivo):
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

        elif lendo_coordenadas == True:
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
    custo_total = 0
    n = len(rota)

    for i in range(n - 1):
        cidade_atual = rota[i]
        proxima_cidade = rota[i + 1]
        custo_total += d[cidade_atual][proxima_cidade]

    custo_total += d[rota[-1]][rota[0]]

    return custo_total


def vizinho_mais_proximo(d, origem):
    inicio = time.time()
    n = len(d)

    rota = [origem]
    visitadas = [origem]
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
        visitadas.append(melhor_cidade)
        cidade_atual = melhor_cidade

    fim = time.time()
    tempo_gasto = fim - inicio
    custo = calcular_custo(rota, d)

    return rota, custo, tempo_gasto


def vizinho_mais_proximo_multistart(d):
    inicio = time.time()
    n = len(d)

    melhor_custo = None
    melhor_rota = []

    for partida in range(1, n + 1):
        rota, custo, tempo = vizinho_mais_proximo(d, partida)

        if melhor_custo is None or custo < melhor_custo:
            melhor_custo = custo
            melhor_rota = rota

    fim = time.time()
    tempo_total = fim - inicio

    return melhor_rota, melhor_custo, tempo_total


def construcao_aleatoria(d, seed):
    inicio = time.time()
    n = len(d)

    rota = list(range(1, n + 1))
    random.seed(seed)
    random.shuffle(rota)

    fim = time.time()
    tempo_gasto = fim - inicio
    custo = calcular_custo(rota, d)

    return rota, custo, tempo_gasto


arquivos = [
    "../../data/berlin52.tsp",
    "../../data/kroA100.tsp",
    "../../data/ch150.tsp",
    "../../data/kroA200.tsp",
]

nomes = ["berlin52", "kroA100", "ch150", "kroA200"]
otimos = [7542, 21282, 6528, 29368]

print(
    "| Instância | Cidades (n) | Ótimo | NN Cidade 1 - Custo | NN Cidade 1 - GAP | NN Cidade 1 - Tempo (s) | NN Multi-start - Custo | NN Multi-start - GAP | NN Multi-start - Tempo (s) | Aleatória - Custo Médio | Aleatória - Desvio Padrão | Aleatória - Melhor Custo | Aleatória - GAP (Melhor) |"
)
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")

for indice in range(len(arquivos)):
    nome = nomes[indice]
    arquivo = arquivos[indice]
    otimo = otimos[indice]

    n, d = ler_instancia(arquivo)

    rota_nn1, custo_nn1, tempo_nn1 = vizinho_mais_proximo(d, 1)
    gap_nn1 = ((custo_nn1 - otimo) / otimo) * 100

    rota_ms, custo_ms, tempo_ms = vizinho_mais_proximo_multistart(d)
    gap_ms = ((custo_ms - otimo) / otimo) * 100

    custo_aleatorios = []
    for i in range(1, 31):
        rota_rand, custo_rand, tempo_rand = construcao_aleatoria(d, i)
        custo_aleatorios.append(custo_rand)

    soma_custos = sum(custo_aleatorios)
    media_aleatoria = soma_custos / len(custo_aleatorios)

    soma_difereca_quadrado = 0
    for c in custo_aleatorios:
        soma_difereca_quadrado = soma_difereca_quadrado + (c - media_aleatoria) ** 2

    variancia = soma_difereca_quadrado / (len(custo_aleatorios) - 1)
    desvio_rand = math.sqrt(variancia)

    melhor_aleatorio = min(custo_aleatorios)
    gap_melhor_aleatorio = ((melhor_aleatorio - otimo) / otimo) * 100

    print(
        f"| {nome} | {n} | {otimo} | {custo_nn1} | {gap_nn1:.2f}% | {tempo_nn1:.4f} | {custo_ms} | {gap_ms:.2f}% | {tempo_ms:.4f} | {media_aleatoria:.1f} | {desvio_rand:.1f} | {melhor_aleatorio} | {gap_melhor_aleatorio:.2f}% |"
    )

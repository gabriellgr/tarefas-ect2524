import math
import random
import time
import os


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
        rota, custo, _ = vizinho_mais_proximo(d, partida)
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


def busca_local_2opt(d, rota_inicial):
    inicio = time.time()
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
                rota[i : j + 1] = rota[i : j + 1][::-1]
                custo_acumulado += delta
                inversoes_feitas += 1
                houve_melhoria = True
                break

        if houve_melhoria:
            k = 2
        else:
            k += 1

    fim = time.time()
    tempo_gasto = fim - inicio

    custo_recalculado = calcular_custo(rota, d)
    if custo_acumulado != custo_recalculado:
        print(
            f"DIFERENÇA CUSTO: Acumulado: {custo_acumulado}, Recalculado: {custo_recalculado}"
        )

    return rota, custo_acumulado, inversoes_feitas, tempo_gasto


pasta_atual = os.path.dirname(os.path.abspath(__file__))

pasta_raiz = os.path.abspath(os.path.join(pasta_atual, "..", ".."))
pasta_data = os.path.join(pasta_raiz, "data")

arquivos = [
    os.path.join(pasta_data, "berlin52.tsp"),
    os.path.join(pasta_data, "kroA100.tsp"),
    os.path.join(pasta_data, "ch150.tsp"),
    os.path.join(pasta_data, "kroA200.tsp"),
]

nomes = ["berlin52", "kroA100", "ch150", "kroA200"]
otimos = [7542, 21282, 6528, 29368]

linhas_tabela_principal = []
linhas_tabela_auxiliar = []

print("Executando experimentos da Aula 7...")

for indice in range(len(arquivos)):
    nome = nomes[indice]
    arquivo = arquivos[indice]
    otimo = otimos[indice]

    n, d = ler_instancia(arquivo)

    rota_nn1, custo_ini_nn1, _ = vizinho_mais_proximo(d, 1)
    gap_ini_nn1 = ((custo_ini_nn1 - otimo) / otimo) * 100
    _, custo_opt_nn1, inv_nn1, t_opt_nn1 = busca_local_2opt(d, rota_nn1)
    gap_opt_nn1 = ((custo_opt_nn1 - otimo) / otimo) * 100
    melhoria_nn1 = ((custo_ini_nn1 - custo_opt_nn1) / custo_ini_nn1) * 100

    linhas_tabela_principal.append(
        f"| {nome} | {n} | {otimo} | NN cidade 1 | {custo_ini_nn1} | {gap_ini_nn1:.2f}% | {custo_opt_nn1} | {gap_opt_nn1:.2f}% | {melhoria_nn1:.2f}% | {inv_nn1} | {t_opt_nn1:.4f} |"
    )

    rota_ms, custo_ini_ms, _ = vizinho_mais_proximo_multistart(d)
    gap_ini_ms = ((custo_ini_ms - otimo) / otimo) * 100
    _, custo_opt_ms, inv_ms, t_opt_ms = busca_local_2opt(d, rota_ms)
    gap_opt_ms = ((custo_opt_ms - otimo) / otimo) * 100
    melhoria_ms = ((custo_ini_ms - custo_opt_ms) / custo_ini_ms) * 100

    linhas_tabela_principal.append(
        f"| {nome} | {n} | {otimo} | NN multi-start | {custo_ini_ms} | {gap_ini_ms:.2f}% | {custo_opt_ms} | {gap_opt_ms:.2f}% | {melhoria_ms:.2f}% | {inv_ms} | {t_opt_ms:.4f} |"
    )

    custos_ini_rand = []
    gaps_ini_rand = []
    custos_opt_rand = []
    gaps_opt_rand = []
    melhorias_rand = []
    inversoes_rand = []
    tempos_opt_rand = []

    for s in range(1, 31):
        rota_r, c_ini_r, _ = construcao_aleatoria(d, s)
        _, c_opt_r, inv_r, t_opt_r = busca_local_2opt(d, rota_r)

        g_ini = ((c_ini_r - otimo) / otimo) * 100
        g_opt = ((c_opt_r - otimo) / otimo) * 100
        melh = ((c_ini_r - c_opt_r) / c_ini_r) * 100

        custos_ini_rand.append(c_ini_r)
        gaps_ini_rand.append(g_ini)
        custos_opt_rand.append(c_opt_r)
        gaps_opt_rand.append(g_opt)
        melhorias_rand.append(melh)
        inversoes_rand.append(inv_r)
        tempos_opt_rand.append(t_opt_r)

    m_custo_ini = sum(custos_ini_rand) / 30
    m_gap_ini = sum(gaps_ini_rand) / 30
    m_custo_opt = sum(custos_opt_rand) / 30
    m_gap_opt = sum(gaps_opt_rand) / 30
    m_melhoria = sum(melhorias_rand) / 30
    m_inversoes = sum(inversoes_rand) / 30
    m_tempo_opt = sum(tempos_opt_rand) / 30

    linhas_tabela_principal.append(
        f"| {nome} | {n} | {otimo} | Aleatória | {m_custo_ini:.1f} | {m_gap_ini:.2f}% | {m_custo_opt:.1f} | {m_gap_opt:.2f}% | {m_melhoria:.2f}% | {m_inversoes:.1f} | {m_tempo_opt:.4f} |"
    )

    desv_ini = math.sqrt(sum((x - m_custo_ini) ** 2 for x in custos_ini_rand) / 29)
    melhor_ini = min(custos_ini_rand)
    gap_melhor_ini = ((melhor_ini - otimo) / otimo) * 100

    desv_opt = math.sqrt(sum((x - m_custo_opt) ** 2 for x in custos_opt_rand) / 29)
    melhor_opt = min(custos_opt_rand)
    gap_melhor_opt = ((melhor_opt - otimo) / otimo) * 100

    linhas_tabela_auxiliar.append(
        f"| {nome} | {otimo} | {m_custo_ini:.1f} | {desv_ini:.1f} | {melhor_ini} | {gap_melhor_ini:.2f}% | {m_custo_opt:.1f} | {desv_opt:.1f} | {melhor_opt} | {gap_melhor_opt:.2f}% |"
    )

print("\n### TABELA PRINCIPAL (Passo 4)\n")
print(
    "| Instância | n | Ótimo | Heurística | Custo inicial | GAP inicial | Custo após 2-opt | GAP após 2-opt | Melhoria (%) | Inversões feitas | Tempo do 2-opt (s) |"
)
print("|---|---|---|---|---|---|---|---|---|---|---|")
for l in linhas_tabela_principal:
    print(l)

print("\n### TABELA AUXILIAR (Heurística Aleatória)\n")
print(
    "| Instância | Ótimo | Antes: média | Antes: desvio-padrão | Antes: melhor | GAP do melhor (antes) | Depois: média | Depois: desvio-padrão | Depois: melhor | GAP do melhor (depois) |"
)
print("|---|---|---|---|---|---|---|---|---|---|")
for l in linhas_tabela_auxiliar:
    print(l)

import math
import os
import time
from amplpy import AMPL, modules

modules.activate("a82ec1dc-c7ab-4a40-89e8-8fcaeecbcd53")

def ler_instancia(caminho_arquivo):
    arquivo = open(caminho_arquivo, 'r')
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

                distancia = math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

                d[i][j] = round(distancia)

    return n, d

def testar_modelo(caminho_modelo, caminho_instancia):
    print(f"--- Iniciando teste: {caminho_modelo} na instância {caminho_instancia} ---")

    n, matriz_d = ler_instancia(caminho_instancia)

    ampl = AMPL()
    ampl.read(caminho_modelo)

    ampl.set_option('solver', 'highs')

    ampl.set_option('highs_options', 'outlev=1 timelimit=1800 threads=1')

    ampl.get_parameter('n').set(n)

    param_d = ampl.get_parameter('d')
    dados_distancia = {}
    for i in range(1, n + 1):
        for j in range(1, n + 1):
            dados_distancia[(i, j)] = matriz_d[i][j]

    param_d.set_values(dados_distancia)

    inicio = time.time()

    try:
        ampl.solve()
    except Exception as erro:
        print("computador não aguentou.")
        print("Motivo:", erro)
        return "impraticável", 0, 0, 0, 0

    fim = time.time()
    tempo_gasto = fim - inicio

    status = ampl.get_value("solve_result")

    try:
        ub = ampl.get_objective('Z').value()

        try:
            lb = ampl.get_value("Z.bestbound")
        except:
            lb = ub

        gap = abs(ub - lb) / ub
    except:
        ub = 0
        lb = 0
        gap = 0

    return n, status, lb, ub, gap, tempo_gasto

if __name__ == "__main__":

    # lista modelos
    modelos = [
        "tsp_mtz.mod",
        "tsp_mcf.mod"
    ]

    instancias = [
        "../data/berlin52.tsp",
        "../data/kroA100.tsp",
        "../data/ch150.tsp",
        "../data/kroA200.tsp"
    ]

    arquivo_tabela = "../tabela_relatorio.md"

    with open(arquivo_tabela, "w") as f:
        f.write("| Instância | Cidades (n) | Formulação | Solver | LB | UB | GAP | Tempo (s) | Status |\n")
        f.write("|-----------|-------------|------------|--------|----|----|-----|-----------|--------|\n")

    sintomas = []

    for instancia in instancias:
        for modelo in modelos:

            n, status, lb, ub, gap, tempo = testar_modelo(modelo, instancia)

            nome_instancia = instancia.replace("../data/", "").replace(".tsp", "")
            nome_modelo = "MTZ" if "mtz" in modelo else "MCF"

            if status == "impraticável":
                linha = f"| {nome_instancia} | {n} | {nome_modelo} | HiGHS | - | - | - | - | impraticável |"
                sintomas.append(f"- {nome_instancia} ({nome_modelo}): Travou por falta de memória ou tempo na raiz.")
            else:
                if lb == 0 and ub == 0 and status == "limit":
                    linha = f"| {nome_instancia} | {n} | {nome_modelo} | HiGHS | - | - | - | {tempo:.2f} | limit (sem sol.) |"
                else:
                    linha = f"| {nome_instancia} | {n} | {nome_modelo} | HiGHS | {lb:.0f} | {ub:.0f} | {gap*100:.2f}% | {tempo:.2f} | {status} |"

            with open(arquivo_tabela, "a") as f:
                f.write(linha + "\n")

            print(linha)

    if len(sintomas) > 0:
        with open(arquivo_tabela, "a") as f:
            f.write("\n### Notas de Execução (Impraticáveis)\n")
            for sintoma in sintomas:
                f.write(sintoma + "\n")

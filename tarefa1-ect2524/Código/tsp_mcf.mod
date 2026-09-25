param n; # número de cidades
param d{1..n, 1..n}; # matriz de distâncias

# Variáveis
var x{i in 1..n, j in 1..n: i != j} binary; # 1 se o caixeiro viajar de i para j
var f{i in 1..n, j in 1..n, k in 2..n: i != j} >= 0; # volume do produto k trafegando na estrada de i para j

# Objetivo
minimize Z: sum{i in 1..n, j in 1..n: i != j} d[i,j] * x[i,j]; # minimiza a distância percorrida

subject to saidas{i in 1..n}:
    sum{j in 1..n: i != j} x[i,j] = 1;

subject to entradas{j in 1..n}:
    sum{i in 1..n: i != j} x[i,j] = 1;

# origem
subject to fabrica_emite{k in 2..n}:
    sum{j in 1..n: j != 1} f[1,j,k] - sum{j in 1..n: j != 1} f[j,1,k] = 1;

# destino
subject to cliente_recebe{k in 2..n}:
    sum{j in 1..n: j != k} f[k,j,k] - sum{j in 1..n: j != k} f[j,k,k] = -1;

# repasse
subject to cidade_repassa{i in 2..n, k in 2..n: i != k}:
    sum{j in 1..n: j != i} f[i,j,k] - sum{j in 1..n: j != i} f[j,i,k] = 0;

# mercadorias só passam se o caixeiro escolheu a estrada
subject to travar_rota{i in 1..n, j in 1..n, k in 2..n: i != j}:
    f[i,j,k] <= x[i,j];

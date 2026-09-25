param n; # número de cidades
param d{1..n, 1..n}; # distância entre as cidades

# Variáveis de decisão
var x{i in 1..n, j in 1..n: i != j} binary; # 1 se a rota vai de i direto para j
var u{i in 2..n} integer >= 1, <= n - 1; # posição que a cidade i é visitada

# Objetivo
minimize Z: sum{i in 1..n, j in 1..n: i != j} d[i,j] * x[i,j];

subject to saidas{i in 1..n}:
    sum{j in 1..n: i != j} x[i,j] = 1;

subject to entradas{j in 1..n}:
    sum{i in 1..n: i != j} x[i,j] = 1;

subject to mtz_subtour{i in 2..n, j in 2..n: i != j}:
    u[i] - u[j] + (n - 1) * x[i,j] <= n - 2;

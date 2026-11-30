# -*- coding: utf-8 -*-
"""
T2 - PRÁCTICA 1: Complejidad algorítmica, bucles y condicionales
Curso: Análisis de Algoritmos y Estrategias de Programación (UPN)
Autor: Franklin Cruz Hurtado (N00479340) - Grupo 18

Cada caso implementa un algoritmo y CUENTA su operación básica dominante.
Al final se compara el conteo real con la función de costo teórica T(n).
"""
import math


# --------------------------------------------------------------
# CASO 1 - Estructura secuencial: convertir segundos a h:m:s
# Operación básica: operaciones aritméticas (// y %).  T(n) = 4 -> Θ(1)
# --------------------------------------------------------------
def caso1_segundos_a_hms(segundos):
    ops = 0
    horas = segundos // 3600; ops += 1       # división entera
    resto = segundos % 3600; ops += 1        # módulo
    minutos = resto // 60; ops += 1          # división entera
    segs = resto % 60; ops += 1              # módulo
    return (horas, minutos, segs), ops


# --------------------------------------------------------------
# CASO 2 - Condicional con salida temprana: ¿n es primo? (fuerza bruta)
# Operación básica: la prueba de divisibilidad (n % d).
# Mejor caso: n par -> 1 prueba -> Ω(1).  Peor caso: n primo -> ~√n pruebas -> O(√n)
# --------------------------------------------------------------
def caso2_es_primo(n):
    ops = 0
    if n < 2:
        return False, ops
    d = 2
    while d * d <= n:                 # sólo se prueban divisores hasta √n
        ops += 1
        if n % d == 0:                # condicional: si divide, se termina
            return False, ops
        d += 1
    return True, ops


# --------------------------------------------------------------
# CASO 3 - Bucle simple: suma y máximo de una lista
# Operación básica: comparación/acumulación por elemento. T(n) = n -> Θ(n)
# --------------------------------------------------------------
def caso3_suma_y_maximo(lista):
    ops = 0
    suma, mayor = 0, lista[0]
    for x in lista:                   # se recorre cada elemento una vez
        suma += x
        ops += 1
        if x > mayor:
            mayor = x
    return (suma, mayor), ops


# --------------------------------------------------------------
# CASO 4 - Bucle cuya variable se divide entre 2: número de bits de n
# Operación básica: la división n //= 2. T(n) = ⌊log2 n⌋ + 1 -> Θ(log n)
# --------------------------------------------------------------
def caso4_cantidad_bits(n):
    ops = 0
    bits = 0
    while n > 0:                      # n se reduce a la mitad en cada vuelta
        n //= 2
        bits += 1
        ops += 1
    return bits, ops


# --------------------------------------------------------------
# CASO 5 - Bucles anidados independientes: pares ordenados (i, j) con a[i]+a[j]==k
# Operación básica: la comparación de la suma. T(n) = n·n = n² -> Θ(n²)
# --------------------------------------------------------------
def caso5_pares_suma(lista, k):
    ops = 0
    cuenta = 0
    n = len(lista)
    for i in range(n):                # bucle externo: n veces
        for j in range(n):            # bucle interno: n veces (independiente de i)
            ops += 1
            if lista[i] + lista[j] == k:
                cuenta += 1
    return cuenta, ops


# --------------------------------------------------------------
# CASO 6 - Bucle dependiente de la variable externa: suma de divisores de 1..n
# Para cada i se recorren sus múltiplos: j = i, 2i, 3i, ... <= n
# T(n) = Σ ⌊n/i⌋ ≈ n·H(n) ≈ n·ln n -> Θ(n log n)   (serie armónica)
# --------------------------------------------------------------
def caso6_suma_divisores(n):
    ops = 0
    suma_div = [0] * (n + 1)
    for i in range(1, n + 1):
        for j in range(i, n + 1, i):  # el paso depende de i
            suma_div[j] += i
            ops += 1
    return suma_div, ops


# --------------------------------------------------------------
# CASO 7 - Tres bucles anidados: multiplicación de matrices n x n
# Operación básica: la multiplicación A[i][k]*B[k][j]. T(n) = n³ -> Θ(n³)
# --------------------------------------------------------------
def caso7_multiplicar_matrices(A, B):
    ops = 0
    n = len(A)
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                C[i][j] += A[i][k] * B[k][j]
                ops += 1
    return C, ops


# --------------------------------------------------------------
# CASO 8 - Funciones: intersección de dos listas usando una función auxiliar
# La función principal llama m veces a busqueda_lineal (costo hasta n cada una)
# Mejor caso: Ω(m) (cada elemento está al inicio de B). Peor caso: O(n·m)
# --------------------------------------------------------------
def busqueda_lineal_aux(B, x):
    comps = 0
    for y in B:
        comps += 1
        if y == x:
            return True, comps
    return False, comps


def caso8_interseccion(A, B):
    ops = 0
    resultado = []
    for x in A:                       # m llamadas a la función auxiliar
        esta, c = busqueda_lineal_aux(B, x)
        ops += c
        if esta:
            resultado.append(x)
    return resultado, ops


# --------------------------------------------------------------
# CASO 9 - Recursivo divide y vencerás: potencia rápida b^n
# T(n) = T(n/2) + c  -> Teorema Maestro (a=1, b=2, f(n)=Θ(1)) -> Θ(log n)
# --------------------------------------------------------------
def caso9_potencia_rapida(b, n, cont=None):
    if cont is None:
        cont = [0]
    cont[0] += 1                      # cuenta cada llamada recursiva
    if n == 0:
        return 1, cont[0]
    mitad, _ = caso9_potencia_rapida(b, n // 2, cont)
    if n % 2 == 0:
        return mitad * mitad, cont[0]
    return mitad * mitad * b, cont[0]


# --------------------------------------------------------------
# CASO 10 - Recursivo múltiple: Fibonacci ingenuo
# T(n) = T(n-1) + T(n-2) + c -> llamadas = 2·F(n+1) - 1 -> Θ(φ^n) ⊂ O(2^n)
# --------------------------------------------------------------
def caso10_fibonacci(n, cont=None):
    if cont is None:
        cont = [0]
    cont[0] += 1
    if n <= 1:
        return n, cont[0]
    a, _ = caso10_fibonacci(n - 1, cont)
    b, _ = caso10_fibonacci(n - 2, cont)
    return a + b, cont[0]


def fib_iter(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


# ==============================================================
# Verificación empírica: conteo real vs T(n) teórico
# ==============================================================
def fila(nombre, n, real, teorico):
    print(f"  {nombre:<8} n={n:<8} conteo real={real:<12} T(n) teórico={teorico}")


def main():
    print("=" * 78)
    print(" PRÁCTICA 1 - VERIFICACIÓN EMPÍRICA DE LA FUNCIÓN DE COSTO T(n)")
    print("=" * 78)

    print("\nCaso 1  Secuencial  Θ(1)")
    for s in (59, 3_725, 9_999_999):
        r, ops = caso1_segundos_a_hms(s)
        fila("hms", s, ops, 4); print(f"           resultado: {r}")

    print("\nCaso 2  Primo (condicional)  mejor Ω(1) / peor O(√n)")
    for n in (1_000_000, 999_983, 1_000_000_007):
        r, ops = caso2_es_primo(n)
        print(f"  n={n:<14} primo={str(r):<6} pruebas={ops:<8} √n≈{int(math.isqrt(n))}")

    print("\nCaso 3  Bucle simple  Θ(n)")
    for n in (10, 1_000, 100_000):
        r, ops = caso3_suma_y_maximo(list(range(n)))
        fila("suma", n, ops, n)

    print("\nCaso 4  Bucle logarítmico  Θ(log n)")
    for n in (10, 1_000, 1_000_000, 10**12):
        r, ops = caso4_cantidad_bits(n)
        fila("bits", n, ops, math.floor(math.log2(n)) + 1)

    print("\nCaso 5  Anidados independientes  Θ(n²)")
    for n in (10, 100, 1_000):
        r, ops = caso5_pares_suma(list(range(n)), n)
        fila("pares", n, ops, n * n)

    print("\nCaso 6  Bucle dependiente (armónico)  Θ(n log n)")
    for n in (10, 1_000, 100_000):
        r, ops = caso6_suma_divisores(n)
        fila("divis", n, ops, f"n·ln n ≈ {n*math.log(n):.0f}  (Σ⌊n/i⌋)")

    print("\nCaso 7  Triple anidado  Θ(n³)")
    for n in (5, 20, 60):
        A = [[1] * n for _ in range(n)]
        r, ops = caso7_multiplicar_matrices(A, A)
        fila("matriz", n, ops, n ** 3)

    print("\nCaso 8  Función auxiliar  peor O(n·m)")
    for n in (10, 100, 1_000):
        A = list(range(n, 2 * n))       # ningún elemento está en B -> peor caso
        B = list(range(n))
        r, ops = caso8_interseccion(A, B)
        fila("inter", n, ops, n * n)
    A = [0] * 1000; B = list(range(1000))   # siempre está al inicio -> mejor caso
    r, ops = caso8_interseccion(A, B)
    print(f"  mejor caso: m=1000 -> comparaciones={ops} (= m)")

    print("\nCaso 9  Recursivo potencia rápida  Θ(log n)")
    for n in (10, 1_000, 1_000_000):
        r, llamadas = caso9_potencia_rapida(2, n)
        fila("pot", n, llamadas, math.floor(math.log2(n)) + 2)

    print("\nCaso 10 Recursivo Fibonacci  Θ(φ^n)")
    for n in (5, 10, 20, 25):
        r, llamadas = caso10_fibonacci(n)
        fila("fib", n, llamadas, 2 * fib_iter(n + 1) - 1)


if __name__ == "__main__":
    main()

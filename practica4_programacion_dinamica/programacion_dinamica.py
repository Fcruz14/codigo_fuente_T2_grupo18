# -*- coding: utf-8 -*-
"""
T2 - PRÁCTICA 4: Programación dinámica - Problema de la Mochila 0/1 y Algoritmo de Floyd
Autor: Franklin Cruz Hurtado (N00479340) - Grupo 18
Ejecución: python3 programacion_dinamica.py        -> menú
           python3 programacion_dinamica.py --demo -> casos de prueba (evidencias)
"""
import sys

INF = float("inf")


# ==================================================================
# PROBLEMA DE LA MOCHILA 0/1
# Cada objeto se toma completo o no se toma. Se busca el mayor valor sin
# superar la capacidad.
# Estado      : dp[i][w] = mejor valor usando los primeros i objetos con capacidad w
# Caso base   : dp[0][w] = 0 (sin objetos) y dp[i][0] = 0 (sin capacidad)
# Recurrencia : dp[i][w] = dp[i-1][w]                                   si peso_i > w
#               dp[i][w] = max(dp[i-1][w], dp[i-1][w - peso_i] + valor_i)  en otro caso
# Complejidad : O(n · W) en tiempo y en espacio (tabla de (n+1) x (W+1))
# ==================================================================
def mochila(objetos, capacidad):
    """objetos: lista de (nombre, peso, valor). Devuelve valor máximo, elegidos y tabla."""
    n = len(objetos)
    dp = [[0] * (capacidad + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        _, peso, valor = objetos[i - 1]
        for w in range(capacidad + 1):
            dp[i][w] = dp[i - 1][w]                          # opción 1: no tomar el objeto i
            if peso <= w and dp[i - 1][w - peso] + valor > dp[i][w]:
                dp[i][w] = dp[i - 1][w - peso] + valor       # opción 2: tomarlo
    # Reconstrucción: si el valor cambió respecto a la fila anterior, el objeto se tomó
    elegidos, w = [], capacidad
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            elegidos.append(objetos[i - 1])
            w -= objetos[i - 1][1]
    return dp[n][capacidad], elegidos[::-1], dp


def mostrar_tabla_mochila(objetos, capacidad, dp):
    print("  Tabla dp[i][w] (filas = objetos considerados, columnas = capacidad w):")
    print("  " + f"{'i / w':<14}" + "".join(f"{w:>4}" for w in range(capacidad + 1)))
    for i in range(len(objetos) + 1):
        nombre = "0 (ninguno)" if i == 0 else f"{i} {objetos[i - 1][0]}"
        print("  " + f"{nombre:<14}" + "".join(f"{v:>4}" for v in dp[i]))


def mochila_fuerza_bruta(objetos, capacidad):
    """Prueba las 2^n combinaciones (sólo para comprobar el resultado de la DP)."""
    mejor = 0
    for mascara in range(1 << len(objetos)):
        p = sum(o[1] for k, o in enumerate(objetos) if mascara >> k & 1)
        v = sum(o[2] for k, o in enumerate(objetos) if mascara >> k & 1)
        if p <= capacidad:
            mejor = max(mejor, v)
    return mejor, 1 << len(objetos)


# Caso de prueba: equipos para cargar en una camioneta de reparto (peso en kg, valor en cientos de S/)
OBJETOS = [("Laptop", 3, 25), ("Monitor", 4, 30), ("Impresora", 5, 32), ("Tablet", 2, 15), ("Router", 1, 8), ("Proyector", 6, 40)]
CAPACIDAD = 12


# ==================================================================
# ALGORITMO DE FLOYD (Floyd-Warshall): caminos mínimos entre TODOS los pares
# Estado      : D_k[i][j] = distancia mínima de i a j usando sólo los nodos 0..k como intermedios
# Caso base   : D_{-1} = matriz de adyacencia (0 en la diagonal, ∞ si no hay arista)
# Recurrencia : D_k[i][j] = min( D_{k-1}[i][j], D_{k-1}[i][k] + D_{k-1}[k][j] )
# Matriz auxiliar P[i][j] = siguiente nodo en el camino (para reconstruir rutas)
# Complejidad : O(V³) en tiempo y O(V²) en espacio
# ==================================================================
def floyd(nodos, aristas, registrar=False):
    n = len(nodos)
    idx = {v: i for i, v in enumerate(nodos)}
    D = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    P = [[j if i == j else None for j in range(n)] for i in range(n)]
    for u, v, w in aristas:                     # grafo dirigido
        D[idx[u]][idx[v]] = w
        P[idx[u]][idx[v]] = idx[v]
    historial = [("D0 (matriz inicial)", [fila[:] for fila in D])]
    for k in range(n):                          # se permite pasar por el nodo k
        for i in range(n):
            for j in range(n):
                if D[i][k] + D[k][j] < D[i][j]:
                    D[i][j] = D[i][k] + D[k][j]
                    P[i][j] = P[i][k]           # para ir a j, primero se va hacia k
        historial.append((f"D{k + 1} (intermedio {nodos[k]})", [fila[:] for fila in D]))
    return D, P, historial


def camino_floyd(nodos, P, origen, destino):
    i, j = nodos.index(origen), nodos.index(destino)
    if P[i][j] is None:
        return []
    camino = [origen]
    while i != j:
        i = P[i][j]
        camino.append(nodos[i])
    return camino


def mostrar_matriz(nombre, nodos, M):
    print(f"  {nombre}")
    print("       " + "".join(f"{v:>6}" for v in nodos))
    for v, fila in zip(nodos, M):
        print(f"    {v:<3}" + "".join(f"{('∞' if x == INF else x):>6}" for x in fila))


# Caso de prueba: 5 almacenes y tiempos de viaje en minutos (dirigido)
NODOS = ["A", "B", "C", "D", "E"]
ARISTAS = [("A", "B", 3), ("A", "C", 8), ("A", "E", 14), ("B", "D", 1), ("B", "E", 7),
           ("C", "B", 4), ("D", "A", 2), ("D", "C", 5), ("E", "D", 6)]


# ==================================================================
# DEMOSTRACIÓN Y MENÚ
# ==================================================================
def demo_mochila():
    print("=" * 74 + f"\n MOCHILA 0/1 - capacidad {CAPACIDAD} kg\n" + "=" * 74)
    print(f"  {'N°':<3}{'Objeto':<11}{'Peso (kg)':>10}{'Valor':>7}")
    for i, (nom, p, v) in enumerate(OBJETOS, 1):
        print(f"  {i:<3}{nom:<11}{p:>10}{v:>7}")
    maximo, elegidos, dp = mochila(OBJETOS, CAPACIDAD)
    print()
    mostrar_tabla_mochila(OBJETOS, CAPACIDAD, dp)
    print(f"\n  Valor máximo: {maximo}")
    print(f"  Objetos elegidos: {', '.join(o[0] for o in elegidos)}")
    print(f"  Peso usado: {sum(o[1] for o in elegidos)} de {CAPACIDAD} kg")
    fb, combinaciones = mochila_fuerza_bruta(OBJETOS, CAPACIDAD)
    print(f"  Comprobación por fuerza bruta: {fb} (revisó {combinaciones} combinaciones; "
          f"la DP llenó {(len(OBJETOS) + 1) * (CAPACIDAD + 1)} celdas)")
    voraz = sorted(OBJETOS, key=lambda o: o[2] / o[1], reverse=True)
    peso = valor = 0
    for o in voraz:
        if peso + o[1] <= CAPACIDAD:
            peso += o[1]; valor += o[2]
    print(f"  Estrategia voraz (mejor valor/peso primero) obtendría: {valor} -> no es óptima")


def demo_floyd():
    print("\n" + "=" * 74 + "\n ALGORITMO DE FLOYD - 5 almacenes (tiempos en minutos, grafo dirigido)\n" + "=" * 74)
    print("  Aristas:", ", ".join(f"{u}->{v}({w})" for u, v, w in ARISTAS))
    D, P, hist = floyd(NODOS, ARISTAS)
    for nombre, M in hist:
        mostrar_matriz(nombre, NODOS, M)
    print("\n  Rutas mínimas obtenidas (reconstruidas con la matriz de siguientes P):")
    for o, d in (("A", "C"), ("A", "E"), ("C", "A"), ("E", "B"), ("C", "E")):
        cam = camino_floyd(NODOS, P, o, d)
        print(f"    {o} -> {d}: {' -> '.join(cam):<20} tiempo = {D[NODOS.index(o)][NODOS.index(d)]} min")


def menu():
    while True:
        print("\n" + "=" * 46 + "\n  PROGRAMACIÓN DINÁMICA - GRUPO 18\n" + "=" * 46)
        print("  1) Problema de la mochila (caso de prueba)")
        print("  2) Mochila con datos propios")
        print("  3) Algoritmo de Floyd (caso de prueba)")
        print("  0) Salir")
        op = input("  Opción: ").strip()
        try:
            if op == "1":
                demo_mochila()
            elif op == "2":
                n = int(input("  Cantidad de objetos: "))
                objs = []
                for i in range(n):
                    p, v = map(int, input(f"  Objeto {i + 1} - peso y valor (ej. 3 25): ").split())
                    objs.append((f"Obj{i + 1}", p, v))
                cap = int(input("  Capacidad: "))
                maximo, eleg, dp = mochila(objs, cap)
                mostrar_tabla_mochila(objs, cap, dp)
                print(f"  Valor máximo: {maximo} | elegidos: {', '.join(o[0] for o in eleg)}")
            elif op == "3":
                demo_floyd()
            elif op == "0":
                break
            else:
                print("  Opción no válida")
        except ValueError:
            print("  Dato no válido")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo_mochila(); demo_floyd()
    else:
        menu()

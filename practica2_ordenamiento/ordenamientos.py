# -*- coding: utf-8 -*-
"""
T2 - PRÁCTICA 2: Implementación de algoritmos de ordenamiento con menú interactivo
Autor: Franklin Cruz Hurtado (N00479340) - Grupo 18

Restricción cumplida: NO se usa sorted(), list.sort() ni librerías de ordenamiento
dentro de los algoritmos. Cada función recibe una lista, la ordena sobre una copia
y devuelve (lista_ordenada, comparaciones, intercambios_o_movimientos).
"""
import random
import sys
import time

sys.setrecursionlimit(100_000)


class Contador:
    """Lleva la cuenta de comparaciones entre elementos y de intercambios/movimientos."""
    def __init__(self):
        self.comp = 0
        self.mov = 0


# ------------------------------------------------------------------
# 1. Burbuja (con bandera): compara vecinos y "sube" el mayor al final.
#    Mejor Θ(n) (ya ordenado), promedio y peor Θ(n²).
# ------------------------------------------------------------------
def burbuja(datos):
    a = list(datos); c = Contador(); n = len(a)
    for i in range(n - 1):
        hubo_cambio = False
        for j in range(n - 1 - i):
            c.comp += 1
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                c.mov += 1
                hubo_cambio = True
        if not hubo_cambio:          # si no hubo intercambios ya está ordenado
            break
    return a, c.comp, c.mov


# ------------------------------------------------------------------
# 2. Inserción: inserta cada elemento en su lugar dentro de la parte ordenada.
#    Mejor Θ(n), promedio y peor Θ(n²). Movimientos = desplazamientos.
# ------------------------------------------------------------------
def insercion(datos):
    a = list(datos); c = Contador()
    for i in range(1, len(a)):
        clave = a[i]
        j = i - 1
        while j >= 0:
            c.comp += 1
            if a[j] > clave:
                a[j + 1] = a[j]      # desplaza a la derecha
                c.mov += 1
                j -= 1
            else:
                break
        a[j + 1] = clave
    return a, c.comp, c.mov


# ------------------------------------------------------------------
# 3. Selección: busca el mínimo del resto y lo coloca en la posición i.
#    Θ(n²) comparaciones en todos los casos, a lo más n-1 intercambios.
# ------------------------------------------------------------------
def seleccion(datos):
    a = list(datos); c = Contador(); n = len(a)
    for i in range(n - 1):
        minimo = i
        for j in range(i + 1, n):
            c.comp += 1
            if a[j] < a[minimo]:
                minimo = j
        if minimo != i:
            a[i], a[minimo] = a[minimo], a[i]
            c.mov += 1
    return a, c.comp, c.mov


# ------------------------------------------------------------------
# 4. Quicksort (partición de Hoare, pivote = elemento central).
#    Mejor y promedio Θ(n log n), peor O(n²) (muy improbable con pivote central).
# ------------------------------------------------------------------
def quicksort(datos):
    a = list(datos); c = Contador()

    def particion(lo, hi):
        pivote = a[(lo + hi) // 2]
        i, j = lo - 1, hi + 1
        while True:
            i += 1
            c.comp += 1
            while a[i] < pivote:
                i += 1; c.comp += 1
            j -= 1
            c.comp += 1
            while a[j] > pivote:
                j -= 1; c.comp += 1
            if i >= j:
                return j
            a[i], a[j] = a[j], a[i]
            c.mov += 1

    def qs(lo, hi):
        if lo < hi:
            p = particion(lo, hi)
            qs(lo, p)
            qs(p + 1, hi)

    qs(0, len(a) - 1)
    return a, c.comp, c.mov


# ------------------------------------------------------------------
# 5. Mergesort: divide en mitades, ordena recursivamente y mezcla.
#    Θ(n log n) en todos los casos. Espacio auxiliar O(n).
#    Movimientos = escrituras de elementos durante la mezcla.
# ------------------------------------------------------------------
def mergesort(datos):
    a = list(datos); c = Contador()

    def ms(v):
        if len(v) <= 1:
            return v
        m = len(v) // 2
        izq, der = ms(v[:m]), ms(v[m:])
        res = []
        i = j = 0
        while i < len(izq) and j < len(der):
            c.comp += 1
            if izq[i] <= der[j]:
                res.append(izq[i]); i += 1
            else:
                res.append(der[j]); j += 1
            c.mov += 1
        while i < len(izq):
            res.append(izq[i]); i += 1; c.mov += 1
        while j < len(der):
            res.append(der[j]); j += 1; c.mov += 1
        return res

    return ms(a), c.comp, c.mov


ALGORITMOS = {
    "1": ("Burbuja", burbuja),
    "2": ("Insercion", insercion),
    "3": ("Seleccion", seleccion),
    "4": ("Quicksort", quicksort),
    "5": ("Mergesort", mergesort),
}


# ------------------------------------------------------------------
# Generación de conjuntos de datos
# ------------------------------------------------------------------
def generar(tipo, n, semilla=18):
    rnd = random.Random(semilla)
    if tipo == "aleatorio":
        return [rnd.randint(0, n * 10) for _ in range(n)]
    if tipo == "ascendente":
        return list(range(n))
    if tipo == "descendente":
        return list(range(n, 0, -1))
    if tipo == "repetidos":           # sólo 10 valores distintos
        return [rnd.randint(0, 9) for _ in range(n)]
    raise ValueError(tipo)


def esta_ordenada(v):
    """Verificación manual del resultado (sin usar sorted)."""
    return all(v[i] <= v[i + 1] for i in range(len(v) - 1))


def misma_multiconjunto(original, ordenada):
    """Verifica que no se perdieron ni agregaron elementos (conteo de frecuencias)."""
    f = {}
    for x in original:
        f[x] = f.get(x, 0) + 1
    for x in ordenada:
        f[x] = f.get(x, 0) - 1
    return all(v == 0 for v in f.values())


def ejecutar(clave, datos, mostrar=True):
    nombre, f = ALGORITMOS[clave]
    t0 = time.perf_counter()
    res, comp, mov = f(datos)
    t = time.perf_counter() - t0
    ok = esta_ordenada(res) and misma_multiconjunto(datos, res)
    if mostrar:
        vista = res if len(res) <= 20 else res[:10] + ["..."] + res[-5:]
        print(f"  {nombre:<12} t={t*1000:9.3f} ms  comp={comp:<10} mov={mov:<10} "
              f"correcto={'SI' if ok else 'NO'}")
        print(f"     resultado: {vista}")
    return nombre, t, comp, mov, ok


def leer(msg):
    """Lee una opción; repite el valor sólo si la entrada viene de un archivo (evidencias)."""
    valor = input(msg).strip()
    if not sys.stdin.isatty():
        print(valor)
    return valor


def comparar(tamanos=(100, 1000, 5000)):
    """Ejecuta los 5 algoritmos sobre la MISMA lista aleatoria para cada tamaño."""
    print(f"\n {'n':>6} | {'Algoritmo':<10} | {'Tiempo (ms)':>11} | {'Comparaciones':>13} | {'Movimientos':>11} | OK")
    print(" " + "-" * 70)
    for n in tamanos:
        datos = generar("aleatorio", n)
        for k in ALGORITMOS:
            nombre, t, comp, mov, ok = ejecutar(k, datos, mostrar=False)
            print(f" {n:>6} | {nombre:<10} | {t * 1000:>11.2f} | {comp:>13} | {mov:>11} | {'SI' if ok else 'NO'}")
        print(" " + "-" * 70)


def menu():
    datos = generar("aleatorio", 15)
    while True:
        print("\n" + "=" * 60)
        print(" MENÚ DE ORDENAMIENTO   (datos actuales: n =", len(datos), ")")
        print("=" * 60)
        print(" Datos:", datos if len(datos) <= 20 else str(datos[:20]) + " ...")
        print(" 1) Burbuja   2) Inserción   3) Selección   4) Quicksort   5) Mergesort")
        print(" 6) Ejecutar TODOS con los mismos datos")
        print(" 7) Generar nuevos datos      8) Comparar con n = 100, 1000 y 5000")
        print(" 0) Salir")
        op = leer(" Opción: ")
        if op == "0":
            print(" Fin del programa.")
            break
        elif op in ALGORITMOS:
            ejecutar(op, datos)
        elif op == "6":
            for k in ALGORITMOS:
                ejecutar(k, datos)
        elif op == "7":
            try:
                tipo = leer(" Tipo (aleatorio/ascendente/descendente/repetidos): ")
                n = int(leer(" Tamaño n: "))
                datos = generar(tipo, n)
            except ValueError:
                print(" Dato no válido.")
        elif op == "8":
            comparar()
        else:
            print(" Opción no válida.")


if __name__ == "__main__":
    menu()

# -*- coding: utf-8 -*-
"""
T2 - PRÁCTICA 3: Salto del Caballo (Knight's Tour) con backtracking e interfaz Tkinter
Autor: Franklin Cruz Hurtado (N00479340) - Grupo 18

El caballo debe recorrer TODAS las casillas del tablero una sola vez.
Ejecución: python3 caballo_gui.py      |  python3 caballo_gui.py --demo (consola)
"""
import sys
import time

sys.setrecursionlimit(10_000)
MOVS = [(2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1)]   # 8 saltos en "L"


# ------------------------------------------------------------------
# Backtracking:
#   - elegir: colocar el caballo en una casilla libre a la que puede saltar
#   - explorar: intentar completar el recorrido desde esa casilla
#   - deshacer: si no se llega a cubrir todo el tablero, liberar la casilla
# Heurística de Warnsdorff (opcional): probar primero las casillas con MENOS
# salidas libres; reduce muchísimo los retrocesos.
# Peor caso sin heurística: O(8^(n²)).
# ------------------------------------------------------------------
def salto_caballo(n, inicio=(0, 0), warnsdorff=True, limite=5_000_000):
    tablero = [[0] * n for _ in range(n)]          # 0 = libre; k = número de salto
    est = {"retrocesos": 0, "intentos": 0}

    def libres(f, c):
        return [(f + df, c + dc) for df, dc in MOVS
                if 0 <= f + df < n and 0 <= c + dc < n and tablero[f + df][c + dc] == 0]

    def bt(f, c, paso):
        tablero[f][c] = paso                       # elegir
        if paso == n * n:                          # caso base: tablero completo
            return True
        candidatos = libres(f, c)
        if warnsdorff:
            candidatos.sort(key=lambda p: len(libres(*p)))
        for nf, nc in candidatos:
            est["intentos"] += 1
            if est["intentos"] > limite:
                return False
            if bt(nf, nc, paso + 1):               # explorar
                return True
        tablero[f][c] = 0                          # deshacer (backtrack)
        est["retrocesos"] += 1
        return False

    t0 = time.perf_counter()
    ok = bt(inicio[0], inicio[1], 1)
    est["tiempo_ms"] = (time.perf_counter() - t0) * 1000
    return ok, tablero, est


# ------------------------------------------------------------------
# Interfaz gráfica
# ------------------------------------------------------------------
def iniciar_gui():
    import tkinter as tk
    from tkinter import ttk, messagebox

    CEL = 56
    raiz = tk.Tk()
    raiz.title("Salto del Caballo - Grupo 18")
    raiz.geometry("700x640")
    tk.Label(raiz, text="Salto del Caballo (backtracking)", font=("Arial", 15, "bold"),
             bg="#1F3864", fg="white", pady=6).pack(fill="x")
    barra = ttk.Frame(raiz, padding=6); barra.pack(fill="x")
    ttk.Label(barra, text="Tamaño (5-8):").pack(side="left")
    caja = ttk.Spinbox(barra, from_=5, to=8, width=4); caja.set(8); caja.pack(side="left", padx=4)
    usar_h = tk.BooleanVar(value=True)
    ttk.Checkbutton(barra, text="Heurística de Warnsdorff", variable=usar_h).pack(side="left", padx=8)
    lienzo = tk.Canvas(raiz, width=8 * CEL, height=8 * CEL, highlightthickness=0); lienzo.pack(pady=6)
    info = ttk.Label(raiz, text="Haga clic en una casilla para elegir el inicio", font=("Arial", 11, "bold"),
                     foreground="#1F3864", justify="center"); info.pack()
    estado = {"n": 8, "inicio": (0, 0), "orden": [], "i": 0, "job": None}

    def dibujar(hasta=0):
        n = estado["n"]
        lienzo.config(width=n * CEL, height=n * CEL); lienzo.delete("all")
        pos = {}
        for k, (f, c) in enumerate(estado["orden"][:hasta], 1):
            pos[(f, c)] = k
        for f in range(n):                          # casillas (verdes = ya visitadas)
            for c in range(n):
                color = "#F0D9B5" if (f + c) % 2 == 0 else "#B58863"
                if (f, c) in pos:
                    color = "#9FD3A8" if (f + c) % 2 == 0 else "#6DB37A"
                lienzo.create_rectangle(c * CEL, f * CEL, (c + 1) * CEL, (f + 1) * CEL, fill=color, outline="")
        puntos = [(c * CEL + CEL / 2, f * CEL + CEL / 2) for f, c in estado["orden"][:hasta]]
        if len(puntos) > 1:                         # recorrido del caballo
            lienzo.create_line(*[v for p in puntos for v in p], fill="#C62828", width=1.2)
        for (f, c), k in pos.items():               # número de salto sobre un círculo blanco
            x, y = c * CEL + CEL / 2, f * CEL + CEL / 2
            ultimo = k == hasta
            lienzo.create_oval(x - 14, y - 14, x + 14, y + 14, fill="#1F3864" if ultimo else "white", outline="#555555")
            lienzo.create_text(x, y, text=str(k), font=("Arial", 11, "bold"), fill="white" if ultimo else "black")
        if hasta == 0:                              # posición inicial elegida
            f0, c0 = estado["inicio"]
            x, y = c0 * CEL + CEL / 2, f0 * CEL + CEL / 2
            lienzo.create_oval(x - 16, y - 16, x + 16, y + 16, fill="#1F3864", outline="")
            lienzo.create_text(x, y, text="C", font=("Arial", 13, "bold"), fill="white")

    def clic(ev):
        f, c = ev.y // CEL, ev.x // CEL
        if f < estado["n"] and c < estado["n"] and not estado["job"]:
            estado.update(inicio=(f, c), orden=[], i=0)
            info.config(text=f"Inicio en fila {f + 1}, columna {c + 1}. Presione 'Resolver'")
            dibujar()

    def cambiar_tam():
        estado.update(n=int(caja.get()), inicio=(0, 0), orden=[], i=0); dibujar()

    def resolver_gui():
        n = int(caja.get())
        if estado["n"] != n:
            estado.update(n=n, inicio=(0, 0))
        if not usar_h.get() and n > 6:
            if not messagebox.askyesno("Aviso", "Sin heurística en tableros grandes puede tardar mucho. ¿Continuar?"):
                return
        ok, tab, est = salto_caballo(n, estado["inicio"], usar_h.get())
        if not ok:
            info.config(text=f"No se encontró recorrido desde esa casilla ({est['retrocesos']} retrocesos)"); return
        orden = sorted(((tab[f][c], (f, c)) for f in range(n) for c in range(n)))
        estado.update(orden=[p for _, p in orden], i=0, est=est)
        animar()

    def mostrar_info(i):
        e = estado["est"]
        info.config(text=f"Salto {i} de {estado['n'] ** 2}   |   retrocesos: {e['retrocesos']}   |   "
                         f"tiempo del algoritmo: {e['tiempo_ms']:.1f} ms")

    def animar():
        estado["i"] += 1
        dibujar(estado["i"])
        e = estado["est"]
        mostrar_info(estado["i"])
        if estado["i"] < len(estado["orden"]):
            estado["job"] = raiz.after(60, animar)
        else:
            estado["job"] = None

    bot = ttk.Frame(barra); bot.pack(side="left")
    ttk.Button(bot, text="Resolver", command=resolver_gui).pack(side="left")
    ttk.Button(bot, text="Aplicar tamaño", command=cambiar_tam).pack(side="left", padx=4)
    lienzo.bind("<Button-1>", clic)
    dibujar()
    raiz.control = {"estado": estado, "caja": caja, "usar_h": usar_h, "dibujar": dibujar, "resolver": resolver_gui, "info": mostrar_info}
    return raiz


def demo():
    print("=" * 66 + "\n SALTO DEL CABALLO - recorrido 8x8 desde la esquina (1,1)\n" + "=" * 66)
    ok, tab, est = salto_caballo(8, (0, 0), True)
    for fila in tab:
        print("  " + " ".join(f"{v:>3}" for v in fila))
    print(f" Recorrido completo: {'SI' if ok else 'NO'} | retrocesos: {est['retrocesos']} | "
          f"tiempo: {est['tiempo_ms']:.2f} ms")
    print("\n Comparación con y sin heurística (inicio en la esquina):")
    print(f" {'n':>2} | {'Heurística':<11} | {'¿Completo?':<10} | {'Retrocesos':>11} | {'Tiempo (ms)':>11}")
    for n in (5, 6, 7, 8):
        for h in (True, False):
            if not h and n > 6:
                print(f" {n:>2} | {'No':<11} | {'-':<10} | {'(se omite: crecimiento exponencial)':>26}")
                continue
            ok, _, e = salto_caballo(n, (0, 0), h)
            print(f" {n:>2} | {'Sí' if h else 'No':<11} | {'SI' if ok else 'NO':<10} | {e['retrocesos']:>11} | {e['tiempo_ms']:>11.2f}")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
    else:
        iniciar_gui().mainloop()

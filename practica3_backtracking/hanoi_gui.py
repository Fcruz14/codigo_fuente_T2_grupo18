# -*- coding: utf-8 -*-
"""
T2 - PRÁCTICA 3: Torres de Hanoi con interfaz gráfica (Tkinter)
Autor: Franklin Cruz Hurtado (N00479340) - Grupo 18

Reglas: mover todos los discos de la torre A a la C, moviendo un disco a la vez y
sin colocar nunca un disco grande sobre uno más pequeño.
Ejecución: python3 hanoi_gui.py      |  python3 hanoi_gui.py --demo (consola)
"""
import sys


# ------------------------------------------------------------------
# Algoritmo recursivo (divide el problema en subproblemas y "regresa"
# al terminar cada uno, igual que el esquema de backtracking):
#   1) mover n-1 discos de origen a auxiliar
#   2) mover el disco más grande de origen a destino
#   3) mover n-1 discos de auxiliar a destino
# Recurrencia: T(n) = 2T(n-1) + 1, T(1) = 1  ->  T(n) = 2^n - 1  ->  O(2^n)
# ------------------------------------------------------------------
def hanoi(n, origen, destino, auxiliar, movimientos):
    if n == 0:                                   # caso base: no hay discos que mover
        return
    hanoi(n - 1, origen, auxiliar, destino, movimientos)
    movimientos.append((n, origen, destino))     # mover el disco n
    hanoi(n - 1, auxiliar, destino, origen, movimientos)


def resolver(n):
    movs = []
    hanoi(n, "A", "C", "B", movs)
    return movs


# ------------------------------------------------------------------
# Interfaz gráfica
# ------------------------------------------------------------------
def iniciar_gui():
    import tkinter as tk
    from tkinter import ttk

    COLORES = ["#E74C3C", "#E67E22", "#F1C40F", "#2ECC71", "#1ABC9C", "#3498DB", "#9B59B6", "#34495E"]
    ANCHO, ALTO = 720, 330
    X_TORRE = {"A": 140, "B": 360, "C": 580}
    BASE_Y = 290

    raiz = tk.Tk()
    raiz.title("Torres de Hanoi - Grupo 18")
    raiz.geometry("760x560")
    tk.Label(raiz, text="Torres de Hanoi", font=("Arial", 15, "bold"), bg="#1F3864", fg="white", pady=6).pack(fill="x")
    barra = ttk.Frame(raiz, padding=6); barra.pack(fill="x")
    ttk.Label(barra, text="Número de discos (1-8):").pack(side="left")
    caja = ttk.Spinbox(barra, from_=1, to=8, width=4); caja.set(4); caja.pack(side="left", padx=4)
    ttk.Label(barra, text="Velocidad (ms):").pack(side="left", padx=(12, 0))
    vel = ttk.Spinbox(barra, from_=50, to=2000, increment=50, width=6); vel.set(400); vel.pack(side="left", padx=4)
    lienzo = tk.Canvas(raiz, width=ANCHO, height=ALTO, bg="white", highlightthickness=0); lienzo.pack(pady=4)
    info = ttk.Label(raiz, text="", font=("Arial", 11, "bold"), foreground="#1F3864"); info.pack()
    lista = tk.Listbox(raiz, height=6, width=60, font=("Courier", 10)); lista.pack(pady=4)
    estado = {"torres": {}, "movs": [], "i": 0, "job": None, "n": 0}

    def dibujar():
        lienzo.delete("all")
        lienzo.create_rectangle(40, BASE_Y, ANCHO - 40, BASE_Y + 14, fill="#5D4037", outline="")
        for t, x in X_TORRE.items():
            lienzo.create_rectangle(x - 5, 60, x + 5, BASE_Y, fill="#8D6E63", outline="")
            lienzo.create_text(x, BASE_Y + 28, text=f"Torre {t}", font=("Arial", 11, "bold"))
            for nivel, disco in enumerate(estado["torres"][t]):
                w = 30 + disco * 22
                y = BASE_Y - (nivel + 1) * 26
                lienzo.create_rectangle(x - w / 2, y, x + w / 2, y + 24, fill=COLORES[disco - 1], outline="black")
                lienzo.create_text(x, y + 12, text=str(disco), fill="white", font=("Arial", 10, "bold"))

    def reiniciar():
        if estado["job"]:
            raiz.after_cancel(estado["job"]); estado["job"] = None
        try:
            n = max(1, min(8, int(caja.get())))
        except ValueError:
            n = 3
        estado.update(n=n, torres={"A": list(range(n, 0, -1)), "B": [], "C": []}, movs=resolver(n), i=0)
        lista.delete(0, "end")
        info.config(text=f"{n} discos -> se necesitan 2^{n} - 1 = {2 ** n - 1} movimientos")
        dibujar()

    def paso():
        if estado["i"] >= len(estado["movs"]):
            info.config(text=f"¡Resuelto! {len(estado['movs'])} movimientos = 2^{estado['n']} - 1")
            estado["job"] = None
            return False
        disco, o, d = estado["movs"][estado["i"]]
        estado["torres"][d].append(estado["torres"][o].pop())     # mover el disco de o a d
        estado["i"] += 1
        lista.insert("end", f"{estado['i']:>3}. Mover disco {disco} de {o} a {d}"); lista.see("end")
        info.config(text=f"Movimiento {estado['i']} de {len(estado['movs'])}")
        dibujar()
        return True

    def animar():
        if paso():
            estado["job"] = raiz.after(int(vel.get()), animar)

    def resolver_animado():
        reiniciar(); estado["job"] = raiz.after(300, animar)

    bot = ttk.Frame(barra); bot.pack(side="left", padx=10)
    ttk.Button(bot, text="Resolver", command=resolver_animado).pack(side="left")
    ttk.Button(bot, text="Paso a paso", command=paso).pack(side="left", padx=4)
    ttk.Button(bot, text="Reiniciar", command=reiniciar).pack(side="left")
    reiniciar()
    raiz.control = {"reiniciar": reiniciar, "paso": paso, "caja": caja, "estado": estado}
    return raiz


def demo():
    print("=" * 60 + "\n TORRES DE HANOI - movimientos para n = 3\n" + "=" * 60)
    for i, (d, o, de) in enumerate(resolver(3), 1):
        print(f"  {i}. Mover disco {d} de {o} a {de}")
    print("\n  n | movimientos obtenidos | 2^n - 1")
    for n in range(1, 11):
        print(f" {n:>2} | {len(resolver(n)):>21} | {2 ** n - 1:>7}")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
    else:
        iniciar_gui().mainloop()

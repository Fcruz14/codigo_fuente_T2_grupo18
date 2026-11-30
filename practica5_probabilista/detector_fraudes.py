# -*- coding: utf-8 -*-
"""
T2 - PRÁCTICA 5: Detector probabilista de fraudes bancarios (Tkinter + matplotlib)
Autor: Franklin Cruz Hurtado (N00479340) - Grupo 18

Modelo: probabilidades condicionales (Naive Bayes simplificado)
  P(F | x) = P(F)·Π P(xi|F) / [ P(F)·Π P(xi|F) + P(¬F)·Π P(xi|¬F) ]
Ejecución: python3 detector_fraudes.py        -> interfaz gráfica
           python3 detector_fraudes.py --demo -> evidencias por consola
Requisito: pip3 install matplotlib
"""
import sys
from datetime import datetime

P_FRAUDE = 0.05                                 # probabilidad previa: 5 % de operaciones son fraude
# Para cada variable: categoría -> (P(categoría | fraude), P(categoría | legítima))
# Valores de referencia; en un banco real se estiman con datos históricos.
TABLAS = {
    "monto":      {"Bajo (< S/ 500)": (0.15, 0.60), "Medio (S/ 500-3000)": (0.35, 0.32), "Alto (> S/ 3000)": (0.50, 0.08)},
    "hora":       {"Horario normal (6-22 h)": (0.40, 0.90), "Madrugada (23-5 h)": (0.60, 0.10)},
    "frecuencia": {"Baja (0-2 en 1 h)": (0.20, 0.70), "Media (3-5 en 1 h)": (0.30, 0.25), "Alta (> 5 en 1 h)": (0.50, 0.05)},
    "ubicacion":  {"Ciudad habitual": (0.25, 0.85), "Otra ciudad del país": (0.30, 0.12), "Extranjero": (0.45, 0.03)},
}
UBICACIONES = list(TABLAS["ubicacion"])
COLORES = {"Bajo": "#2E7D32", "Medio": "#F9A825", "Alto": "#C62828"}


def categorizar(monto, hora, frecuencia, ubicacion):
    """Convierte los datos de la operación en categorías de las tablas."""
    m = "Bajo (< S/ 500)" if monto < 500 else ("Medio (S/ 500-3000)" if monto <= 3000 else "Alto (> S/ 3000)")
    h = "Horario normal (6-22 h)" if 6 <= hora <= 22 else "Madrugada (23-5 h)"
    f = "Baja (0-2 en 1 h)" if frecuencia <= 2 else ("Media (3-5 en 1 h)" if frecuencia <= 5 else "Alta (> 5 en 1 h)")
    return {"monto": m, "hora": h, "frecuencia": f, "ubicacion": ubicacion}


def probabilidad_fraude(monto, hora, frecuencia, ubicacion):
    """Teorema de Bayes suponiendo independencia entre variables ('naive'). O(v)."""
    cats = categorizar(monto, hora, frecuencia, ubicacion)
    v_fraude, v_legit = P_FRAUDE, 1 - P_FRAUDE
    for variable, categoria in cats.items():
        p_f, p_l = TABLAS[variable][categoria]
        v_fraude *= p_f                          # evidencia a favor de fraude
        v_legit *= p_l                           # evidencia a favor de operación normal
    return v_fraude / (v_fraude + v_legit), cats


def nivel_riesgo(p):
    """Bajo < 30 % <= Medio < 70 % <= Alto."""
    return "Bajo" if p < 0.30 else ("Medio" if p < 0.70 else "Alto")


TRANSACCIONES_EJEMPLO = [   # (monto, hora, frecuencia, ubicación)
    (120, 10, 1, "Ciudad habitual"), (850, 15, 2, "Ciudad habitual"), (4500, 14, 4, "Otra ciudad del país"),
    (300, 3, 1, "Ciudad habitual"), (6200, 2, 7, "Extranjero"), (1500, 20, 6, "Otra ciudad del país"),
    (90, 9, 0, "Ciudad habitual"), (3800, 23, 3, "Extranjero"),
]


def iniciar_gui():
    import tkinter as tk
    from tkinter import ttk, messagebox, scrolledtext
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    raiz = tk.Tk()
    raiz.title("Detector Probabilista de Fraudes - Grupo 18")
    raiz.geometry("1000x600")
    tk.Label(raiz, text="Detector Probabilista de Fraudes Bancarios", font=("Arial", 15, "bold"),
             bg="#1F3864", fg="white", pady=7).pack(fill="x")
    t2 = ttk.Frame(raiz, padding=10); t2.pack(fill="both", expand=True)
    historial = []

    form = ttk.LabelFrame(t2, text="Nueva transacción", padding=8); form.grid(row=0, column=0, sticky="nw")
    campos = {}
    for i, (txt, w) in enumerate([("Monto (S/)", ttk.Entry(form, width=12)),
                                  ("Hora (0-23)", ttk.Spinbox(form, from_=0, to=23, width=10)),
                                  ("Operaciones en la última hora", ttk.Spinbox(form, from_=0, to=50, width=10)),
                                  ("Ubicación", ttk.Combobox(form, values=UBICACIONES, state="readonly", width=20))]):
        ttk.Label(form, text=txt).grid(row=i, column=0, sticky="w", pady=2)
        w.grid(row=i, column=1, sticky="w", pady=2, padx=4); campos[txt] = w
    campos["Monto (S/)"].insert(0, "4500"); campos["Hora (0-23)"].set(14)
    campos["Operaciones en la última hora"].set(4); campos["Ubicación"].current(1)

    indicador = tk.Label(t2, text="RIESGO: -", font=("Arial", 16, "bold"), width=24, height=2, bg="#DDDDDD")
    indicador.grid(row=1, column=0, pady=8, sticky="w")
    detalle = ttk.Label(t2, text="", justify="left", font=("Courier", 9)); detalle.grid(row=2, column=0, sticky="nw")

    cols = ("N°", "Monto", "Hora", "Frec.", "Ubicación", "P(fraude)", "Riesgo")
    tabla = ttk.Treeview(t2, columns=cols, show="headings", height=8)
    for c, w in zip(cols, (35, 70, 45, 45, 140, 75, 60)):
        tabla.heading(c, text=c); tabla.column(c, width=w, anchor="center")
    tabla.grid(row=0, column=1, rowspan=2, sticky="n", padx=10)
    fig = Figure(figsize=(5.2, 2.4), dpi=90)
    lienzo = FigureCanvasTkAgg(fig, master=t2); lienzo.get_tk_widget().grid(row=2, column=1, padx=10)

    def graficar():
        fig.clear()
        a1, a2 = fig.add_subplot(1, 2, 1), fig.add_subplot(1, 2, 2)
        conteo = [sum(1 for h in historial if h[6] == r) for r in COLORES]
        if sum(conteo):
            a1.pie([c for c in conteo if c], labels=[r for r, c in zip(COLORES, conteo) if c],
                   colors=[COLORES[r] for r, c in zip(COLORES, conteo) if c], autopct="%1.0f%%", textprops={"fontsize": 8})
        a1.set_title("Distribución del riesgo", fontsize=9)
        a2.bar(range(1, len(historial) + 1), [max(h[5] * 100, 1) for h in historial], color=[COLORES[h[6]] for h in historial])
        a2.axhline(30, ls="--", lw=0.8, color="gray"); a2.axhline(70, ls="--", lw=0.8, color="gray")
        a2.set_title("P(fraude) por operación (%)", fontsize=9); a2.set_ylim(0, 100); a2.tick_params(labelsize=7)
        fig.tight_layout(); lienzo.draw()

    def registrar(monto, hora, frec, ubic):
        p, cats = probabilidad_fraude(monto, hora, frec, ubic)
        riesgo = nivel_riesgo(p)
        historial.append((len(historial) + 1, monto, hora, frec, ubic, p, riesgo))    # historial de análisis
        tabla.insert("", "end", values=(len(historial), f"{monto:,.0f}", hora, frec, ubic, f"{p:.1%}", riesgo))
        indicador.config(text=f"RIESGO {riesgo.upper()}: {p:.1%}", bg=COLORES[riesgo], fg="white")
        detalle.config(text="Categorías evaluadas:\n" + "\n".join(f" {k:<10}: {v}" for k, v in cats.items()))
        graficar()

    def analizar():
        try:
            monto = float(campos["Monto (S/)"].get())
            hora = int(campos["Hora (0-23)"].get())
            frec = int(campos["Operaciones en la última hora"].get())
            ubic = campos["Ubicación"].get()
            assert monto >= 0 and 0 <= hora <= 23 and frec >= 0 and ubic
        except (ValueError, AssertionError):
            messagebox.showerror("Error", "Revise los datos de la transacción"); return
        registrar(monto, hora, frec, ubic)

    def reporte():
        sosp = [h for h in historial if h[6] != "Bajo"]
        lineas = ["REPORTE DE TRANSACCIONES SOSPECHOSAS (riesgo Medio o Alto)", "=" * 58,
                  f"Fecha: {datetime.now():%d/%m/%Y %H:%M}"]
        lineas += [f"#{h[0]:<3} S/ {h[1]:>9,.2f}  {h[2]:>2} h  {h[3]:>2} ops  {h[4]:<21} {h[5]:6.1%}  {h[6]}" for h in sosp]
        lineas.append(f"\nTotal: {len(sosp)} de {len(historial)} operaciones analizadas")
        with open("reporte_sospechosas.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(lineas))
        v = tk.Toplevel(raiz); v.title("Reporte de transacciones sospechosas")
        txt = scrolledtext.ScrolledText(v, width=82, height=14, font=("Courier", 10)); txt.pack()
        txt.insert("end", "\n".join(lineas) + "\n\n(Guardado en reporte_sospechosas.txt)")
        return v

    bot = ttk.Frame(form); bot.grid(row=4, column=0, columnspan=2, pady=6)
    ttk.Button(bot, text="Analizar Riesgo", command=analizar).pack(side="left")
    ttk.Button(bot, text="Reporte sospechosas", command=reporte).pack(side="left", padx=4)
    ttk.Button(bot, text="Cargar ejemplos", command=lambda: [registrar(*t) for t in TRANSACCIONES_EJEMPLO]).pack(side="left")
    raiz.control = {"analizar": analizar, "reporte": reporte, "ejemplos": lambda: [registrar(*t) for t in TRANSACCIONES_EJEMPLO]}
    return raiz


def demo():
    print("=" * 74 + "\n DETECTOR DE FRAUDES (Naive Bayes simplificado)\n" + "=" * 74)
    print(f" Probabilidad previa de fraude P(F) = {P_FRAUDE:.0%}")
    print(f" {'N°':>2} {'Monto':>7} {'Hora':>4} {'Frec':>4}  {'Ubicación':<21} {'P(fraude)':>9}  Riesgo")
    resumen = {"Bajo": 0, "Medio": 0, "Alto": 0}
    for i, t in enumerate(TRANSACCIONES_EJEMPLO, 1):
        p, _ = probabilidad_fraude(*t)
        r = nivel_riesgo(p); resumen[r] += 1
        print(f" {i:>2} {t[0]:>7} {t[1]:>4} {t[2]:>4}  {t[3]:<21} {p:>9.2%}  {r}")
    print(" Resumen:", ", ".join(f"{k}: {v}" for k, v in resumen.items()))
    p, cats = probabilidad_fraude(4500, 14, 4, "Otra ciudad del país")
    print("\n Detalle del cálculo para la operación 3 (S/ 4 500, 14 h, 4 ops, otra ciudad):")
    vf, vl = P_FRAUDE, 1 - P_FRAUDE
    for var, cat in cats.items():
        pf, pl = TABLAS[var][cat]; vf *= pf; vl *= pl
        print(f"   {var:<10} = {cat:<24} P(x|F) = {pf:.2f}   P(x|¬F) = {pl:.2f}")
    print(f"   Numerador fraude = {vf:.6f} | legítima = {vl:.6f} -> P(F|x) = {vf / (vf + vl):.2%}")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
    else:
        iniciar_gui().mainloop()

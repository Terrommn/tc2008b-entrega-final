import csv
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AGENTES = ["Robotito", "A*", "Q-Learning"]
COLORES = {"Robotito": "#eb6834", "A*": "#2a78d6", "Q-Learning": "#1baf7a"}
MARCAS = {"Robotito": "o", "A*": "s", "Q-Learning": "^"}
BASES = ["Facil", "Medio", "Dificil"]
DENSIDADES = [10, 20, 30]
METRICAS = ["pasos", "choques", "nodos_explorados", "episodio_convergencia", "tiempo_s"]


def leer():
    grupos = defaultdict(list)
    archivo = open("resultados.csv", encoding="utf-8")
    for fila in csv.DictReader(archivo):
        grupos[(fila["escenario"], fila["agente"])].append(fila)
    archivo.close()
    return grupos


def prom_desv(valores):
    valores = [float(v) for v in valores if v != ""]
    if not valores:
        return None, None
    return statistics.mean(valores), statistics.stdev(valores) if len(valores) > 1 else 0.0


def resumen(grupos):
    filas = []
    for (escenario, agente), corridas in grupos.items():
        llegaron = [c for c in corridas if c["llego"] == "1"]
        fila = {"escenario": escenario, "agente": agente, "tamano": corridas[0]["tamano"],
                "densidad": corridas[0]["densidad_obstaculos"], "corridas": len(corridas),
                "llego_%": round(100 * len(llegaron) / len(corridas))}
        for m in METRICAS:
            p, d = prom_desv([c[m] for c in llegaron])
            fila[m + "_prom"] = "" if p is None else round(p, 6 if m == "tiempo_s" else 1)
            fila[m + "_desv"] = "" if d is None else round(d, 6 if m == "tiempo_s" else 1)
        filas.append(fila)
    archivo = open("tabla_resumen.csv", "w", newline="", encoding="utf-8")
    escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
    escritor.writeheader()
    escritor.writerows(filas)
    archivo.close()
    return {(f["escenario"], f["agente"]): f for f in filas}


def estilo(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e4e4e0", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xticks(DENSIDADES)
    ax.set_xticklabels([f"{d}%" for d in DENSIDADES])


def por_densidad(tabla, columna, nombre, titulo, eje_y, log=False):
    fig, ejes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)
    for ax, base in zip(ejes, BASES):
        finales = {}
        for agente in AGENTES:
            xs, ys = [], []
            for d in DENSIDADES:
                valor = tabla[(f"{base}_d{d}", agente)][columna]
                if valor != "":
                    xs.append(d)
                    ys.append(float(valor))
            ax.plot(xs, ys, color=COLORES[agente], marker=MARCAS[agente], markersize=8,
                    linewidth=2, label=agente)
            if ys:
                finales.setdefault((xs[-1], ys[-1]), []).append(agente)
        for (x, y), nombres in finales.items():
            ax.annotate(" = ".join(nombres), (x, y), textcoords="offset points", xytext=(6, 7),
                        fontsize=8, color="#3d3d3a", va="bottom", ha="right" if x == DENSIDADES[-1] else "left")
        tamano = tabla[(f"{base}_d10", "A*")]["tamano"]
        ax.set_title(f"{base} ({tamano}x{tamano})", fontsize=11)
        ax.set_xlabel("Densidad de obstaculos")
        if log:
            ax.set_yscale("log")
        estilo(ax)
    ejes[0].set_ylabel(eje_y)
    manijas, nombres = ejes[0].get_legend_handles_labels()
    fig.legend(manijas, nombres, loc="lower center", ncol=3, frameon=False, fontsize=10)
    fig.suptitle(titulo, fontsize=13)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(f"graficas/{nombre}.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    tabla = resumen(leer())
    por_densidad(tabla, "llego_%", "llego_vs_densidad",
                 "Corridas que llegaron a la meta (%) segun densidad", "% que llego")
    por_densidad(tabla, "pasos_prom", "pasos_vs_densidad",
                 "Pasos promedio de las corridas que llegaron", "Pasos (escala log)", log=True)
    por_densidad(tabla, "nodos_explorados_prom", "nodos_vs_densidad",
                 "Nodos explorados promedio", "Nodos (escala log)", log=True)
    por_densidad(tabla, "tiempo_s_prom", "tiempo_vs_densidad",
                 "Tiempo promedio por corrida (s)", "Segundos (escala log)", log=True)
    print("tabla_resumen.csv y graficas/ listos")

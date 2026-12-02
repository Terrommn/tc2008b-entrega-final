import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def lienzo(titulo, ambiente):
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.15, 0.15), 6.9, 5.3, boxstyle="round,pad=0.04", fc="white", ec="black", lw=1.4, ls="--"))
    ax.text(0.3, 5.35, titulo, fontsize=11, weight="bold", va="top")
    caja(ax, 7.7, 0.4, 2.1, 4.8, "AMBIENTE", ambiente, "#f7f7f7")
    return fig, ax


def caja(ax, x, y, w, h, titulo, texto, color, fs=8.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04", fc=color, ec="black", lw=1))
    ax.text(x + w / 2, y + h - 0.15, titulo, ha="center", va="top", fontsize=10.5, weight="bold")
    ax.text(x + w / 2, y + h - 0.48, texto, ha="center", va="top", fontsize=fs)


def flecha(ax, x1, y1, x2, y2, txt="", tx=None, ty=None, ha="center"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=1.4))
    if txt:
        ax.text(tx, ty, txt, ha=ha, va="center", fontsize=8.3, style="italic")


fig, ax = lienzo("AGENTE REACTIVO SIMPLE (robotito.py)",
                 "laberinto del TestBed\n\ngrid, obstaculos,\nbordes y goal\n\n(el robotito no\nconoce el mapa)")
caja(ax, 0.5, 3.7, 3.0, 1.1, "Sensores", "celda actual (x, y)\nsi la siguiente celda choca\nsi ya esta en la meta", "#f2f2f2")
caja(ax, 0.5, 2.0, 3.0, 1.2, "Como es el mundo ahora", "la celda de enfrente\nesta libre o bloqueada", "#dbe5f1")
caja(ax, 3.9, 2.0, 2.9, 2.8, "Reglas condicion-accion", "si esta en goal: se detiene\n\nsi no choca: avanza en su\ndireccion (empieza a la\nderecha)\n\nsi choca: no se mueve, cuenta\nun choque y elige direccion\naleatoria", "#fde9d9", 8.2)
caja(ax, 0.5, 0.45, 3.0, 1.0, "Actuadores", "arriba, abajo,\nizquierda, derecha", "#f2f2f2")
ax.plot([7.7, 2.0], [5.02, 5.02], color="black", lw=1.4)
flecha(ax, 2.0, 5.02, 2.0, 4.8, "percepcion", 5.6, 5.15)
flecha(ax, 2.0, 3.7, 2.0, 3.2)
flecha(ax, 3.5, 2.6, 3.9, 2.6)
flecha(ax, 5.35, 2.0, 3.5, 0.95, "que accion hago", 4.75, 1.3)
ax.annotate("", xy=(7.7, 0.8), xytext=(3.5, 0.75), arrowprops=dict(arrowstyle="->", lw=1.4))
ax.text(5.6, 0.95, "accion", fontsize=8.3, style="italic", ha="center")
fig.savefig("graficas/diagrama_robotito.png", dpi=170, bbox_inches="tight")

fig, ax = lienzo("AGENTE BASADO EN METAS (astar.py)",
                 "laberinto del TestBed\n(JSON completo)\n\ngrid, obstaculos,\nstart y goal\n\ntotalmente observable\npara A*")
caja(ax, 0.5, 4.0, 3.0, 0.9, "Sensores", "lee el JSON: mapa completo", "#f2f2f2")
caja(ax, 0.5, 2.55, 3.0, 1.05, "Estado", "celda (x, y), g(n) = pasos\ndesde start, padre de cada celda", "#dbe5f1")
caja(ax, 0.5, 1.2, 3.0, 1.0, "Modelo del mundo", "vecinos validos: 4 direcciones,\nsin bordes ni obstaculos, costo 1", "#dbe5f1", 8)
caja(ax, 3.9, 4.0, 2.9, 0.9, "Meta", "llegar a goal con el\nmenor numero de pasos", "#ebf1de")
caja(ax, 3.9, 1.2, 2.9, 2.4, "Planificador A*", "f(n) = g(n) + h(n)\nh = Manhattan\n|x - xg| + |y - yg|\n\nexpande la celda con menor f\n(empate: menor h, luego FIFO)\nreconstruye la ruta", "#fde9d9", 8.2)
caja(ax, 1.6, 0.3, 4.1, 0.65, "Actuadores", "", "#f2f2f2")
ax.text(3.65, 0.48, "sigue la ruta: arriba, abajo, izq., der.", ha="center", fontsize=8.3)
ax.plot([7.7, 2.0], [5.1, 5.1], color="black", lw=1.4)
flecha(ax, 2.0, 5.1, 2.0, 4.9, "percepcion", 6.4, 5.22)
flecha(ax, 2.0, 4.0, 2.0, 3.6)
flecha(ax, 3.5, 3.05, 3.9, 3.05)
flecha(ax, 3.5, 1.7, 3.9, 1.7)
flecha(ax, 5.35, 4.0, 5.35, 3.6)
flecha(ax, 5.35, 1.2, 5.35, 0.95, "ruta completa", 5.55, 1.02, ha="left")
ax.annotate("", xy=(7.7, 0.62), xytext=(5.7, 0.62), arrowprops=dict(arrowstyle="->", lw=1.4))
ax.text(6.7, 0.45, "accion", fontsize=8.3, style="italic", ha="center")
fig.savefig("graficas/diagrama_astar.png", dpi=170, bbox_inches="tight")
print("ok")

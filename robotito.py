import argparse
import json
import os
import random
import sys
import time

DIRECCIONES = {"arriba": (0, -1), "abajo": (0, 1), "izquierda": (-1, 0), "derecha": (1, 0)}
LIMITE_PASOS = 10000
SEMILLA = 1


def leer_laberinto(nombre_archivo):
    archivo = open(nombre_archivo, encoding="utf-8")
    datos = json.load(archivo)
    archivo.close()

    ancho = datos["gridSize"]["x"]
    alto = datos["gridSize"]["y"]
    obstaculos = set()
    for o in datos["obstaculos"]:
        obstaculos.add((o["x"], o["y"]))
    start = (datos["start"]["x"], datos["start"]["y"])
    goal = (datos["goal"]["x"], datos["goal"]["y"])
    return ancho, alto, obstaculos, start, goal


def choca(celda, ancho, alto, obstaculos):
    x, y = celda
    return not (0 <= x < ancho and 0 <= y < alto) or celda in obstaculos


def robotito(ancho, alto, obstaculos, start, goal, semilla=SEMILLA, limite=LIMITE_PASOS, regla_d1=False):
    rng = random.Random(semilla)
    actual = start
    ruta = [start]
    choques = 0
    direccion = "derecha"
    acciones = 0

    while actual != goal and acciones < limite:
        dx, dy = DIRECCIONES[direccion]
        siguiente = (actual[0] + dx, actual[1] + dy)
        acciones += 1
        if choca(siguiente, ancho, alto, obstaculos):
            choques += 1
            direccion = rng.choice(list(DIRECCIONES))
        else:
            actual = siguiente
            ruta.append(actual)
            if regla_d1:
                direccion = "derecha"

    return ruta, choques, actual == goal


def a_celdas(lista):
    celdas = []
    for x, y in lista:
        celdas.append({"x": x, "y": y})
    return celdas


def resultado_json(ruta, tiempo):
    return {
        "algoritmo": "aleatorio",
        "ruta": a_celdas(ruta),
        "pasos": len(ruta) - 1,
        "nodosExplorados": a_celdas(ruta),
        "tiempoMeta": round(tiempo, 6),
        "tiempoRecolectables": 0,
    }


def correr(nombre_laberinto, semilla, limite, carpeta, regla_d1=False):
    ancho, alto, obstaculos, start, goal = leer_laberinto(nombre_laberinto)
    inicio = time.perf_counter()
    ruta, choques, llego = robotito(ancho, alto, obstaculos, start, goal, semilla, limite, regla_d1)
    tiempo = time.perf_counter() - inicio
    nombre = os.path.splitext(os.path.basename(nombre_laberinto))[0].replace("laberinto_", "")

    if not llego:
        print(f"[NO LLEGO] {nombre} semilla {semilla}: se acabaron los {limite} pasos "
              f"({len(ruta) - 1} movimientos, {choques} choques). No se genero JSON.")
        return False

    os.makedirs(carpeta, exist_ok=True)
    salida = os.path.join(carpeta, f"resultado_{nombre}_aleatorio_s{semilla}.json")
    archivo = open(salida, "w", encoding="utf-8")
    json.dump(resultado_json(ruta, tiempo), archivo, indent=2, ensure_ascii=False)
    archivo.close()
    print(f"[OK] {nombre} semilla {semilla} -> {salida} | pasos: {len(ruta) - 1} | "
          f"choques: {choques} | tiempo: {tiempo:.6f} s")
    return True


def leer_argumentos():
    p = argparse.ArgumentParser(description="Robotito reactivo en los laberintos del TestBed")
    p.add_argument("laberintos", nargs="+")
    p.add_argument("--semilla", type=int, default=SEMILLA)
    p.add_argument("--limite", type=int, default=LIMITE_PASOS)
    p.add_argument("--salida", default="resultados")
    p.add_argument("--regla-d1", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    args = leer_argumentos()
    todos_bien = True
    for nombre_laberinto in args.laberintos:
        if not correr(nombre_laberinto, args.semilla, args.limite, args.salida, args.regla_d1):
            todos_bien = False
    if not todos_bien:
        sys.exit(1)

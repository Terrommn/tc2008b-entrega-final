import heapq
import json
import os
import sys
import time

MOVIMIENTOS = [(0, -1), (0, 1), (-1, 0), (1, 0)]


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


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


def vecinos(celda, ancho, alto, obstaculos):
    lista = []
    for dx, dy in MOVIMIENTOS:
        x = celda[0] + dx
        y = celda[1] + dy
        if 0 <= x < ancho and 0 <= y < alto and (x, y) not in obstaculos:
            lista.append((x, y))
    return lista


def a_estrella(ancho, alto, obstaculos, start, goal):
    contador = 0
    h_start = manhattan(start, goal)
    open_list = [(h_start, h_start, contador, start)]
    g_score = {start: 0}
    parent = {start: None}
    closed = set()
    closed_en_orden = []

    while len(open_list) > 0:
        f, h, orden, actual = heapq.heappop(open_list)
        if actual in closed:
            continue
        closed.add(actual)
        closed_en_orden.append(actual)

        if actual == goal:
            ruta = []
            while actual is not None:
                ruta.append(actual)
                actual = parent[actual]
            ruta.reverse()
            return ruta, closed_en_orden

        for vecino in vecinos(actual, ancho, alto, obstaculos):
            nuevo_g = g_score[actual] + 1
            if vecino not in g_score or nuevo_g < g_score[vecino]:
                g_score[vecino] = nuevo_g
                parent[vecino] = actual
                h = manhattan(vecino, goal)
                contador = contador + 1
                heapq.heappush(open_list, (nuevo_g + h, h, contador, vecino))

    return None, closed_en_orden


def a_celdas(lista):
    celdas = []
    for x, y in lista:
        celdas.append({"x": x, "y": y})
    return celdas


def resolver(nombre_laberinto):
    ancho, alto, obstaculos, start, goal = leer_laberinto(nombre_laberinto)

    inicio = time.perf_counter()
    ruta, explorados = a_estrella(ancho, alto, obstaculos, start, goal)
    tiempo = time.perf_counter() - inicio

    if ruta is None:
        print(f"[SIN RUTA] {nombre_laberinto}: no existe ningún camino de start {start} "
              f"a goal {goal}: los obstáculos los separan (la meta o el inicio están encerrados). "
              f"Se exploraron {len(explorados)} celdas. No se generó JSON.")
        return False

    resultado = {
        "algoritmo": "A*",
        "ruta": a_celdas(ruta),
        "pasos": len(ruta) - 1,
        "nodosExplorados": a_celdas(explorados),
        "tiempoMeta": round(tiempo, 6),
        "tiempoRecolectables": 0,
    }

    os.makedirs("resultados", exist_ok=True)
    nombre = os.path.splitext(os.path.basename(nombre_laberinto))[0]
    nombre_salida = os.path.join("resultados", "resultado_" + nombre + ".json")
    archivo = open(nombre_salida, "w", encoding="utf-8")
    json.dump(resultado, archivo, indent=2, ensure_ascii=False)
    archivo.close()

    print(f"[OK] {nombre_laberinto} -> {nombre_salida} | pasos: {resultado['pasos']} | "
          f"nodos explorados: {len(explorados)} | tiempo: {tiempo:.6f} s")
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python3 astar.py laberinto.json [otro_laberinto.json ...]")
        sys.exit(1)

    todos_bien = True
    for nombre_laberinto in sys.argv[1:]:
        if not resolver(nombre_laberinto):
            todos_bien = False

    if not todos_bien:
        sys.exit(1)

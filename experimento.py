import csv
import json
import os
import random
import time

from astar import a_estrella
from qlearning import Ambiente, entrenar, ruta_greedy, episodio_convergencia, leer_laberinto, EPISODIOS
from robotito import robotito, resultado_json, LIMITE_PASOS

BASES = ["Facil", "Medio", "Dificil"]
DENSIDADES = [0.10, 0.20, 0.30]
SEMILLAS = list(range(1, 11))
COLUMNAS = ["agente", "escenario", "base", "tamano", "densidad_obstaculos", "distancia_minima", "semilla",
            "llego", "pasos", "choques", "nodos_explorados", "episodios_entrenamiento",
            "episodio_convergencia", "tiempo_s"]


def guardar_json(datos, ruta):
    archivo = open(ruta, "w", encoding="utf-8")
    json.dump(datos, archivo, indent=2, ensure_ascii=False)
    archivo.close()


def a_celdas(lista):
    return [{"x": x, "y": y} for x, y in lista]


def crear_variante(base, densidad):
    datos = json.load(open(f"laberintos/laberinto_{base}.json", encoding="utf-8"))
    ancho, alto = datos["gridSize"]["x"], datos["gridSize"]["y"]
    start = (datos["start"]["x"], datos["start"]["y"])
    goal = (datos["goal"]["x"], datos["goal"]["y"])
    objetivo = round(densidad * ancho * alto)
    rng = random.Random(f"{base}-{densidad}")
    while True:
        obstaculos = {(o["x"], o["y"]) for o in datos["obstaculos"]}
        if len(obstaculos) > objetivo:
            obstaculos = set(rng.sample(sorted(obstaculos), objetivo))
        libres = [(x, y) for y in range(alto) for x in range(ancho)
                  if (x, y) not in obstaculos and (x, y) not in (start, goal)]
        obstaculos |= set(rng.sample(libres, objetivo - len(obstaculos)))
        ruta, _ = a_estrella(ancho, alto, obstaculos, start, goal)
        if ruta is not None:
            break
    nuevo = dict(datos)
    nuevo["obstaculos"] = [{"x": x, "y": y} for x, y in sorted(obstaculos)]
    nombre = f"{base}_d{int(densidad * 100)}"
    guardar_json(nuevo, f"laberintos/variantes/laberinto_{nombre}.json")
    return nombre, f"laberintos/variantes/laberinto_{nombre}.json"


def escenarios():
    os.makedirs("laberintos/variantes", exist_ok=True)
    lista = [(b, f"laberintos/laberinto_{b}.json", b, None) for b in BASES]
    for b in BASES:
        for d in DENSIDADES:
            nombre, ruta = crear_variante(b, d)
            lista.append((nombre, ruta, b, d))
    return lista


def fila(agente, escenario, base, ancho, densidad, distancia, semilla, llego, pasos, choques,
         nodos, episodios, convergencia, tiempo):
    return dict(zip(COLUMNAS, [agente, escenario, base, ancho, densidad, distancia, semilla, llego,
                               pasos, choques, nodos, episodios, convergencia, tiempo]))


def correr():
    os.makedirs("resultados/json", exist_ok=True)
    filas = []
    for escenario, archivo, base, nominal in escenarios():
        ancho, alto, obstaculos, start, goal = leer_laberinto(archivo)
        densidad = nominal if nominal is not None else round(len(obstaculos) / (ancho * alto), 2)

        inicio = time.perf_counter()
        ruta, explorados = a_estrella(ancho, alto, obstaculos, start, goal)
        tiempo = time.perf_counter() - inicio
        distancia = len(ruta) - 1
        filas.append(fila("A*", escenario, base, ancho, densidad, distancia, "", 1, distancia, 0,
                          len(explorados), "", "", round(tiempo, 6)))
        guardar_json({"algoritmo": "A*", "ruta": a_celdas(ruta), "pasos": distancia,
                      "nodosExplorados": a_celdas(explorados), "tiempoMeta": round(tiempo, 6),
                      "tiempoRecolectables": 0}, f"resultados/json/resultado_{escenario}_astar.json")

        guardado = False
        for semilla in SEMILLAS:
            inicio = time.perf_counter()
            ruta_r, choques, llego = robotito(ancho, alto, obstaculos, start, goal, semilla)
            tiempo = time.perf_counter() - inicio
            filas.append(fila("Robotito", escenario, base, ancho, densidad, distancia, semilla, int(llego),
                              len(ruta_r) - 1, choques, len(ruta_r), "", "", round(tiempo, 6)))
            if llego and not guardado:
                guardar_json(resultado_json(ruta_r, tiempo),
                             f"resultados/json/resultado_{escenario}_aleatorio_s{semilla}.json")
                guardado = True

        for semilla in SEMILLAS:
            inicio = time.perf_counter()
            ruta_d1, choques, llego = robotito(ancho, alto, obstaculos, start, goal, semilla, regla_d1=True)
            tiempo = time.perf_counter() - inicio
            filas.append(fila("Robotito_D1", escenario, base, ancho, densidad, distancia, semilla, int(llego),
                              len(ruta_d1) - 1, choques, len(ruta_d1), "", "", round(tiempo, 6)))

        for semilla in SEMILLAS:
            ambiente = Ambiente(ancho, alto, obstaculos, start, goal)
            inicio = time.perf_counter()
            q, explorados_q, historial = entrenar(ambiente, semilla=semilla)
            ruta_q, llego = ruta_greedy(q, ambiente)
            tiempo = time.perf_counter() - inicio
            filas.append(fila("Q-Learning", escenario, base, ancho, densidad, distancia, semilla, int(llego),
                              len(ruta_q) - 1 if llego else "", 0, len(explorados_q), EPISODIOS,
                              episodio_convergencia(historial) or "", round(tiempo, 4)))
            if llego and semilla == SEMILLAS[0]:
                guardar_json({"algoritmo": "Q-Learning", "ruta": a_celdas(ruta_q), "pasos": len(ruta_q) - 1,
                              "nodosExplorados": a_celdas(explorados_q), "tiempoMeta": round(tiempo, 6),
                              "tiempoRecolectables": 0},
                             f"resultados/json/resultado_{escenario}_qlearning_s{semilla}.json")
        print(f"[OK] {escenario} ({ancho}x{alto}, densidad {densidad}, distancia {distancia})")

    archivo = open("resultados.csv", "w", newline="", encoding="utf-8")
    escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS)
    escritor.writeheader()
    escritor.writerows(filas)
    archivo.close()
    print(f"resultados.csv: {len(filas)} corridas")


if __name__ == "__main__":
    correr()

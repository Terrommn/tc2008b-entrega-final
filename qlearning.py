import argparse
import csv
import json
import os
import random
import sys
import time

# Acciones: 0 arriba, 1 abajo, 2 izquierda, 3 derecha (origen arriba a la izquierda)
ACCIONES = [(0, -1), (0, 1), (-1, 0), (1, 0)]
NOMBRES_ACCIONES = ["arriba", "abajo", "izquierda", "derecha"]

# Hiperparametros por defecto (ver README y documento)
ALFA = 0.9
GAMMA = 0.95
EPSILON_INICIAL = 1.0
EPSILON_MINIMO = 0.05
DECAIMIENTO = 0.995
EPISODIOS = 1000
SEMILLA = 42

# Recompensas
R_PASO = -1
R_CHOQUE = -10
R_META = 10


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


class Ambiente:
    """Simula el laberinto. El agente nunca ve obstaculos ni goal, solo recibe
    el nuevo estado y la recompensa de cada accion."""

    def __init__(self, ancho, alto, obstaculos, start, goal,
                 r_paso=R_PASO, r_choque=R_CHOQUE, r_meta=R_META):
        self.ancho = ancho
        self.alto = alto
        self.obstaculos = obstaculos
        self.start = start
        self.goal = goal
        self.r_paso = r_paso
        self.r_choque = r_choque
        self.r_meta = r_meta

    def paso(self, estado, accion):
        dx, dy = ACCIONES[accion]
        x = estado[0] + dx
        y = estado[1] + dy
        if not (0 <= x < self.ancho and 0 <= y < self.alto) or (x, y) in self.obstaculos:
            return estado, self.r_choque, False
        if (x, y) == self.goal:
            return (x, y), self.r_meta, True
        return (x, y), self.r_paso, False


def tabla_vacia(ancho, alto):
    q = {}
    for y in range(alto):
        for x in range(ancho):
            q[(x, y)] = [0.0, 0.0, 0.0, 0.0]
    return q


def mejor_accion(valores):
    # argmax; en empate gana la primera accion (arriba, abajo, izquierda, derecha)
    mejor = 0
    for a in range(1, 4):
        if valores[a] > valores[mejor]:
            mejor = a
    return mejor


def elegir_accion(q, estado, epsilon, rng):
    # Generador de problemas: con probabilidad epsilon explora
    if rng.random() < epsilon:
        return rng.randrange(4)
    return mejor_accion(q[estado])


def ruta_greedy(q, ambiente):
    """Elemento de desempeno: recorre desde start con argmax, sin explorar.
    Regresa (ruta, llego). Si repite una celda se esta ciclando y se detiene."""
    estado = ambiente.start
    ruta = [estado]
    visitados = {estado}
    while estado != ambiente.goal:
        nuevo, _, _ = ambiente.paso(estado, mejor_accion(q[estado]))
        if nuevo in visitados:
            return ruta, False
        ruta.append(nuevo)
        visitados.add(nuevo)
        estado = nuevo
    return ruta, True


def entrenar(ambiente, alfa=ALFA, gamma=GAMMA, epsilon_inicial=EPSILON_INICIAL,
             epsilon_minimo=EPSILON_MINIMO, decaimiento=DECAIMIENTO,
             episodios=EPISODIOS, max_pasos=None, semilla=SEMILLA):
    rng = random.Random(semilla)
    if max_pasos is None:
        max_pasos = 4 * ambiente.ancho * ambiente.alto

    q = tabla_vacia(ambiente.ancho, ambiente.alto)
    explorados = [ambiente.start]
    vistos = {ambiente.start}
    historial = []
    epsilon = epsilon_inicial

    for episodio in range(1, episodios + 1):
        estado = ambiente.start
        recompensa_total = 0
        llego = False
        pasos = 0

        while pasos < max_pasos:
            accion = elegir_accion(q, estado, epsilon, rng)
            nuevo, recompensa, termino = ambiente.paso(estado, accion)

            # Critico + elemento de aprendizaje: regla de Q-Learning
            futuro = 0.0 if termino else max(q[nuevo])
            q[estado][accion] += alfa * (recompensa + gamma * futuro - q[estado][accion])

            if nuevo not in vistos:
                vistos.add(nuevo)
                explorados.append(nuevo)

            recompensa_total += recompensa
            pasos += 1
            estado = nuevo
            if termino:
                llego = True
                break

        ruta, ruta_ok = ruta_greedy(q, ambiente)
        historial.append({
            "episodio": episodio,
            "pasos": pasos,
            "recompensa_total": recompensa_total,
            "llego_meta": 1 if llego else 0,
            "epsilon": round(epsilon, 4),
            "pasos_ruta_greedy": len(ruta) - 1 if ruta_ok else -1,
        })
        epsilon = max(epsilon_minimo, epsilon * decaimiento)

    return q, explorados, historial


def episodio_convergencia(historial):
    """Primer episodio a partir del cual la ruta greedy ya llega a la meta
    y no cambia de longitud hasta el final del entrenamiento."""
    final = historial[-1]["pasos_ruta_greedy"]
    if final < 0:
        return None
    convergio = historial[-1]["episodio"]
    for fila in reversed(historial):
        if fila["pasos_ruta_greedy"] != final:
            break
        convergio = fila["episodio"]
    return convergio


def a_celdas(lista):
    celdas = []
    for x, y in lista:
        celdas.append({"x": x, "y": y})
    return celdas


def guardar_tabla(q, ancho, alto, nombre_archivo, hiperparametros):
    datos = {
        "ancho": ancho,
        "alto": alto,
        "acciones": NOMBRES_ACCIONES,
        "hiperparametros": hiperparametros,
        "q": {f"{x},{y}": q[(x, y)] for (x, y) in q},
    }
    archivo = open(nombre_archivo, "w", encoding="utf-8")
    json.dump(datos, archivo, indent=1)
    archivo.close()


def cargar_tabla(nombre_archivo):
    archivo = open(nombre_archivo, encoding="utf-8")
    datos = json.load(archivo)
    archivo.close()
    q = {}
    for llave, valores in datos["q"].items():
        x, y = llave.split(",")
        q[(int(x), int(y))] = valores
    return q


def guardar_csv(historial, nombre_archivo):
    archivo = open(nombre_archivo, "w", newline="", encoding="utf-8")
    escritor = csv.DictWriter(archivo, fieldnames=list(historial[0].keys()))
    escritor.writeheader()
    escritor.writerows(historial)
    archivo.close()


def guardar_resultado(ruta, explorados, tiempo, nombre_archivo):
    resultado = {
        "algoritmo": "Q-Learning",
        "ruta": a_celdas(ruta),
        "pasos": len(ruta) - 1,
        "nodosExplorados": a_celdas(explorados),
        "tiempoMeta": round(tiempo, 6),
        "tiempoRecolectables": 0,
    }
    archivo = open(nombre_archivo, "w", encoding="utf-8")
    json.dump(resultado, archivo, indent=2, ensure_ascii=False)
    archivo.close()
    return resultado


def correr(nombre_laberinto, args):
    ancho, alto, obstaculos, start, goal = leer_laberinto(nombre_laberinto)
    ambiente = Ambiente(ancho, alto, obstaculos, start, goal)
    nombre = os.path.splitext(os.path.basename(nombre_laberinto))[0].replace("laberinto_", "")
    carpeta = os.path.join(args.salida, nombre)
    os.makedirs(carpeta, exist_ok=True)

    if args.cargar:
        # Sin reentrenar: carga la tabla Q y solo genera la ruta aprendida
        q = cargar_tabla(args.cargar)
        inicio = time.perf_counter()
        ruta, llego = ruta_greedy(q, ambiente)
        tiempo = time.perf_counter() - inicio
        if not llego:
            print(f"[NO LLEGA] {nombre}: con esa tabla Q la ruta se cicla.")
            return False
        salida = os.path.join(carpeta, f"resultado_{nombre}_recargado.json")
        guardar_resultado(ruta, ruta, tiempo, salida)
        print(f"[RECARGADO] {args.cargar} -> {salida} | pasos: {len(ruta) - 1}")
        return True

    hiper = {
        "alfa": args.alfa, "gamma": args.gamma,
        "epsilon_inicial": args.epsilon, "epsilon_minimo": args.epsilon_min,
        "decaimiento": args.decaimiento, "episodios": args.episodios,
        "max_pasos": args.max_pasos or 4 * ancho * alto, "semilla": args.semilla,
        "recompensas": {"paso": R_PASO, "choque": R_CHOQUE, "meta": R_META},
    }
    print(f"Entrenando {nombre} ({ancho}x{alto}) | alfa={args.alfa} gamma={args.gamma} "
          f"epsilon={args.epsilon}->{args.epsilon_min} episodios={args.episodios} semilla={args.semilla}")

    inicio = time.perf_counter()
    q, explorados, historial = entrenar(
        ambiente, args.alfa, args.gamma, args.epsilon, args.epsilon_min,
        args.decaimiento, args.episodios, args.max_pasos, args.semilla)
    ruta, llego = ruta_greedy(q, ambiente)
    tiempo = time.perf_counter() - inicio

    for fila in historial:
        if fila["episodio"] == 1 or fila["episodio"] % args.cada == 0:
            print(f"  episodio {fila['episodio']:5d} | pasos {fila['pasos']:5d} | "
                  f"recompensa {fila['recompensa_total']:7d} | meta {'si' if fila['llego_meta'] else 'no'} | "
                  f"epsilon {fila['epsilon']:.3f}")

    guardar_csv(historial, os.path.join(carpeta, "entrenamiento.csv"))
    guardar_tabla(q, ancho, alto, os.path.join(carpeta, "tabla_q.json"), hiper)

    if not llego:
        print(f"[NO APRENDIO] {nombre}: la ruta aprendida no llega a la meta. "
              f"Sube episodios o ajusta alfa/epsilon. No se genero JSON de resultado.")
        return False

    salida = os.path.join(carpeta, f"resultado_{nombre}.json")
    guardar_resultado(ruta, explorados, tiempo, salida)
    print(f"[OK] {nombre} -> {salida} | pasos: {len(ruta) - 1} | nodos explorados: {len(explorados)} | "
          f"converge en episodio {episodio_convergencia(historial)} | tiempo: {tiempo:.3f} s")
    return True


def leer_argumentos():
    p = argparse.ArgumentParser(description="Agente Q-Learning para los laberintos del TestBed")
    p.add_argument("laberintos", nargs="+", help="JSON(s) del laberinto descargado del TestBed")
    p.add_argument("--alfa", type=float, default=ALFA)
    p.add_argument("--gamma", type=float, default=GAMMA)
    p.add_argument("--epsilon", type=float, default=EPSILON_INICIAL)
    p.add_argument("--epsilon-min", type=float, default=EPSILON_MINIMO)
    p.add_argument("--decaimiento", type=float, default=DECAIMIENTO)
    p.add_argument("--episodios", type=int, default=EPISODIOS)
    p.add_argument("--max-pasos", type=int, default=None, help="por defecto 4 * ancho * alto")
    p.add_argument("--semilla", type=int, default=SEMILLA)
    p.add_argument("--salida", default="resultados")
    p.add_argument("--cada", type=int, default=100, help="imprimir cada N episodios")
    p.add_argument("--cargar", default=None, help="tabla_q.json para generar la ruta sin reentrenar")
    return p.parse_args()


if __name__ == "__main__":
    args = leer_argumentos()
    todos_bien = True
    for nombre_laberinto in args.laberintos:
        if not correr(nombre_laberinto, args):
            todos_bien = False
    if not todos_bien:
        sys.exit(1)

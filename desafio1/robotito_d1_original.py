
import random
import time

# La config
lado = 5
salida = (1, 3)
destino = (5, 3)
paredes = []

direcciones = {
    "arriba": (0, 1),
    "abajo": (0, -1),
    "izquierda": (-1, 0),
    "derecha": (1, 0)
}

# Revisar si hay choques y asi
def hay_choque(punto):
    x, y = punto
    return not (1 <= x <= lado and 1 <= y <= lado) or punto in paredes

actual = salida
rumbo = "derecha"
contador = 0

print("Inicio:", actual)

while actual != destino:
    x, y = direcciones[rumbo]
    siguiente = (actual[0] + x, actual[1] + y)

    if hay_choque(siguiente):
        print("Choque:", siguiente)
        rumbo = random.choice(list(direcciones))
    else:
        actual = siguiente
        contador += 1
        print("Paso", contador, "-", rumbo, "->", actual)
        rumbo = "derecha"

    time.sleep(0.5)

print("Llegó a la meta en", contador, "pasos")

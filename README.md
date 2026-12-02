# Desafio Entrega Final - Robotito vs A* vs Q-Learning

Neil Rodriguez Murillo - A01199152

Compara los tres agentes del curso en los mismos laberintos del TestBed (coordenadas desde 0, origen arriba a la izquierda, 4 direcciones, un movimiento por paso).

## Archivos

- `robotito.py`: agente reactivo del Desafio 1 adaptado al TestBed. Empieza hacia la derecha, sigue derecho mientras no choque y si choca elige una direccion aleatoria. Con `--regla-d1` usa la regla original del D1 (regresa a la derecha despues de cada movimiento).
- `astar.py`: agente A* del Desafio 2 (Manhattan, costo 1).
- `qlearning.py`: agente Q-Learning del Desafio 3 (alfa 0.9, gamma 0.95, epsilon 1.0 a 0.05, 1000 episodios).
- `experimento.py`: crea las variantes de densidad, corre los agentes y escribe `resultados.csv`.
- `graficas.py`: lee `resultados.csv` y genera `tabla_resumen.csv` y las graficas de `graficas/`.
- `laberintos/`: los 3 laberintos asignados y `variantes/` con 10, 20 y 30% de obstaculos.
- `resultados/json/`: JSON de resultado de los tres agentes por escenario (el robotito solo cuando llego).
- `resultados/qlearning_d3/`: `tabla_q.json` y `entrenamiento.csv` del Desafio 3 (semilla 42).
- `desafio1/robotito_d1_original.py`: codigo original del Desafio 1.
- `videos/`: videos de los desafios 1, 2 y 3.
- `capturas/`: capturas del Visualizador del TestBed (envios #286, #287 y #288 en Facil).

## Requisitos

Python 3.10 o mas nuevo. Los agentes y el experimento solo usan la libreria estandar; las graficas usan matplotlib.

```
pip install -r requirements.txt
```

## Como correrlo

Un agente en un laberinto:

```
python3 robotito.py laberintos/laberinto_Facil.json --semilla 1
python3 astar.py laberintos/laberinto_Facil.json
python3 qlearning.py laberintos/laberinto_Facil.json --semilla 1
```

Todo el experimento (12 escenarios, 372 corridas, menos de 10 segundos):

```
python3 experimento.py
python3 graficas.py
```

Con las mismas semillas los resultados salen iguales (solo cambia el tiempo).

## resultados.csv

Una fila por corrida:

```
agente,escenario,base,tamano,densidad_obstaculos,distancia_minima,semilla,llego,pasos,choques,nodos_explorados,episodios_entrenamiento,episodio_convergencia,tiempo_s
```

- `pasos`: movimientos que si cambiaron de celda (en el robotito los choques van aparte en `choques`).
- `nodos_explorados`: en el robotito son las celdas de su ruta, como pide el formato del TestBed.
- `episodios_entrenamiento` y `episodio_convergencia` solo aplican a Q-Learning; A* no tiene semilla.
- Si el robotito no llega en 10000 acciones se registra `llego = 0`.

# Actividad 2 - Rutas de drones multiobjetivo (Diseño avanzado de algoritmos)

Planificación de la ruta de un dron que sale del hub, visita todos los destinos una vez y vuelve,
minimizando a la vez **distancia**, **riesgo** (cercanía a las zonas no-fly) y **número de recargas**.
Las aristas no pueden cruzar las zonas no-fly (polígonos).

## Estructura

- `exact_bb/bb.py` - Branch and Bound multiobjetivo. Poda con cotas inferiores y usa la heurística como solución inicial
- `geo_heuristic/geo.py` - heurística geométrica (vecino más cercano con varios pesos y barrido angular)
- `metaheuristic/sa.py` - recocido simulado (simulated annealing) con archivo de Pareto
- `geometria.py` - orientación, intersección de segmentos, punto en polígono, distancias
- `modelo.py` - carga la instancia, construye el grafo de visibilidad y evalúa una ruta
- `pareto.py` - dominancia, archivo de no dominadas, hipervolumen y diversidad
- `generar_instancias.py` - genera las instancias de `instancias/`
- `experimentos.py`, `graficas.py` - mediciones y gráficas
- `tests.py` - pruebas, incluida la comparación del B&B con fuerza bruta en instancias pequeñas
- `main.py` - punto de entrada

## Cómo ejecutarlo

Necesita Python 3 (probado con 3.12) y matplotlib.

```
pip install -r requirements.txt
python main.py
```

Primero pasa los tests y luego hace todos los experimentos (4 instancias x 3 algoritmos x 5 réplicas).
Tarda unos 10 minutos, casi todo por el B&B, que está limitado a 30 s por ejecución.
Los resultados se guardan en `resultados/` y las gráficas en `graficas/`.

Para resolver una instancia concreta:

```
python main.py instancias/n10.json
```

## Formato de las instancias (dataset)

Las instancias de `instancias/` (N = 10, 15, 20 y 25 destinos) se pueden volver a generar con
`python generar_instancias.py`, que usa semillas fijas.

```json
{
 "nombre": "N10",
 "hub": [50.0, 50.0],
 "destinos": [{"id": 1, "x": 12.3, "y": 80.1, "recarga": false}, ...],
 "nofly": [[[x1, y1], [x2, y2], [x3, y3], [x4, y4]], ...],
 "bateria": 256.5
}
```

`recarga: true` indica que en ese destino hay estación de recarga. En el hub también se puede recargar.
`bateria` es la autonomía, en las mismas unidades que la distancia.

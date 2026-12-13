import json
import math
import os
import random

from geometria import punto_dentro, dist_punto_segmento, lados, inflar
from modelo import Instancia, MARGEN
from geo_heuristic.geo import heuristica_geometrica

TAMANOS = [10, 15, 20, 25]
POLIGONOS = {10: 3, 15: 3, 20: 4, 25: 4}
LADO = 100.0
CARPETA = "instancias"


def rectangulo_girado(cx, cy, ancho, alto, ang):
    c, s = math.cos(ang), math.sin(ang)
    res = []
    for dx, dy in [(-ancho / 2, -alto / 2), (ancho / 2, -alto / 2), (ancho / 2, alto / 2), (-ancho / 2, alto / 2)]:
        res.append((round(cx + dx * c - dy * s, 2), round(cy + dx * s + dy * c, 2)))
    return res


def generar_poligonos(k):
    pols, centros = [], []
    while len(pols) < k:
        cx, cy = random.uniform(15, 85), random.uniform(15, 85)
        ancho, alto = random.uniform(8, 20), random.uniform(8, 20)
        radio = math.hypot(ancho, alto) / 2
        if math.hypot(cx - 50, cy - 50) < radio + 5:
            continue
        if any(math.hypot(cx - x, cy - y) < radio + r + 8 for x, y, r in centros):
            continue
        pols.append(rectangulo_girado(cx, cy, ancho, alto, random.uniform(0, math.pi)))
        centros.append((cx, cy, radio))
    return pols


def lejos_de_poligonos(p, pols, holgura):
    for pol in pols:
        if punto_dentro(p, pol) or punto_dentro(p, inflar(pol, MARGEN)):
            return False
        if min(dist_punto_segmento(p, a, b) for a, b in lados(pol)) < holgura:
            return False
    return True


def generar(n, semilla):
    random.seed(semilla)
    pols = generar_poligonos(POLIGONOS.get(n, 3))
    destinos = []
    while len(destinos) < n:
        p = (round(random.uniform(0, LADO), 2), round(random.uniform(0, LADO), 2))
        if lejos_de_poligonos(p, pols, 4.0) and all(math.dist(p, q) > 5 for q in destinos):
            destinos.append(p)
    recarga = set(random.sample(range(n), max(2, n // 5)))
    datos = {
        "nombre": f"N{n}",
        "hub": [50.0, 50.0],
        "destinos": [{"id": i + 1, "x": x, "y": y, "recarga": i in recarga}
                     for i, (x, y) in enumerate(destinos)],
        "nofly": [[list(v) for v in pol] for pol in pols],
        "bateria": 0.0,
    }

    datos["bateria"] = 1e9
    inst = Instancia(datos)
    largo = inst.evaluar(heuristica_geometrica(inst).soluciones[0][1])[0]
    datos["bateria"] = round(largo / 4, 1)
    while not len(heuristica_geometrica(Instancia(datos))):
        datos["bateria"] = round(datos["bateria"] * 1.1, 1)
    return datos


def main():
    os.makedirs(CARPETA, exist_ok=True)
    for n in TAMANOS:
        datos = generar(n, 100 + n)
        ruta = os.path.join(CARPETA, f"n{n}.json")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=1)
        inst = Instancia(datos)
        print(f"{ruta}: {n} destinos, {len(datos['nofly'])} zonas no-fly, bateria {datos['bateria']}, "
              f"aristas libres {inst.aristas_libres}, bloqueadas {inst.aristas_bloqueadas}")


if __name__ == "__main__":
    main()

import csv
import json
import os
import statistics
import time
import tracemalloc

from modelo import cargar
from pareto import normalizar, hipervolumen_3d, diversidad
from exact_bb.bb import branch_and_bound
from geo_heuristic.geo import heuristica_geometrica
from metaheuristic.sa import recocido_simulado

REPLICAS = 5
LIMITE_BB = 30.0
ALGORITMOS = ["B&B", "Geometrico", "SA"]
CARPETA_RES = "resultados"


def ejecutar(nombre, inst, replica):
    if nombre == "Geometrico":
        return heuristica_geometrica(inst), {}
    inicial = heuristica_geometrica(inst)
    if nombre == "B&B":
        archivo, completo, nodos = branch_and_bound(inst, inicial, LIMITE_BB)
        return archivo, {"completo": completo, "nodos": nodos}
    return recocido_simulado(inst, inicial, semilla=replica), {}


def medir(nombre, inst, replica):
    t0 = time.perf_counter()
    archivo, extra = ejecutar(nombre, inst, replica)
    return time.perf_counter() - t0, archivo, extra


def medir_memoria(nombre, inst):
    tracemalloc.start()
    ejecutar(nombre, inst, 0)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pico / 1024


def experimento(ficheros):
    os.makedirs(CARPETA_RES, exist_ok=True)
    filas = []
    for fich in ficheros:
        inst = cargar(fich)
        print(f"\nInstancia {inst.nombre} ({inst.n - 1} destinos, {len(inst.nofly)} zonas no-fly)")

        datos = {}
        for alg in ALGORITMOS:
            tiempos, frentes, extras = [], [], []
            for rep in range(REPLICAS):
                t, archivo, extra = medir(alg, inst, rep)
                tiempos.append(t)
                frentes.append(archivo)
                extras.append(extra)
            mem = medir_memoria(alg, inst)
            datos[alg] = (tiempos, frentes, extras, mem)
            texto = f"  {alg:<11} tiempo medio {statistics.mean(tiempos):8.3f} s  memoria pico {mem:9.1f} KB"
            if alg == "B&B":
                texto += "  (exacto)" if extras[0]["completo"] else f"  (cortado a {LIMITE_BB:.0f} s)"
            print(texto)

        todos = [o for alg in ALGORITMOS for a in datos[alg][1] for o in a.objetivos()]
        minimos = [min(o[k] for o in todos) for k in range(3)]
        maximos = [max(o[k] for o in todos) for k in range(3)]

        guardar = {"instancia": inst.nombre, "minimos": minimos, "maximos": maximos, "frentes": {}}
        for alg in ALGORITMOS:
            tiempos, frentes, extras, mem = datos[alg]
            hvs, divs = [], []
            for a in frentes:
                norm = normalizar(a.objetivos(), minimos, maximos)
                hvs.append(hipervolumen_3d(norm))
                divs.append(diversidad(norm))
            fila = {
                "instancia": inst.nombre,
                "n": inst.n - 1,
                "algoritmo": alg,
                "tiempo_medio_s": round(statistics.mean(tiempos), 4),
                "tiempo_desv_s": round(statistics.stdev(tiempos), 4),
                "memoria_pico_KB": round(mem, 1),
                "soluciones": round(statistics.mean(len(a) for a in frentes), 1),
                "hv_medio": round(statistics.mean(hvs), 4),
                "hv_desv": round(statistics.stdev(hvs), 4),
                "diversidad_media": round(statistics.mean(divs), 4),
                "exacto": extras[0].get("completo", ""),
            }
            filas.append(fila)
            print(f"  {alg:<11} soluciones {fila['soluciones']:5.1f}  HV {fila['hv_medio']:.3f} "
                  f"(+-{fila['hv_desv']:.3f})  diversidad {fila['diversidad_media']:.3f}")
            guardar["frentes"][alg] = frentes[0].soluciones

        with open(os.path.join(CARPETA_RES, f"frentes_{inst.nombre}.json"), "w", encoding="utf-8") as f:
            json.dump(guardar, f)

    ruta = os.path.join(CARPETA_RES, "resumen.csv")
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print("\nguardado", ruta)
    return filas

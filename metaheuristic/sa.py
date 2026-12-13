import math
import random

from pareto import Archivo


def vecino(ruta):
    a = ruta[:]
    i, j = sorted(random.sample(range(len(a)), 2))
    if random.random() < 0.5:
        a[i:j + 1] = reversed(a[i:j + 1])
    else:
        a[i], a[j] = a[j], a[i]
    return a


def pesos_aleatorios():
    w = [random.random() for _ in range(3)]
    s = sum(w)
    return [x / s for x in w]


def recocido_simulado(inst, iniciales, semilla, ejecuciones=10, iteraciones=None,
                      t0=0.3, enfriamiento=None):
    random.seed(semilla)
    if iteraciones is None:
        iteraciones = 800 * inst.n
    if enfriamiento is None:
        enfriamiento = (0.001 / t0) ** (1.0 / iteraciones)

    archivo = Archivo()
    for obj, ruta in iniciales.soluciones:
        archivo.anadir(obj, ruta)
    intentos = 0
    while not len(archivo) and intentos < 10000:
        ruta = list(range(1, inst.n))
        random.shuffle(ruta)
        obj = inst.evaluar(ruta)
        if obj is not None:
            archivo.anadir(obj, ruta)
        intentos += 1
    if not len(archivo):
        return archivo

    escalas = [max(o[k] for o, _ in archivo.soluciones) or 1.0 for k in range(3)]

    def coste(obj, w):
        return sum(w[k] * obj[k] / escalas[k] for k in range(3))

    for _ in range(ejecuciones):
        w = pesos_aleatorios()
        obj, ruta = random.choice(archivo.soluciones)
        ruta = list(ruta)
        f = coste(obj, w)
        t = t0
        for _ in range(iteraciones):
            nueva = vecino(ruta)
            obj_n = inst.evaluar(nueva)
            if obj_n is not None:
                archivo.anadir(obj_n, nueva)
                f_n = coste(obj_n, w)
                delta = f_n - f
                if delta < 0 or random.random() < math.exp(-delta / t):
                    ruta, f = nueva, f_n
            t *= enfriamiento
    return archivo

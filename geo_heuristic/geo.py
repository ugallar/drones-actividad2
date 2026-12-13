import math

from pareto import Archivo

PESOS = [0.0, 0.25, 0.5, 0.75, 1.0]


def vecino_mas_cercano(inst, alfa):
    n = inst.n
    d_media = sum(map(sum, inst.D)) / (n * (n - 1))
    r_media = sum(map(sum, inst.R)) / (n * (n - 1))

    ruta = []
    pendientes = set(range(1, n))
    actual, bat, rec = 0, inst.bateria, 0
    while pendientes:
        candidatos = []
        for v in pendientes:
            res = inst.paso(actual, v, bat, rec)
            if res is None:
                continue
            coste = alfa * inst.D[actual][v] / d_media + (1 - alfa) * inst.R[actual][v] / r_media
            candidatos.append((coste, v, res))
        if not candidatos:
            return None
        _, v, (bat, rec) = min(candidatos)
        ruta.append(v)
        pendientes.remove(v)
        actual = v
    return ruta


def barrido_angular(inst, sentido):
    hx, hy = inst.puntos[0]
    angulos = []
    for v in range(1, inst.n):
        x, y = inst.puntos[v]
        angulos.append((sentido * math.atan2(y - hy, x - hx), v))
    angulos.sort()
    return [v for _, v in angulos]


def heuristica_geometrica(inst):
    archivo = Archivo()
    candidatas = [vecino_mas_cercano(inst, a) for a in PESOS]
    candidatas += [barrido_angular(inst, 1), barrido_angular(inst, -1)]
    for ruta in candidatas:
        if ruta is None:
            continue
        obj = inst.evaluar(ruta)
        if obj is not None:
            archivo.anadir(obj, ruta)
    return archivo

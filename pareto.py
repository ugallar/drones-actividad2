import math


def domina(a, b):
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))


def domina_o_igual(a, b):
    return all(x <= y + 1e-12 for x, y in zip(a, b))


class Archivo:
    def __init__(self):
        self.soluciones = []

    def anadir(self, obj, ruta):
        for o, _ in self.soluciones:
            if domina_o_igual(o, obj):
                return False
        self.soluciones = [(o, r) for o, r in self.soluciones if not domina(obj, o)]
        self.soluciones.append((obj, list(ruta)))
        return True

    def poda(self, cota):
        for o, _ in self.soluciones:
            if domina_o_igual(o, cota):
                return True
        return False

    def objetivos(self):
        return sorted(o for o, _ in self.soluciones)

    def __len__(self):
        return len(self.soluciones)


def no_dominadas(puntos):
    res = []
    for p in puntos:
        if not any(domina(q, p) for q in puntos if q != p) and p not in res:
            res.append(p)
    return res


def normalizar(puntos, minimos, maximos):
    res = []
    for p in puntos:
        q = []
        for x, lo, hi in zip(p, minimos, maximos):
            q.append((x - lo) / (hi - lo) if hi > lo else 0.0)
        res.append(tuple(q))
    return res


def hipervolumen_2d(puntos, ref):
    pts = sorted(p for p in no_dominadas(puntos) if p[0] < ref[0] and p[1] < ref[1])
    hv = 0.0
    y_ant = ref[1]
    for x, y in pts:
        if y < y_ant:
            hv += (ref[0] - x) * (y_ant - y)
            y_ant = y
    return hv


def hipervolumen_3d(puntos, ref=(1.1, 1.1, 1.1)):
    pts = [p for p in puntos if all(x < rr for x, rr in zip(p, ref))]
    niveles = sorted(set(p[2] for p in pts)) + [ref[2]]
    hv = 0.0
    for k in range(len(niveles) - 1):
        corte = [(p[0], p[1]) for p in pts if p[2] <= niveles[k]]
        hv += hipervolumen_2d(corte, ref[:2]) * (niveles[k + 1] - niveles[k])
    return hv


def diversidad(puntos):
    if len(puntos) < 2:
        return 0.0
    suma, cuenta = 0.0, 0
    for i in range(len(puntos)):
        for j in range(i + 1, len(puntos)):
            suma += math.dist(puntos[i], puntos[j])
            cuenta += 1
    return suma / cuenta

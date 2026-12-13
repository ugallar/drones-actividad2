import time

from pareto import Archivo


def branch_and_bound(inst, iniciales=None, limite=30.0):
    n = inst.n
    min_d = [min(inst.D[u][v] for u in range(n) if u != v) for v in range(n)]
    min_r = [min(inst.R[u][v] for u in range(n) if u != v) for v in range(n)]

    archivo = Archivo()
    if iniciales is not None:
        for obj, ruta in iniciales.soluciones:
            archivo.anadir(obj, ruta)

    estado = {"nodos": 0, "podas": 0, "cortado": False}
    t_fin = time.perf_counter() + limite
    ruta = []
    pendientes = set(range(1, n))

    def explorar(actual, d, r, bat, rec, resto_d, resto_r):
        estado["nodos"] += 1
        if estado["nodos"] % 2000 == 0 and time.perf_counter() > t_fin:
            estado["cortado"] = True
        if estado["cortado"]:
            return

        if not pendientes:
            res = inst.paso(actual, 0, bat, rec)
            if res is not None:
                archivo.anadir((d + inst.D[actual][0], r + inst.R[actual][0], res[1]), ruta)
            return

        if archivo.poda((d + resto_d, r + resto_r, rec)):
            estado["podas"] += 1
            return

        for v in sorted(pendientes, key=lambda v: inst.D[actual][v]):
            res = inst.paso(actual, v, bat, rec)
            if res is None:
                continue
            ruta.append(v)
            pendientes.remove(v)
            explorar(v, d + inst.D[actual][v], r + inst.R[actual][v], res[0], res[1],
                     resto_d - min_d[v], resto_r - min_r[v])
            pendientes.add(v)
            ruta.pop()

    explorar(0, 0.0, 0.0, inst.bateria, 0, sum(min_d), sum(min_r))
    return archivo, not estado["cortado"], estado["nodos"]

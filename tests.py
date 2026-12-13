from itertools import permutations

from geometria import segments_intersect, punto_dentro
from modelo import Instancia
from pareto import Archivo, domina, hipervolumen_2d, hipervolumen_3d
from exact_bb.bb import branch_and_bound
from geo_heuristic.geo import heuristica_geometrica
from metaheuristic.sa import recocido_simulado
from generar_instancias import generar

PEQUENA = {
    "nombre": "prueba",
    "hub": [0.0, 0.0],
    "destinos": [
        {"id": 1, "x": 3.8, "y": 0.5, "recarga": False},
        {"id": 2, "x": 1.0, "y": 3.5, "recarga": True},
        {"id": 3, "x": 5.0, "y": 4.0, "recarga": False},
        {"id": 4, "x": 0.0, "y": 2.0, "recarga": False},
        {"id": 5, "x": 3.5, "y": 2.5, "recarga": False},
        {"id": 6, "x": 6.5, "y": 1.0, "recarga": True},
    ],
    "nofly": [[[1.5, 1.0], [3.0, 1.0], [3.0, 3.0], [1.5, 3.0]],
              [[4.0, 0.0], [6.0, 0.0], [6.0, 2.0], [4.0, 2.0]]],
    "bateria": 14.0,
}


def test_segmentos():
    casos = [
        ((0, 0), (4, 4), (0, 4), (4, 0), True),
        ((0, 0), (4, 0), (4, 0), (4, 3), True),
        ((0, 0), (4, 0), (0, 1), (4, 1), False),
        ((0, 0), (4, 0), (2, 0), (6, 0), True),
        ((0, 0), (1, 0), (2, 0), (3, 0), False),
    ]
    return all(segments_intersect(p1, p2, q1, q2) == esp for p1, p2, q1, q2, esp in casos)


def test_punto_dentro():
    cuadrado = [(0, 0), (4, 0), (4, 4), (0, 4)]
    return punto_dentro((2, 2), cuadrado) and not punto_dentro((5, 2), cuadrado)


def test_pareto():
    a = Archivo()
    a.anadir((1, 5, 0), [1])
    a.anadir((5, 1, 0), [2])
    a.anadir((6, 6, 0), [3])
    a.anadir((0.5, 0.5, 0), [4])
    return (domina((1, 1, 0), (1, 2, 0)) and not domina((1, 2, 0), (2, 1, 0))
            and len(a) == 1 and abs(hipervolumen_2d([(0, 0)], (1, 1)) - 1) < 1e-9
            and abs(hipervolumen_3d([(0, 0, 0)], (1, 1, 1)) - 1) < 1e-9)


def test_grafo():
    inst = Instancia(PEQUENA)
    for a in range(inst.n):
        for b in range(inst.n):
            if a == b:
                continue
            cam = inst.caminos[a][b]
            for p, q in zip(cam, cam[1:]):
                if not inst.arista_libre(p, q):
                    return False
    return True


def comparar_con_fuerza_bruta(inst):
    fuerza = Archivo()
    for ruta in permutations(range(1, inst.n)):
        obj = inst.evaluar(ruta)
        if obj is not None:
            fuerza.anadir(obj, ruta)
    bb, completo, _ = branch_and_bound(inst, heuristica_geometrica(inst))
    sa = recocido_simulado(inst, heuristica_geometrica(inst), semilla=1)
    iguales = [round(x, 6) for o in bb.objetivos() for x in o] == [round(x, 6) for o in fuerza.objetivos() for x in o]
    redondear = lambda o: tuple(round(x, 6) for x in o)
    sa_valido = all(not any(domina(redondear(s), redondear(f)) for s in sa.objetivos())
                    for f in fuerza.objetivos())
    return completo and iguales and sa_valido and len(fuerza) > 0


def test_bb_contra_fuerza_bruta():
    if not comparar_con_fuerza_bruta(Instancia(PEQUENA)):
        return False
    for semilla in [1, 2, 3]:
        if not comparar_con_fuerza_bruta(Instancia(generar(8, semilla))):
            return False
    return True


def ejecutar_tests():
    print("Tests")
    ok = True
    for test in [test_segmentos, test_punto_dentro, test_pareto, test_grafo, test_bb_contra_fuerza_bruta]:
        res = test()
        print(f"  {test.__name__:<30} {'OK' if res else 'FALLA'}")
        ok = ok and res
    return ok


if __name__ == "__main__":
    ejecutar_tests()

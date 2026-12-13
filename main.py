import sys

from modelo import cargar
from tests import ejecutar_tests


def resolver_una(fichero):
    from exact_bb.bb import branch_and_bound
    from geo_heuristic.geo import heuristica_geometrica
    from metaheuristic.sa import recocido_simulado

    inst = cargar(fichero)
    print(f"Instancia {inst.nombre}: {inst.n - 1} destinos, {len(inst.nofly)} zonas no-fly, "
          f"bateria {inst.bateria}")
    geo = heuristica_geometrica(inst)
    sa = recocido_simulado(inst, geo, semilla=0)
    bb, completo, nodos = branch_and_bound(inst, geo)
    for nombre, archivo in [("Geometrico", geo), ("SA", sa), ("B&B", bb)]:
        print(f"\n{nombre}: {len(archivo)} soluciones no dominadas")
        for obj, ruta in sorted(archivo.soluciones):
            print(f"  d={obj[0]:7.2f}  r={obj[1]:5.3f}  recargas={obj[2]}  ruta={[0] + ruta + [0]}")
    if not completo:
        print(f"\n(B&B cortado por tiempo despues de {nodos} nodos)")


def main():
    if len(sys.argv) > 1:
        for fichero in sys.argv[1:]:
            resolver_una(fichero)
        return

    if not ejecutar_tests():
        print("Hay tests que fallan, no se hacen los experimentos")
        sys.exit(1)

    from experimentos import experimento
    ficheros = [f"instancias/n{n}.json" for n in [10, 15, 20, 25]]
    filas = experimento(ficheros)

    try:
        from graficas import dibujar
        dibujar(filas, ficheros)
    except ImportError:
        print("\nNo esta instalado matplotlib, no se generan las graficas")

    print("\nTerminado")


if __name__ == "__main__":
    main()

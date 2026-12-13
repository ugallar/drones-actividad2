import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from modelo import cargar

CARPETA = "graficas"
ESTILO = {"B&B": ("tab:blue", "o"), "Geometrico": ("tab:green", "s"), "SA": ("tab:red", "^")}


def guardar(fig, nombre):
    os.makedirs(CARPETA, exist_ok=True)
    ruta = os.path.join(CARPETA, nombre)
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  guardada", ruta)


def por_algoritmo(filas, campo):
    res = {}
    for f in filas:
        res.setdefault(f["algoritmo"], []).append((f["n"], f[campo], f))
    return res


def tiempo_vs_n(filas):
    fig, ax = plt.subplots(figsize=(6, 4))
    for alg, datos in por_algoritmo(filas, "tiempo_medio_s").items():
        ns = [d[0] for d in datos]
        ts = [max(d[1], 1e-4) for d in datos]
        ax.plot(ns, ts, marker=ESTILO[alg][1], color=ESTILO[alg][0], label=alg)
    ax.set_yscale("log")
    ax.set_xlabel("N (destinos)")
    ax.set_ylabel("tiempo medio (s, escala log)")
    ax.set_title("Tiempo frente a N")
    ax.set_xticks([10, 15, 20, 25])
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    guardar(fig, "tiempo_vs_n.png")


def barras(filas, campo, error, titulo, etiqueta, nombre):
    fig, ax = plt.subplots(figsize=(6, 4))
    algs = list(ESTILO)
    ns = sorted(set(f["n"] for f in filas))
    ancho = 0.25
    for k, alg in enumerate(algs):
        vals = [next(f[campo] for f in filas if f["n"] == n and f["algoritmo"] == alg) for n in ns]
        errs = None
        if error:
            errs = [next(f[error] for f in filas if f["n"] == n and f["algoritmo"] == alg) for n in ns]
        pos = [i + (k - 1) * ancho for i in range(len(ns))]
        ax.bar(pos, vals, ancho, yerr=errs, capsize=3, color=ESTILO[alg][0], label=alg)
    ax.set_xticks(range(len(ns)))
    ax.set_xticklabels([f"N={n}" for n in ns])
    ax.set_ylabel(etiqueta)
    ax.set_title(titulo)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()
    guardar(fig, nombre)


def frentes(ficheros_inst):
    fig, axs = plt.subplots(2, 2, figsize=(10, 8))
    for ax, fich in zip(axs.flat, ficheros_inst):
        inst = cargar(fich)
        with open(os.path.join("resultados", f"frentes_{inst.nombre}.json"), encoding="utf-8") as f:
            datos = json.load(f)
        for alg, sols in datos["frentes"].items():
            d = [s[0][0] for s in sols]
            r = [s[0][1] for s in sols]
            ax.scatter(d, r, color=ESTILO[alg][0], marker=ESTILO[alg][1], label=alg, alpha=0.7)
            for s in sols:
                if alg == "SA":
                    ax.annotate(str(s[0][2]), (s[0][0], s[0][1]), fontsize=7,
                                xytext=(3, 3), textcoords="offset points")
        ax.set_title(f"{inst.nombre} (numero = recargas)")
        ax.set_xlabel("distancia")
        ax.set_ylabel("riesgo acumulado")
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=8)
    fig.tight_layout()
    guardar(fig, "frentes_pareto.png")


def dibujar_ruta(ax, inst, ruta, titulo):
    for pol in inst.nofly:
        xs = [p[0] for p in pol] + [pol[0][0]]
        ys = [p[1] for p in pol] + [pol[0][1]]
        ax.fill(xs, ys, color="tab:red", alpha=0.3)
    seq = [0] + list(ruta) + [0]
    for a, b in zip(seq, seq[1:]):
        cam = inst.caminos[a][b]
        ax.plot([p[0] for p in cam], [p[1] for p in cam], color="tab:blue", linewidth=1.2)
    for v, (x, y) in enumerate(inst.puntos):
        if v == 0:
            ax.scatter(x, y, color="black", marker="*", s=150, zorder=3)
        elif inst.recarga[v]:
            ax.scatter(x, y, color="tab:orange", marker="s", s=40, zorder=3)
        else:
            ax.scatter(x, y, color="tab:blue", s=20, zorder=3)
    ax.set_title(titulo, fontsize=9)
    ax.set_aspect("equal")
    ax.set_xlim(-5, 105)
    ax.set_ylim(-5, 105)


def rutas(fich):
    inst = cargar(fich)
    with open(os.path.join("resultados", f"frentes_{inst.nombre}.json"), encoding="utf-8") as f:
        sols = json.load(f)["frentes"]["SA"]
    corta = min(sols, key=lambda s: s[0][0])
    segura = min(sols, key=lambda s: s[0][1])
    fig, axs = plt.subplots(1, 2, figsize=(10, 5))
    for ax, (obj, ruta), nombre in [(axs[0], corta, "mas corta"), (axs[1], segura, "mas segura")]:
        dibujar_ruta(ax, inst, ruta, f"{inst.nombre} - ruta {nombre}: d={obj[0]:.1f}, "
                                     f"r={obj[1]:.2f}, recargas={obj[2]}")
    fig.tight_layout()
    guardar(fig, f"rutas_{inst.nombre}.png")


def dibujar(filas, ficheros_inst):
    print("\nGraficas")
    tiempo_vs_n(filas)
    barras(filas, "hv_medio", "hv_desv", "Hipervolumen dominado", "hipervolumen (normalizado)",
           "hipervolumen.png")
    barras(filas, "diversidad_media", None, "Diversidad del frente", "distancia media entre soluciones",
           "diversidad.png")
    frentes(ficheros_inst)
    rutas(ficheros_inst[-1])

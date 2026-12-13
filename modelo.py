import heapq
import json
import math

from geometria import (euclidea, corta_poligono, punto_dentro, dist_segmento_poligono, inflar)

MARGEN = 3.0
INF = float("inf")


class Instancia:
    def __init__(self, datos):
        self.nombre = datos["nombre"]
        self.puntos = [tuple(datos["hub"])] + [(d["x"], d["y"]) for d in datos["destinos"]]
        self.recarga = [True] + [d["recarga"] for d in datos["destinos"]]
        self.nofly = [[tuple(v) for v in pol] for pol in datos["nofly"]]
        self.bateria = datos["bateria"]
        self.n = len(self.puntos)
        self._construir_grafo()

    def arista_libre(self, p, q):
        return not any(corta_poligono(p, q, pol) for pol in self.nofly)

    def riesgo(self, p, q):
        dmin = min(dist_segmento_poligono(p, q, pol) for pol in self.nofly)
        return 1.0 / (1.0 + dmin)

    def _construir_grafo(self):
        esquinas = []
        for pol in self.nofly:
            for w in inflar(pol, MARGEN):
                if not any(punto_dentro(w, otro) for otro in self.nofly):
                    esquinas.append(w)
        self.esquinas = esquinas

        nodos = self.puntos + esquinas
        total = len(nodos)
        vecinos = [[] for _ in range(total)]
        self.aristas_libres = 0
        self.aristas_bloqueadas = 0
        for i in range(total):
            for j in range(i + 1, total):
                p, q = nodos[i], nodos[j]
                if self.arista_libre(p, q):
                    d = euclidea(p, q)
                    r = self.riesgo(p, q)
                    vecinos[i].append((j, d, r))
                    vecinos[j].append((i, d, r))
                    if i < self.n and j < self.n:
                        self.aristas_libres += 1
                elif i < self.n and j < self.n:
                    self.aristas_bloqueadas += 1

        n = self.n
        self.D = [[0.0] * n for _ in range(n)]
        self.R = [[0.0] * n for _ in range(n)]
        self.caminos = [[None] * n for _ in range(n)]
        for s in range(n):
            dist, ries, previo = self._dijkstra(s, nodos, vecinos)
            for t in range(n):
                if t == s:
                    continue
                if dist[t] == INF:
                    raise ValueError(f"{self.nombre}: no hay camino entre {s} y {t}")
                self.D[s][t] = dist[t]
                self.R[s][t] = ries[t]
                camino = [t]
                while camino[-1] != s:
                    camino.append(previo[camino[-1]])
                self.caminos[s][t] = [nodos[k] for k in reversed(camino)]

        self.reserva = []
        for v in range(n):
            if self.recarga[v]:
                self.reserva.append(0.0)
            else:
                self.reserva.append(min(self.D[v][u] for u in range(n) if self.recarga[u]))

    def _dijkstra(self, s, nodos, vecinos):
        total = len(nodos)
        dist = [INF] * total
        ries = [0.0] * total
        previo = [-1] * total
        dist[s] = 0.0
        cola = [(0.0, s)]
        while cola:
            d, u = heapq.heappop(cola)
            if d > dist[u]:
                continue
            if u != s and u < self.n:
                continue
            for v, dv, rv in vecinos[u]:
                if d + dv < dist[v]:
                    dist[v] = d + dv
                    ries[v] = ries[u] + rv
                    previo[v] = u
                    heapq.heappush(cola, (dist[v], v))
        return dist, ries, previo

    def paso(self, u, v, bat, recargas):
        c = self.D[u][v]
        # solo recarga si no le llega para ir a v y desde v a la estacion mas cercana
        if self.recarga[u] and u != 0 and bat < c + self.reserva[v]:
            bat = self.bateria
            recargas += 1
        if c > bat:
            return None
        return bat - c, recargas

    def evaluar(self, ruta):
        d = r = 0.0
        bat, rec = self.bateria, 0
        actual = 0
        for sig in list(ruta) + [0]:
            res = self.paso(actual, sig, bat, rec)
            if res is None:
                return None
            bat, rec = res
            d += self.D[actual][sig]
            r += self.R[actual][sig]
            actual = sig
        return (d, r, rec)


def cargar(ruta_json):
    with open(ruta_json, encoding="utf-8") as f:
        return Instancia(json.load(f))

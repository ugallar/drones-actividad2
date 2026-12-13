import math

EPS = 1e-9


def orient(a, b, c):
    (x1, y1), (x2, y2), (x3, y3) = a, b, c
    v = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
    if abs(v) < EPS:
        return 0
    return 1 if v > 0 else -1


def on_seg(a, b, c):
    (x1, y1), (x2, y2), (x3, y3) = a, b, c
    return (min(x1, x2) - EPS <= x3 <= max(x1, x2) + EPS and
            min(y1, y2) - EPS <= y3 <= max(y1, y2) + EPS)


def segments_intersect(p1, p2, q1, q2):
    o1, o2 = orient(p1, p2, q1), orient(p1, p2, q2)
    o3, o4 = orient(q1, q2, p1), orient(q1, q2, p2)

    if o1 != o2 and o3 != o4:
        return True

    if o1 == 0 and on_seg(p1, p2, q1): return True
    if o2 == 0 and on_seg(p1, p2, q2): return True
    if o3 == 0 and on_seg(q1, q2, p1): return True
    if o4 == 0 and on_seg(q1, q2, p2): return True
    return False


def euclidea(p, q):
    return math.hypot(q[0] - p[0], q[1] - p[1])


def lados(poligono):
    m = len(poligono)
    for i in range(m):
        yield poligono[i], poligono[(i + 1) % m]


def corta_poligono(p, q, poligono):
    for a, b in lados(poligono):
        if segments_intersect(p, q, a, b):
            return True
    return False


def punto_dentro(p, poligono):
    x, y = p
    dentro = False
    for (x1, y1), (x2, y2) in lados(poligono):
        if (y1 > y) != (y2 > y):
            xc = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xc > x:
                dentro = not dentro
    return dentro


def dist_punto_segmento(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    wx, wy = p[0] - a[0], p[1] - a[1]
    den = vx * vx + vy * vy
    if den == 0:
        return euclidea(p, a)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / den))
    return euclidea(p, (a[0] + t * vx, a[1] + t * vy))


def dist_segmento_segmento(p1, p2, q1, q2):
    if segments_intersect(p1, p2, q1, q2):
        return 0.0
    return min(dist_punto_segmento(p1, q1, q2), dist_punto_segmento(p2, q1, q2),
               dist_punto_segmento(q1, p1, p2), dist_punto_segmento(q2, p1, p2))


def dist_segmento_poligono(p, q, poligono):
    return min(dist_segmento_segmento(p, q, a, b) for a, b in lados(poligono))


def centroide(poligono):
    n = len(poligono)
    return (sum(v[0] for v in poligono) / n, sum(v[1] for v in poligono) / n)


def inflar(poligono, margen):
    cx, cy = centroide(poligono)
    res = []
    for x, y in poligono:
        dx, dy = x - cx, y - cy
        l = math.hypot(dx, dy)
        res.append((x + dx / l * margen, y + dy / l * margen))
    return res

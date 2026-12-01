"""Adaptación de los motores originales de Bitácora 2; sin reimplementarlos."""
import math
from grafo import Grafo
from prim import prim, ResultadoMST
from kruskal import kruskal
from mst_algorithms import construir_red_electrica_ejemplo


def build_graph(n, edges):
    if type(n) is not int or not 0 <= n <= 300:
        raise ValueError("Se admiten de 0 a 300 vértices.")
    edges = list(edges)
    if len(edges) > 10000:
        raise ValueError("Máximo 10000 conexiones.")
    g = Grafo(n)
    for u, v, w in edges:
        if type(u) is not int or type(v) is not int or not (0 <= u < n and 0 <= v < n):
            raise ValueError("Vértice fuera de rango o no entero.")
        if u == v or isinstance(w, bool) or not isinstance(w, (int, float)) or not math.isfinite(w) or w < 0:
            raise ValueError("Se requieren aristas sin lazos y costos finitos no negativos.")
        g.agregar_arista(u, v, w)
    return g


def components(g):
    remaining = set(range(g.n_vertices))
    groups = []
    while remaining:
        stack = [min(remaining)]
        group = set()
        while stack:
            u = stack.pop()
            if u in group:
                continue
            group.add(u)
            stack.extend(v for v, _ in g.adj[u] if v not in group)
        remaining -= group
        groups.append(group)
    return groups


def prim_forest(g):
    """Prim original se aplica por componente; incluye vértices aislados."""
    result = ResultadoMST()
    for group in components(g):
        part = prim(g, min(group))
        for edge in part.aristas_mst:
            result.agregar(*edge)
        result.vertices_incluidos.extend(part.vertices_incluidos)
    return result


def serialize_graph(g):
    return dict(n=g.n_vertices, edges=[(u,v,w) for w,u,v in g.aristas()])


def serialize_result(r):
    return dict(edges=list(r.aristas_mst), cost=r.peso_total)


def deserialize_result(data):
    r = ResultadoMST()
    for edge in data['edges']:
        r.agregar(*edge)
    r.peso_total = data['cost']
    return r

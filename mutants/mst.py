import heapq
from prim import ResultadoMST
from union_find import UnionFind


def _kruskal(g, descending=False, no_cycles=False, skip_zero=False, skip_last=False):
    r, uf = ResultadoMST(), UnionFind(g.n_vertices)
    edges = sorted(g.aristas(),reverse=descending)
    if skip_last:
        edges = edges[:-1]  # M05: frontera excluye una arista necesaria
    for w,u,v in edges:
        if skip_zero and w == 0:  # M04: confunde costo cero con ausencia
            continue
        if no_cycles or uf.unir(u,v):
            r.agregar(u,v,w)
    return r


def expensive(g):
    return _kruskal(g,descending=True)


def cycles(g):
    return _kruskal(g,no_cycles=True)


def zero_edges(g):
    return _kruskal(g,skip_zero=True)


def last_edge(g):
    return _kruskal(g,skip_last=True)


def _prim(g, premature=False, index_zero=False):
    n, visited, r = g.n_vertices, set(), ResultadoMST()
    roots = list(range(n-1,-1,-1)) if index_zero else list(range(n))
    for root in roots:
        if root in visited:
            continue
        heap = [(0,root,-1)]
        while heap:
            if premature and len(visited) >= max(0,n-1):
                return r  # M03: corta antes de alcanzar el último vértice
            w,u,parent = heapq.heappop(heap)
            if u in visited:
                continue
            visited.add(u)
            if parent != -1:
                r.agregar(parent,u,w)
            for v,cost in g.adj[u]:
                if v not in visited and (not index_zero or v > 0):
                    heapq.heappush(heap,(cost,v,u))  # M06: frontera v>0 excluye vértice 0
    return r


def incomplete(g):
    return _prim(g,premature=True)


def index_boundary(g):
    return _prim(g,index_zero=True)


MUTANTS = {'M01':expensive,'M02':cycles,'M03':incomplete,'M04':zero_edges,'M05':last_edge,'M06':index_boundary}
DESCRIPTIONS = {'M01':'Kruskal orden descendente','M02':'Kruskal omite control de ciclos','M03':'Prim termina prematuramente','M04':'Kruskal descarta peso cero','M05':'Kruskal omite última arista ordenada','M06':'Prim excluye vecino con índice cero'}

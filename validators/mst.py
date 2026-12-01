"""Integridad por DFS propio; optimalidad por certificado de ciclo y NetworkX.

El certificado de ciclo equivale a cortes fundamentales: ninguna arista fuera
del bosque puede sustituir una arista más pesada del camino del bosque.
Se compara costo, no identidad de aristas: pueden existir varios óptimos.
"""
import math
import networkx as nx


def original(g):
    h = nx.Graph()
    h.add_nodes_from(range(g.n_vertices))
    h.add_weighted_edges_from((u,v,w) for w,u,v in g.aristas())
    return h


def _partition(n, adjacency):
    seen, groups = set(), []
    for root in range(n):
        if root in seen:
            continue
        stack, group = [root], set()
        while stack:
            u = stack.pop()
            if u in group:
                continue
            group.add(u)
            stack.extend(adjacency[u] - group)
        seen |= group
        groups.append(frozenset(group))
    return set(groups)


def integrity(g, r):
    n = g.n_vertices
    source = {(min(u,v),max(u,v)): w for w,u,v in g.aristas()}
    adj = {i:set() for i in range(n)}
    source_adj = {i:{v for v,_ in g.adj[i]} for i in range(n)}
    checks = dict(endpoints=True, existing_edges=True, weights=True, no_duplicates=True, acyclic=True)
    selected = set()
    for edge in r.aristas_mst:
        if len(edge) != 3:
            checks['endpoints'] = False
            continue
        u,v,w = edge
        if type(u) is not int or type(v) is not int or not (0 <= u < n and 0 <= v < n):
            checks['endpoints'] = False
            continue
        key = (min(u,v),max(u,v))
        if key not in source:
            checks['existing_edges'] = False
        if not isinstance(w,(int,float)) or isinstance(w,bool) or not math.isfinite(w) or source.get(key) != w:
            checks['weights'] = False
        if key in selected:
            checks['no_duplicates'] = False
        # Independiente de Union-Find y de los motores MST.
        stack, visited = [u], set()
        while stack:
            x = stack.pop()
            if x not in visited:
                visited.add(x)
                stack.extend(adj[x] - visited)
        if v in visited:
            checks['acyclic'] = False
        adj[u].add(v)
        adj[v].add(u)
        selected.add(key)
    groups = _partition(n, source_adj)
    checks['component_connectivity'] = _partition(n,adj) == groups
    checks['edge_count'] = len(r.aristas_mst) == n-len(groups)
    return dict(valid=all(checks.values()), checks=checks,
                certificate=dict(vertices=n, components=len(groups), expected_edges=n-len(groups), observed_edges=len(r.aristas_mst)))


def optimality(g, r):
    structural = integrity(g,r)
    checks = dict(structural_precondition=structural['valid'], declared_cost=False, cycle_certificate=False, independent_reference=False)
    certificate = dict(reference='NetworkX '+nx.__version__, tolerance='rel_tol=1e-12, abs_tol=1e-12')
    if not structural['valid']:
        return dict(valid=False,checks=checks,certificate=certificate)
    h = original(g)
    t = nx.Graph()
    t.add_nodes_from(h)
    t.add_weighted_edges_from(r.aristas_mst)
    calculated = math.fsum(w for _,_,w in r.aristas_mst)
    checks['declared_cost'] = isinstance(r.peso_total,(int,float)) and math.isfinite(r.peso_total) and math.isclose(r.peso_total,calculated,rel_tol=1e-12,abs_tol=1e-12)
    violations = []
    for u,v,data in h.edges(data=True):
        if t.has_edge(u,v):
            continue
        path = nx.shortest_path(t,u,v)  # camino único en el bosque, no optimización de rutas
        maximum = max(t[a][b]['weight'] for a,b in zip(path,path[1:]))
        if maximum > data['weight'] and not math.isclose(maximum,data['weight'],rel_tol=1e-12,abs_tol=1e-12):
            violations.append(dict(edge=[u,v],weight=data['weight'],path_maximum=maximum))
    reference = nx.minimum_spanning_tree(h,algorithm='boruvka' if len({d['weight'] for _,_,d in h.edges(data=True)}) == h.number_of_edges() else 'kruskal')
    reference_cost = math.fsum(d['weight'] for _,_,d in reference.edges(data=True))
    checks['cycle_certificate'] = not violations
    checks['independent_reference'] = math.isclose(calculated,reference_cost,rel_tol=1e-12,abs_tol=1e-12)
    certificate.update(calculated_cost=calculated, declared_cost=r.peso_total, reference_cost=reference_cost, violations=violations)
    return dict(valid=all(checks.values()),checks=checks,certificate=certificate)

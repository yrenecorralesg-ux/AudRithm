"""Comparación de presupuestos equivalentes y tiempos medidos por instancia."""
from collections import deque
from datetime import datetime, timezone
import hashlib
import json
import math
import platform
import statistics
import time
from algorithms.graphs import components, prim_forest, kruskal, serialize_graph, serialize_result
from prim import ResultadoMST
from validators.mst import integrity, optimality


def initial_proposal(g):
    """Bosque por cobertura BFS, orden de captura; no selecciona por costo."""
    result = ResultadoMST()
    seen = set()
    for start in range(g.n_vertices):
        if start in seen:
            continue
        seen.add(start)
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v, cost in g.adj[u]:
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
                    result.agregar(u, v, cost)
    return result


def budget_comparison(g, baseline, optimized):
    if not integrity(g, baseline)['valid'] or not optimality(g, optimized)['valid']:
        raise ValueError('Se requieren propuestas con cobertura equivalente y un resultado óptimo validado')
    initial, final = baseline.peso_total, optimized.peso_total
    if not math.isfinite(initial) or initial < 0 or not math.isclose(initial, sum(w for _, _, w in baseline.aristas_mst), rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError('El presupuesto inicial no coincide con sus conexiones')
    difference = initial-final
    return dict(initial_cost=initial, optimized_cost=final, reduction=difference,
                reduction_pct=100*difference/initial if initial else None,
                components=len(components(g)), baseline=serialize_result(baseline),
                baseline_method='Cobertura BFS por orden de registro; sin optimización de costos',
                interpretation='Reducción estimada del presupuesto de conexiones; no ahorro realizado. Misma cobertura, no equivalencia eléctrica operativa.')


def timing_summary(rows):
    medians = {name: statistics.median(r['elapsed_ns_per_call'] for r in rows if r['algorithm']==name) for name in ('Prim', 'Kruskal')}
    winner = min(medians, key=medians.get)
    loser = 'Kruskal' if winner=='Prim' else 'Prim'
    slow, fast = medians[loser], medians[winner]
    intervals = {}
    for name in medians:
        q = statistics.quantiles([r['elapsed_ns_per_call'] for r in rows if r['algorithm']==name], n=4, method='inclusive')
        intervals[name] = [q[0], q[2]]
    overlap = max(x[0] for x in intervals.values()) <= min(x[1] for x in intervals.values())
    return dict(median_ns=medians, faster_observed=winner if fast < slow else None,
                time_reduction_pct=100*(slow-fast)/slow if slow else None,
                speedup=slow/fast if fast else None, iqr_ns=intervals, iqr_overlap=overlap)


def executive_analysis(g, repetitions=7, batch=10):
    baseline = initial_proposal(g)
    engines = [('Prim', prim_forest), ('Kruskal', kruskal)]
    outputs = {name: fn(g) for name, fn in engines}
    for result in outputs.values():
        if not optimality(g, result)['valid']:
            raise ValueError('No se publica una comparación con resultados sin validar')
    if not math.isclose(outputs['Prim'].peso_total, outputs['Kruskal'].peso_total, rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError('Los motores discrepan en el costo')
    if not 3 <= repetitions <= 9 or not 1 <= batch <= 20:
        raise ValueError('Medición fuera del presupuesto permitido')
    rows = []
    for repeat in range(repetitions):
        order = engines if repeat%2==0 else list(reversed(engines))
        for position, (name, fn) in enumerate(order):
            before = time.perf_counter_ns()
            for _ in range(batch):
                fn(g)
            total = time.perf_counter_ns()-before
            rows.append(dict(algorithm=name, repetition=repeat+1, order=position+1,
                             batch=batch, elapsed_ns_batch=total, elapsed_ns_per_call=total/batch))
    return dict(budget=budget_comparison(g, baseline, outputs['Prim']),
                algorithms={name: serialize_result(r) for name,r in outputs.items()},
                timing=timing_summary(rows), measurements=rows,
                environment=dict(date=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
                    platform=platform.platform(),clock='perf_counter_ns',clock_resolution_s=time.get_clock_info('perf_counter').resolution,
                    repetitions=repetitions,batch=batch,warmup='una ejecución por motor antes de medir',
                    input_sha256=hashlib.sha256(json.dumps(serialize_graph(g),sort_keys=True).encode()).hexdigest(),
                    scope='Mismo grafo; orden alternado; validación y preparación fuera del tiempo. Medición empírica de este entorno, no prueba de superioridad universal.'))

import json
import sys
import time
from algorithms.graphs import build_graph, prim_forest, kruskal, serialize_result
from mutants.mst import MUTANTS


def main():
    data = json.load(sys.stdin)
    g = build_graph(data['graph']['n'],data['graph']['edges'])
    fn = {'Prim':prim_forest,'Kruskal':kruskal,**MUTANTS}[data['variant']]
    started = time.perf_counter_ns()
    result = fn(g)
    elapsed = time.perf_counter_ns()-started
    print(json.dumps(dict(result=serialize_result(result),elapsed_ns=elapsed),allow_nan=False))

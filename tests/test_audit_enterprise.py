import math
import pytest
from hypothesis import given, settings, strategies as st
from algorithms.graphs import build_graph, prim_forest, kruskal, serialize_graph, serialize_result
from prim import ResultadoMST
from validators.mst import integrity, optimality
from mutants.mst import MUTANTS
from agent.orchestrator import cases, audit, save_report
from agent.evaluator import evaluate
from agent.executor import execute


def result(edges, cost=None):
    r = ResultadoMST()
    for e in edges:r.agregar(*e)
    if cost is not None:r.peso_total = cost
    return r


@pytest.mark.parametrize('edges',[
    [(0,1,1)],  # no cubre componente
    [(0,1,1),(1,2,2),(0,2,4)],  # ciclo
    [(0,1,1),(1,0,1)],  # duplicado invertido
    [(0,1,99),(1,2,2)],  # peso alterado
    [(0,1,1),(2,3,2)],  # vértice inexistente
    [(0,0,1),(1,2,2)],  # arista inexistente/lazo
])
def test_integrity_negatives(edges):
    assert not integrity(cases()['triangulo'], result(edges))['valid']


@pytest.mark.parametrize('edges,cost',[
    ([(0,1,1),(0,2,4)],None),
    ([(1,2,2),(0,2,4)],None),
    ([(0,1,1),(1,2,2)],2),
    ([(0,1,1),(1,2,2)],4),
    ([(0,1,1),(1,2,2)],float('nan')),
])
def test_optimality_negatives(edges,cost):
    g=cases()['triangulo'];r=result(edges,cost)
    assert integrity(g,r)['valid']  # se aísla la propiedad de optimalidad/costo
    assert not optimality(g,r)['valid']


@pytest.mark.parametrize('fn',[prim_forest,kruskal])
def test_positive_boundaries_and_ties(fn):
    for g in [build_graph(0,[]),build_graph(1,[]),build_graph(4,[]),*cases().values()]:
        r=fn(g)
        assert integrity(g,r)['valid']
        assert optimality(g,r)['valid']
    g=cases()['empates']
    assert optimality(g,result([(0,2,1),(1,2,1)]))['valid']


@st.composite
def graph_inputs(draw):
    n=draw(st.integers(0,8))
    edges=[]
    for u in range(n):
        for v in range(u+1,n):
            if draw(st.booleans()):edges.append((u,v,draw(st.integers(0,30))))
    return n,edges


@given(graph_inputs())
@settings(max_examples=60,deadline=None,derandomize=True)
def test_properties_and_independent_differential(data):
    g=build_graph(*data)
    for fn in (prim_forest,kruskal):
        r=fn(g)
        assert integrity(g,r)['valid']
        assert optimality(g,r)['valid']  # referencia versionada independiente


def test_all_mutants_have_a_detecting_input():
    for name,fn in MUTANTS.items():
        assert any(not optimality(g,fn(g))['valid'] for g in cases().values()),name


@pytest.mark.parametrize('n,edges',[(2,[(0,2,1)]),(2,[(0,1,float('inf'))]),(2,[(0,1,-1)]),(2,[(0,0,1)]),(-1,[]),(301,[])])
def test_reject_invalid_input(n,edges):
    with pytest.raises(ValueError):build_graph(n,edges)


def test_executor_and_real_cycle(tmp_path):
    g=cases()['triangulo']
    report=audit(variants=['Prim','M01'],graphs={'triangulo':g},cycles=2)
    assert len(report['records'])==4
    for r in report['records']:
        if r['hypothesis']['variant']=='M01':
            assert r['evaluation']['decision']=='Rechazado'
            assert r['correction']['evaluation']['decision']=='Aceptado'
        else:assert r['evaluation']['decision']=='Aceptado'
    save_report(report,tmp_path);save_report(report,tmp_path)
    assert len((tmp_path/'audit.jsonl').read_text(encoding='utf-8').splitlines())==2


def test_unknown_and_insufficient_evidence():
    with pytest.raises(ValueError):execute('arbitrary',{'n':0,'edges':[]})
    assert evaluate(cases()['triangulo'],{'status':'error','message':'timeout'})['decision']=='Sin evidencia suficiente'


def test_valid_result_with_wrong_cost_is_rejected():
    g=cases()['triangulo'];r=kruskal(g);r.peso_total+=10
    verdict=evaluate(g,dict(status='ok',result=serialize_result(r)))
    assert verdict['decision']=='Rechazado'

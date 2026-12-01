import pytest
from algorithms.business_case import initial_proposal,budget_comparison,executive_analysis,timing_summary
from algorithms.graphs import build_graph,kruskal
from validators.mst import integrity


def test_equivalent_baseline_and_reduction():
    g=build_graph(3,[(0,1,5),(0,2,9),(1,2,2)])
    baseline=initial_proposal(g)
    assert integrity(g,baseline)['valid']
    b=budget_comparison(g,baseline,kruskal(g))
    assert b['initial_cost']==14 and b['optimized_cost']==7
    assert b['reduction']==7 and b['reduction_pct']==50


@pytest.mark.parametrize('g',[build_graph(0,[]),build_graph(3,[(0,1,0)]),build_graph(4,[])])
def test_zero_and_disconnected(g):
    b=budget_comparison(g,initial_proposal(g),kruskal(g))
    assert b['reduction']==0 and b['reduction_pct'] is None


def test_invalid_baseline_not_a_saving():
    g=build_graph(3,[(0,1,5),(0,2,9),(1,2,2)])
    bad=initial_proposal(build_graph(3,[(0,1,5)]))
    with pytest.raises(ValueError):budget_comparison(g,bad,kruskal(g))


def test_timing_formula_and_real_measurements():
    rows=[{'algorithm':name,'elapsed_ns_per_call':value} for name,value in [('Prim',20),('Kruskal',12)] for _ in range(7)]
    assert timing_summary(rows)['time_reduction_pct']==40
    g=build_graph(3,[(0,1,5),(0,2,9),(1,2,2)])
    report=executive_analysis(g)
    assert len(report['measurements'])==14
    assert report['algorithms']['Prim']['cost']==report['algorithms']['Kruskal']['cost']
    assert all(r['elapsed_ns_batch']>0 and r['batch']==10 for r in report['measurements'])

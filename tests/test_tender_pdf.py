import copy
from pathlib import Path
import pytest
from algorithms.graphs import build_graph, serialize_graph
from algorithms.business_case import executive_analysis
from commercial.tender_pdf import build_tender_pdf, check


def example():
    g=build_graph(3,[(0,1,1),(1,2,2),(0,2,4)])
    report=executive_analysis(g, repetitions=3, batch=1)
    report['cost_unit']='USD estimados'
    offer=dict(bidder='Ingeniería de prueba',client='Cliente de prueba',reference='LIC-2026-001',
        project='Conexión de tres sedes',scope='Evaluación de cobertura al menor costo.',currency='VES',
        analysis_hours=8,validation_hours=6,documentation_hours=4,rate=4675,exchange_ves_per_usd=935)
    return report,serialize_graph(g),['Sede A','Sede B','Sede C'],offer


def test_pdf_from_current_validated_costs():
    args=example()
    pdf=build_tender_pdf(*args)
    assert pdf.startswith(b'%PDF-') and len(pdf)>30000
    _,budget=check(*args)
    assert budget['optimized_cost']==3


def test_stale_graph_and_changed_budget_rejected():
    report,graph,names,offer=example()
    changed=copy.deepcopy(graph)
    changed['edges'][0]=(0,1,100)
    with pytest.raises(ValueError,match='red cambió'):build_tender_pdf(report,changed,names,offer)
    report['budget']['optimized_cost']=0
    with pytest.raises(ValueError,match='costos'):build_tender_pdf(report,graph,names,offer)


@pytest.mark.parametrize('value',[float('nan'),-1,True])
def test_invalid_hours_rejected(value):
    report,graph,names,offer=example()
    offer['analysis_hours']=value
    with pytest.raises(ValueError,match='Horas'):build_tender_pdf(report,graph,names,offer)


def test_disconnected_and_escaped_customer_text():
    report,_,_,offer=example()
    graph=build_graph(2,[])
    report=executive_analysis(graph,repetitions=3,batch=1)
    offer['client']='Cliente <b> & socios'
    assert build_tender_pdf(report,serialize_graph(graph),['A','B'],offer).startswith(b'%PDF-')

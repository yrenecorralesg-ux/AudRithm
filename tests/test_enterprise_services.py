import pandas as pd
import pytest
from ui_enterprise import read_network
from experiments.enterprise import generate,aggregate


def test_network_csv_and_isolated_nodes():
    g,names=read_network(pd.DataFrame({'origen':['A','B'],'destino':['B','C'],'costo':[0,3]}),4)
    assert g.n_vertices==4 and len(names)==4


@pytest.mark.parametrize('frame',[
    pd.DataFrame({'origen':['A'],'destino':['B'],'costo':[float('nan')]}),
    pd.DataFrame({'origen':['A'],'destino':['B'],'costo':[-1]}),
    pd.DataFrame({'origen':['A'],'destino':['B'],'costo':[float('inf')]}),
    pd.DataFrame({'origen':['A'],'destino':['A'],'costo':[1]}),
    pd.DataFrame({'bad':[1]}),
])
def test_network_input_rejections(frame):
    with pytest.raises(ValueError):read_network(frame)


def test_reproducible_families_and_dispersion():
    for family in ('aleatoria','estructurada','adversa'):
        assert generate(8,family,7).aristas()==generate(8,family,7).aristas()
    frame=pd.DataFrame([dict(algorithm='Prim',family='aleatoria',vertices=8,elapsed_ns=t) for t in (10,20,30,40,50)])
    row=aggregate(frame).iloc[0]
    assert row.median_ns==30 and row.q1_ns==20 and row.q3_ns==40

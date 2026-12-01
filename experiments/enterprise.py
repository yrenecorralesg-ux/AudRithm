import math
from pathlib import Path
import random
import time
import json
import pandas as pd
from algorithms.graphs import build_graph, prim_forest, kruskal
from validators.mst import optimality
from agent.orchestrator import environment


def generate(n,family,seed):
    if not 1 <= n <= 300 or family not in ('aleatoria','estructurada','adversa'):
        raise ValueError('Familia o tamaño fuera de límites')
    rng=random.Random(seed)
    edges=[(i,i+1,rng.randint(1,100) if family=='aleatoria' else 1) for i in range(n-1)]
    for u in range(n):
        for v in range(u+2,n):
            if family=='adversa' or (family=='aleatoria' and rng.random()<min(1,3/n)):
                edges.append((u,v,1 if family=='adversa' else rng.randint(1,100)))
    # Tope de build_graph; tamaños oficiales hasta 128 (<10000 aristas).
    return build_graph(n,edges)


def benchmark(sizes=(8,16,32,64,128),repetitions=5,seed=20261201,timeout=90):
    if not 1 <= repetitions <= 5 or not sizes or any(not 1 <= n <= 128 for n in sizes):
        raise ValueError('Experimento limitado a 128 vértices y cinco repeticiones')
    inputs=[(family,n,r,generate(n,family,seed+1000*j+31*n+r))
            for j,family in enumerate(('aleatoria','estructurada','adversa')) for n in sizes for r in range(repetitions)]
    rows=[];started=time.perf_counter()
    for fn in (prim_forest,kruskal):fn(inputs[0][3])
    for index,(family,n,r,g) in enumerate(inputs):
        functions=[('Prim',prim_forest),('Kruskal',kruskal)]
        if index%2:functions.reverse()
        for order,(name,fn) in enumerate(functions):
            if time.perf_counter()-started>timeout:raise TimeoutError('Presupuesto agotado; no se publica corrida parcial')
            before=time.perf_counter_ns();result=fn(g);elapsed=time.perf_counter_ns()-before
            # Verificación fuera del tiempo medido.
            if not optimality(g,result)['valid']:raise AssertionError('Resultado no validado')
            rows.append(dict(algorithm=name,family=family,vertices=n,edges=len(g.aristas()),repetition=r+1,
                             seed=seed+1000*('aleatoria','estructurada','adversa').index(family)+31*n+r,
                             elapsed_ns=elapsed,cost=result.peso_total,execution_order=order+1))
    return rows,dict(**environment(),seed=seed,sizes=list(sizes),repetitions=repetitions,
                     families=['aleatoria','estructurada','adversa'],warmup='una llamada por motor',
                     order='alternado',measurement='solo llamada; no generación ni validadores',
                     limits='preliminar de un entorno; n<=128; no demuestra complejidad asintótica')


def aggregate(frame):
    return frame.groupby(['algorithm','family','vertices']).elapsed_ns.agg(
        median_ns='median',minimum_ns='min',maximum_ns='max',std_ns='std',q1_ns=lambda x:x.quantile(.25),q3_ns=lambda x:x.quantile(.75)).reset_index()


def save(rows,metadata,directory):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    frame=pd.DataFrame(rows);frame.to_csv(directory/'raw.csv',index=False)
    table=aggregate(frame);table.to_csv(directory/'summary.csv',index=False)
    (directory/'metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    fig,axes=plt.subplots(1,3,figsize=(13,4),layout='constrained')
    for ax,family in zip(axes,metadata['families']):
        for name,color in [('Prim','#059669'),('Kruskal','#34495e')]:
            part=table[(table.family==family)&(table.algorithm==name)]
            ax.plot(part.vertices,part.median_ns/1e6,'o-',label=name,color=color)
            ax.fill_between(part.vertices,part.q1_ns/1e6,part.q3_ns/1e6,alpha=.15,color=color)
        ax.set(title=family,xlabel='Vértices',ylabel='Mediana (ms)');ax.grid(alpha=.2);ax.legend()
    fig.savefig(directory/'performance.png',dpi=180);plt.close(fig)

import csv
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import uuid
from algorithms.graphs import build_graph, serialize_graph
from .generator import propose
from .executor import execute, ROOT
from .evaluator import evaluate
from mutants.mst import MUTANTS, DESCRIPTIONS


def cases():
    return {
        'triangulo':build_graph(3,[(0,1,1),(1,2,2),(0,2,4)]),
        'peso_cero':build_graph(3,[(0,1,0),(1,2,1),(0,2,4)]),
        'puente':build_graph(4,[(0,1,1),(1,2,2),(0,2,3),(2,3,10)]),
        'desconectado':build_graph(5,[(0,1,2),(2,3,2)]),
        'empates':build_graph(3,[(0,1,1),(1,2,1),(0,2,1)]),
    }


def environment():
    try:
        commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True,stderr=subprocess.DEVNULL,timeout=5).strip()
        dirty = bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True,timeout=5).strip())
    except (OSError,subprocess.SubprocessError):
        commit,dirty = None,None
    digest = hashlib.sha256()
    for directory in ('src','algorithms','agent','validators','mutants','tests','experiments','scripts'):
        for path in sorted((ROOT/directory).rglob('*.py')):
            digest.update(path.relative_to(ROOT).as_posix().encode());digest.update(path.read_bytes())
    for path in sorted(ROOT.glob('*.py')):
        digest.update(path.name.encode());digest.update(path.read_bytes())
    return dict(python=sys.version,os=platform.platform(),cpu=platform.processor() or 'no disponible',
                dependencies={n:importlib.metadata.version(n) for n in ('networkx','pytest','hypothesis','pandas','streamlit')},
                commit=commit,dirty=dirty,source_sha256=digest.hexdigest(),
                isolation='venv + subproceso -I con entorno reducido; sin sandbox de SO ni bloqueo físico de red',
                date=datetime.now(timezone.utc).isoformat())


def audit(variants=None, graphs=None, cycles=2, progress=None):
    if cycles not in (1,2):
        raise ValueError('Se permiten uno o dos ciclos')
    variants = variants or ['Prim','Kruskal',*MUTANTS]
    graphs = graphs or cases()
    run_id = uuid.uuid4().hex
    records = []
    for cycle in range(1,cycles+1):
        for case,g in graphs.items():
            for variant in variants:
                h = propose(variant,case,cycle)
                observed = execute(variant,serialize_graph(g))
                judgment = evaluate(g,observed)
                # Corrección segura: descartar variante defectuosa y usar motor revisado.
                correction = None
                if judgment['decision'] == 'Rechazado':
                    replacement = 'Prim' if variant in ('M03','M06') else 'Kruskal'
                    corrected = execute(replacement,serialize_graph(g))
                    correction = dict(action='sustituir variante por implementación revisada',variant=replacement,
                                      observation=corrected,evaluation=evaluate(g,corrected))
                mutant = variant in MUTANTS
                decision = judgment['decision']
                classification = ('VP' if decision=='Rechazado' else 'FN') if mutant else ('FP' if decision=='Rechazado' else 'VN')
                if decision == 'Sin evidencia suficiente': classification = 'Sin evidencia'
                record = dict(run_id=run_id,cycle=cycle,hypothesis=h,input=serialize_graph(g),observation=observed,
                              evaluation=judgment,correction=correction,classification=classification,
                              mutation=DESCRIPTIONS.get(variant),human_review='Pendiente',date=datetime.now(timezone.utc).isoformat())
                records.append(record)
                if progress: progress(len(records)/(cycles*len(graphs)*len(variants)))
    return dict(run_id=run_id,records=records,environment=environment(),
                stop=f'{cycles} ciclos completos sobre banco fijo; máximo {cycles*len(graphs)*len(variants)} hipótesis. No se afirma convergencia universal.',
                ai_availability='Generador programático sin LLM en ejecución. Categoría A-D pendiente de confirmar con docente: la guía no define equivalencias. Asistencia de desarrollo declarada por separado.')


def detection_rows(report):
    rows = []
    for r in report['records']:
        rows.append(dict(run_id=report['run_id'],cycle=r['cycle'],case=r['hypothesis']['case'],variant=r['hypothesis']['variant'],
                         hypothesis_id=r['hypothesis']['id'],decision=r['evaluation']['decision'],classification=r['classification'],
                         integrity=(r['evaluation'].get('integrity') or {}).get('valid'),optimality=(r['evaluation'].get('optimality') or {}).get('valid'),
                         corrected_decision=r['correction']['evaluation']['decision'] if r['correction'] else None,
                         elapsed_ns=r['observation'].get('elapsed_ns')))
    return rows


def save_report(report, directory=None):
    directory = Path(directory or ROOT/'logs');directory.mkdir(parents=True,exist_ok=True)
    # Append-only: nuevas ejecuciones no borran las anteriores.
    with (directory/'audit.jsonl').open('a',encoding='utf-8') as stream:
        stream.write(json.dumps(report,ensure_ascii=False,allow_nan=False)+'\n')
    (directory/'latest_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    rows = detection_rows(report)
    with (directory/'detection_matrix.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

"""Subproceso fijo con entorno reducido, timeout y sin código arbitrario.

No constituye una barrera de seguridad de SO ni deshabilita físicamente la red.
Ejecuta exclusivamente código local revisado en la venv, sin servicios externos.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]


def execute(variant, graph, timeout=12):
    if variant not in ('Prim','Kruskal','M01','M02','M03','M04','M05','M06'):
        raise ValueError('Variante no permitida')
    env = {k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR','TEMP','TMP','PATH','LANG')}
    # -I ignora PYTHONPATH y paquetes del usuario. Bootstrap fijo y revisado.
    bootstrap = "import sys;sys.path[:0]=[sys.argv[1],sys.argv[1]+'/src'];from agent.worker import main;main()"
    started = time.perf_counter_ns()
    try:
        result = subprocess.run([sys.executable,'-I','-c',bootstrap,str(ROOT)],
                                input=json.dumps(dict(variant=variant,graph=graph)),text=True,
                                capture_output=True,timeout=timeout,cwd=ROOT,env=env)
        if result.returncode:
            return dict(status='error',message=result.stderr[-3000:],elapsed_ns=time.perf_counter_ns()-started)
        data = json.loads(result.stdout)
        return dict(status='ok',**data,process_elapsed_ns=time.perf_counter_ns()-started)
    except (subprocess.TimeoutExpired,OSError,json.JSONDecodeError) as exc:
        return dict(status='error',message=str(exc),elapsed_ns=time.perf_counter_ns()-started)

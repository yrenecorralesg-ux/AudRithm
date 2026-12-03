"""Solo dentro de Docker: registrar restricciones y ejecutar sin llamadas a IA."""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys


def main():
    source = Path('/opt/audrithm')
    work = Path('/tmp/audrithm')
    evidence = Path('/evidence')
    routes = Path('/proc/net/route').read_text()
    # network=none debe dejar únicamente loopback, sin ruta predeterminada.
    no_default_route = not any(line.split()[1:2] == ['00000000'] for line in routes.splitlines()[1:])
    no_credentials = not any('KEY' in name.upper() or 'TOKEN' in name.upper() or 'PASSWORD' in name.upper() for name in os.environ)
    blocked = False
    try:
        with socket.create_connection(('1.1.1.1', 443), timeout=2):
            pass
    except OSError:
        blocked = True
    checks = dict(no_default_route=no_default_route, external_connection_blocked=blocked,
                  no_credential_variables=no_credentials, non_root=os.getuid() != 0,
                  routes=routes, limitation='Sondeo puntual; revisar también docker inspect y controles del host.')
    evidence.mkdir(exist_ok=True)
    (evidence/'isolation_probe.json').write_text(json.dumps(checks, indent=2))
    if not all((no_default_route, blocked, no_credentials, checks['non_root'])):
        return 2
    shutil.copytree(source, work)
    result = subprocess.run([sys.executable, 'run_enterprise.py'], cwd=work, timeout=300)
    for directory in ('logs', 'experiments/enterprise_results'):
        shutil.copytree(work/directory, evidence/directory, dirs_exist_ok=True)
    return result.returncode


if __name__ == '__main__':
    raise SystemExit(main())

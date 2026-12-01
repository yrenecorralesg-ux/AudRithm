"""Crear esquema una vez, desde entorno de administración; nunca imprime DSN."""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from commercial.store import Store

if __name__ == '__main__':
    dsn = os.environ.get('AUDRITHM_DATABASE_URL')
    if not dsn:
        raise SystemExit('Configura AUDRITHM_DATABASE_URL de forma privada.')
    try:
        Store(dsn).initialize()
    except Exception:
        raise SystemExit('No se pudo inicializar el esquema; verifica conexión y permisos.') from None
    print('Esquema comercial inicializado.')

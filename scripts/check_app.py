"""Compatibilidad: verificación de la aplicación única integrada."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name("check_enterprise.py")), run_name="__main__")

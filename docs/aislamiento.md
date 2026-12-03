# Auditoría sin red ni credenciales

Estado al 03-12-2026: receta preparada, ejecución en contenedor pendiente.
`docker info` no pudo conectar al motor local. La ejecución en venv no prueba
aislamiento de SO. No se cambió la configuración del host ni se activó Docker.

Desde la raíz del repositorio, con Docker Desktop activo:

```powershell
docker build -f Dockerfile.audit -t audrithm-audit:revision .
docker create --name audrithm-audit-revision --network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 128 --memory 2g --cpus 2 --tmpfs /tmp:rw,nosuid,size=768m audrithm-audit:revision
docker inspect audrithm-audit-revision > tmp/docker_inspect.json
docker start -a audrithm-audit-revision
docker inspect --format '{{.State.ExitCode}}' audrithm-audit-revision
docker cp audrithm-audit-revision:/evidence tmp/evidencia_aislada
```

Crear `tmp` si no existe. Usar un nombre nuevo si ya existe el contenedor.
La construcción necesita Internet para descargar imagen y paquetes; la ejecución
usa `--network none`. No montar carpetas personales, sockets Docker, claves,
secretos Streamlit ni pasar variables del host. `.dockerignore` excluye los
secretos locales conocidos; revisar el contexto antes de construir.

El proceso usa UID 10001, código de imagen de solo lectura y copia de trabajo
efímera en `/tmp`. La evidencia queda en un volumen de `/evidence`, recuperable
después de terminar. Conservar inspect, sondeo, salida y código de terminación.
Revisar que NetworkMode sea `none`, ReadonlyRootfs sea true, CapDrop incluya ALL,
SecurityOpt contenga no-new-privileges y que no haya montajes adicionales.

`isolation_probe.json` exige usuario no root, ausencia de variables con nombres
de credenciales, ausencia de ruta predeterminada y fallo de conexión externa.
Es evidencia complementaria; no certifica seguridad universal. El contenedor
ejecuta código revisado, no scripts generados por Gemini. Gemini se usa fuera
de esta ejecución aislada y su activación no es requisito del banco determinista.

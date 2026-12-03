> Actualización 03-12-2026: consultar [matriz final](docs/matriz_final.md) y el expediente de defensa. Las cifras y pendientes de diciembre 1 que siguen son históricos.

# AudRithm Enterprise

**Algorithm Intelligence & Decision Assurance**
Decisiones inteligentes. Resultados verificables.

Aplicación única Python/Streamlit del Equipo 5, UNEG. Integra secuencias
(Kadane y fuerza bruta), redes (Prim y Kruskal con Union-Find) y auditoría
independiente con generador programático y configuración opcional de escenarios con Gemini. Prototipo académico con presentación
empresarial: no certificado ni listo para operación crítica.

## Estado de trabajo
Expediente de defensa del 4 de diciembre: [PDF de ocho páginas](output/pdf/AudRithm_Expediente_Defensa.pdf),
[matriz final](docs/matriz_final.md), [reproducción desde clon limpio](report/evidencia_clon_limpio.md)
y [bitácora consolidada](bitacora/consolidada_2026-12-03.md). La matriz original de ocho requisitos
sigue en [Bitácora 1](docs/matriz_cumplimiento.md). Reportes permite consultar ambas y descargar el PDF.
La reproducción de f412d12 pasó 139 pruebas, 80 registros y 150 mediciones; diez vistas sin excepciones.
La revisión humana, la llamada real a Gemini, la ejecución Docker sin red y el video siguen pendientes.

Integración Enterprise autorizada para publicación el 1 de diciembre de 2026.
La aplicación Streamlit usa `app.py` en la rama `main`. Incluye el diagrama
animado de auditoría en Inicio. `VERSION` conserva el identificador académico;
la revisión humana de las conclusiones sigue pendiente.

## Instalación y comando único
Python 3.13 recomendado; CI conserva Python 3.11 y 3.13. No usar datos laborales
ni credenciales. Los paquetes se instalan en una venv exclusiva. Desde la raíz:

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_all.ps1
.\.venv\Scripts\python.exe -m streamlit run app.py
```

El Bypass anterior afecta solo al proceso invocado, no cambia la política del
sistema. Si la política permite scripts, basta `./run_all.ps1`.

Linux/macOS:

```bash
sh run_all.sh
.venv/bin/python -m streamlit run app.py
```

Los scripts crean venv, instalan requirements.txt y ejecutan QA, dos ciclos de
auditoría y experimentos. Instalación inicial requiere acceso al registro de
paquetes. Los algoritmos y la auditoría no requieren servicios de red.
En un entorno ya instalado: `python run_enterprise.py`.
No se ejecutan experimentos al abrir la interfaz.

Comandos individuales (usar el Python de la venv):

```text
python -m pytest tests -q
python scripts/check_enterprise.py
python run_pipeline.py --qa-only
```

El pipeline histórico de secuencias y sus comandos siguen documentados en
`docs/README_bitacora1.md`. Sus resultados archivados conservan fecha y entorno
originales; no son mediciones de la integración nueva.

## Arquitectura y módulos
- app.py: punto de entrada único; enterprise_entry.py organiza ocho vistas.
- ui_enterprise.py: dashboard, CSV de series/redes, comparación, auditoría,
  reportes y rendimiento. legacy_views.py encapsula las vistas originales.
- src/audrithm/: motores y servicios de secuencias preservados.
- src/{grafo,prim,kruskal,union_find,mst_algorithms,planificador}.py:
  motores originales de Bitácora 2, conservados sin reatribuirlos.
- algorithms/graphs.py: fachada de entrada, serialización y Prim por componente.
- agent/: generator propone; executor ejecuta variante fija con timeout;
  evaluator verifica; orchestrator registra ciclos y correcciones.
- validators/mst.py: integridad independiente por DFS, optimalidad por
  certificado de ciclo y referencia NetworkX 3.4.2.
- mutants/mst.py: seis alteraciones reales de orden, ciclos, parada y fronteras.
- tests/: suites heredadas y nuevas; Hypothesis, diferencial y negativas.
- experiments/enterprise.py: medición pareada y agregación de medianas/dispersión.
- logs/: JSONL, certificados, matriz, manifest, QA y evidencia de interfaz.
- bitacora/: matriz y avance; report/: contenido del expediente y cinco diapositivas.

## Contratos y limitaciones
Secuencias: entre 1 y 1000 enteros en la web; vacío produce ValueError en el motor.
El resultado es suma, intervalo inclusivo base cero y subarreglo. Los empates
usan menor inicio y después menor fin. El CSV requiere columna entera; los datos
históricos describen beneficios observados, no predicción financiera.

Redes: grafo simple no dirigido, costos finitos no negativos, sin lazos,
máximo 300 vértices y 10000 conexiones en el adaptador. Duplicados conservan el
menor costo conforme a Grafo original. CSV origen,destino,costo; los nombres se
mapean a índices y se pueden declarar nodos aislados. Desconectados devuelven
bosque por componente, nunca conectividad ficticia. MST no es ruta más corta,
no garantiza redundancia, capacidad eléctrica ni continuidad. Los costos de
Ciudad Guayana se preservan como ejemplo académico no verificado operacionalmente.

## Validadores y certificados
Integridad verifica existencia/pesos, endpoints, duplicados, ciclos, componentes
y n-c aristas. No usa el Union-Find del motor. Optimalidad exige estructura válida,
recalcula costo, comprueba caminos/cortes fundamentales y compara costo con
NetworkX (Boruvka con pesos distintos; Kruskal de biblioteca con empates).
No exige igual conjunto de aristas ante varios óptimos. Tolerancia numérica:
relativa y absoluta 1e-12. Se validan instancias, no corrección universal.
El costo del verificador se mantiene fuera del cronometraje del motor.

## Agente y mutaciones
Ciclo proponer -> ejecutar -> verificar -> corregir. Dos ciclos, cinco casos y
8 variantes: máximo 80 hipótesis. Cada hipótesis tiene ID, entrada, expectativa,
observación, certificado, decisión y corrección. Se detiene al completar ese
presupuesto; no se afirma convergencia ilimitada. Corregir sustituye una variante
rechazada por un motor revisado y lo vuelve a verificar: no genera código nuevo.

Decisiones: Aceptado, Rechazado, Sin evidencia suficiente. Errores/timeout no se
confunden con aceptación. M01 orden inverso, M02 sin control de ciclos, M03 corte
prematuro, M04 omitir ceros, M05 omitir arista final, M06 excluir índice cero.
La matriz VP/FN es detección de variantes sembradas por caso; sobrevivir en una
entrada que no activa el defecto no demuestra que haya una salida incorrecta.
Los originales se clasifican VN/FP. Cada mutante debe tener al menos un detector.

Un rechazo real de la afirmación del generador se conserva en
logs/refuted_generator_claim.json. Se declara que es sobre un mutante sembrado,
no un fallo espontáneo de un LLM. Revisión y justificación humana se exportan
por separado; la aplicación no las inventa ni las aprueba automáticamente.

## Rendimiento y evidencia
Semilla 20261201 con derivación documentada por caso. Familias aleatoria, cadena
estructurada y densa adversa con empates; tamaños 8,16,32,64,128; cinco repeticiones
por algoritmo, total 150 observaciones si se completa. Entradas generadas antes,
mismas entradas por par, calentamiento y orden alternado. perf_counter_ns mide
solo llamada del motor, no generación, validación, interfaz ni escritura.
Se exportan raw.csv, summary.csv, metadata.json y performance.png en
experiments/enterprise_results/. Resumen: mediana, min, max, std, Q1 y Q3.
Presupuesto preliminar 90 segundos. Un entorno y tamaños finitos no demuestran
complejidad ni superioridad universal. Prim por componentes tiene sobrecosto
por reasignar arreglos; ver report/informe_tecnico.md.

## Aislamiento e IA
venv y subproceso Python -I con entorno reducido, timeout y lista fija de motores.
No se heredan claves API y no se admite código o comando arbitrario del usuario.
Esto NO es sandbox de seguridad de SO ni bloqueo físico de red; no ejecutar
código hostil. El entorno es para código local inspeccionado y datos sintéticos.

La IA asistió implementación, pruebas, documentación y diseño: semáforo AMBAR,
pendiente de revisión por el equipo. No hay LLM en runtime; generador programático.
Disponibilidad A-D: el equipo debe confirmar su categoría con la docente,
porque la guía recibida pide declararla pero no define las equivalencias.
Logs conservan solicitud, versiones, semillas, hash de fuentes y estado Git dirty.
La demostración matemática y conclusión crítica siguen siendo responsabilidad humana.

## Demostración y publicación posterior
`report/demo_5_diapositivas.md` organiza 10 minutos y 5 de preguntas. En Auditoría,
ejecutar demo rápida Prim/M01, inspeccionar costo 3 frente a 6, rechazo,
certificado, corrección y segundo ciclo. Abrir logs y matriz. No sustituir demo
por diapositivas ni afirmar ejecución actual de un archivo archivado.

Después de autorización: revisar diff y pruebas, crear commits descriptivos,
publicar la rama, abrir PR, revisar y fusionar; Streamlit seguirá main/app.py.
No cambiar configuración del hosting antes de aprobar integración. Las nuevas
dependencias están declaradas y las rutas se anclan a la raíz. No hay segundo servidor.

Pendientes finales: revisión y contribuciones reales, nivel A-D, informe PDF
<=12 páginas más anexos, video, aprobación del equipo y tags v0.1-parte1/v1.0-final.
La trazabilidad detallada está en bitacora/matriz_integrador.md.

## Base comercial · Venezuela / VES

La navegación incluye **Empresa y planes**: demo pública de cuatro roles y
proyectos temporales. El espacio privado está implementado para OIDC y PostgreSQL,
pero cerrado hasta configurar ambos servicios. No hay cuentas reales ni pagos
activados en esta entrega. Planes propuestos en VES, sin precios definitivos.

Activación y límites: [docs/commercial_activation.md](docs/commercial_activation.md).
Requisitos de la imagen: [docs/estado_requisitos_imagen.md](docs/estado_requisitos_imagen.md).
Configuración sin credenciales: [.streamlit/secrets.example.toml](.streamlit/secrets.example.toml).
El servicio privado se prueba con SQLite local; PostgreSQL y login real requieren
validación posterior al provisionamiento. La demo no persiste datos privados.

## Configuración inicial con Gemini

La vista **Configurar escenario con IA** prepara un prompt a partir del perfil
empresarial. Gemini propone hipótesis y datos sintéticos de prueba. El usuario
revisa la tabla, verifica las expectativas y confirma la carga del CSV en Redes.
La auditoría también admite los tres casos del escenario confirmado.

Se conserva el listado de vértices aislados en JSON. No se sobrescriben los datos
del repositorio. La unidad de costo corresponde al perfil, sin asumir USD.

Activación, límites y pasos para Google AI Studio/Streamlit:
[docs/gemini_setup.md](docs/gemini_setup.md). Sin clave puede recorrerse el ejemplo
local, identificado como programático y sin llamadas a IA. Las pruebas HTTP usan
respuestas simuladas; la llamada real requiere la clave privada del propietario.

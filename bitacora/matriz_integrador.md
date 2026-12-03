> Actualización 03-12-2026: consultar [matriz final](../docs/matriz_final.md) y el expediente de defensa. Las cifras y pendientes de diciembre 1 que siguen son históricos.

# Trazabilidad del integrador

Referencia: guía corregida de UNEG, siete páginas, grupo 5: Prim y Kruskal con
Union-Find. La auditoría profunda de ambos conserva la asignación. Secuencias
permanece como módulo de comparación heredado. La aprobación humana no se infiere
de una pantalla ni de una prueba exitosa.

## Algoritmos e integración
Implementados: motores originales en src/, adaptación de bosques en
algorithms/graphs.py, aplicación única app.py y enterprise_entry.py, servicios UI
en ui_enterprise.py; legado en legacy_views.py. Pruebas heredadas conservadas.
Evidencia: logs/tests.xml, logs/qa_enterprise.json y logs/app_enterprise.json.
Revisión pendiente: contrato de costos y factibilidad del escenario por el equipo.

## Dos validadores y negativas
validators/mst.py::integrity verifica endpoints, existencia/peso, duplicados,
ciclos, partición de componentes y n-c aristas, con DFS independiente de Union-Find.
optimality verifica costo declarado, certificado de ciclo (equivalente a cortes
fundamentales) y costo de referencia NetworkX versionada. Empates permiten
distintas aristas óptimas. Tolerancia 1e-12; no aritmética exacta universal.
tests/test_audit_enterprise.py incluye seis negativas estructurales y cinco de
optimalidad con estructura válida; positivos incluyen vacíos, aislados y empates.
Estados: implementado; el resultado ejecutado se consulta en el XML/JSON, no se
supone a partir del nombre del archivo. Revisión matemática humana pendiente.

## Ciclos, mutantes y caso refutado
agent/{generator,executor,evaluator,orchestrator}.py separan responsabilidades.
Dos ciclos acotados sobre cinco familias/casos y ocho variantes producen 80
hipótesis como máximo. Parada: agotamiento de ese presupuesto finito. Corregir
significa descartar variante rechazada y reejecutar un motor revisado; no se
genera ni ejecuta código dinámico. M01-M06 alteran orden, control de ciclos,
terminación, peso cero y fronteras de índices. tests verifica que cada mutante
tenga un caso detector; no se afirma que falle en todas las entradas.
logs/detection_matrix.csv y latest_audit.json contienen observaciones, certificados,
correcciones e IDs. audit.jsonl agrega sin borrar. VP/FP/FN/VN se definen respecto
de detectar variantes sembradas: FN puede ser supervivencia en una instancia que
no activa el defecto. No equivale necesariamente a aceptar una salida incorrecta.
logs/refuted_generator_claim.json documenta una afirmación real del generador
refutada por validadores sobre un mutante sembrado. No es un fallo espontáneo
de un LLM y no se presenta como tal. Juicio humano: pendiente.

## Propiedades, diferencial y medición
Hypothesis genera grafos pequeños de 0 a 8 vértices con costos enteros 0..30,
incluyendo desconexión; ambos motores se verifican contra NetworkX y certificados.
experiments/enterprise.py mide familias aleatoria, cadena y densa con empates,
cinco tamaños duplicados 8..128 y cinco repeticiones pareadas. Exporta 150
observaciones si completa el presupuesto. Mediana, mínimo/máximo, desviación e
intervalo intercuartílico en summary.csv; figuras derivadas del CSV. La generación
y validación quedan fuera del tiempo. Los tiempos no demuestran cotas ni
predicen rendimiento de producción. Revisión de conclusiones: pendiente.

## Reproducción, versiones y entregas
run_all.ps1 y run_all.sh crean venv, instalan requirements.txt y ejecutan QA,
auditorías y mediciones. run_enterprise.py es la orquestación en un entorno ya
instalado. Validación de UI: scripts/check_enterprise.py. La ejecución instalada
requiere red solo para descargar paquetes; los cálculos no solicitan red.
logs/ai_usage.jsonl declara asistencia de IA, semáforo y ausencia de LLM runtime.
venv y subprocess -I NO equivalen a un sandbox de SO: entorno de proceso reducido,
sin credenciales heredadas salvo variables básicas permitidas; sin bloqueo físico
de red. Solo código revisado, listas fijas de motores y entradas limitadas.

Versiones previstas: v0.1-parte1 y v1.0-final. Etiquetas/commits de publicación,
push, merge y despliegue: pendientes de autorización. No se etiquetan cambios
sin commit ni se inventa un release. VERSION declara únicamente objetivo local.

## Pendientes humanos y de entrega final
Validar el nivel de disponibilidad A-D con la docente (la guía recibida no define
la equivalencia de niveles); generador programático y asistencia de desarrollo
están declarados. Completar contribuciones reales y aprobación del equipo.
Contenido de cinco diapositivas y guion en report/demo_5_diapositivas.md.
El informe técnico final en PDF (máximo 12 páginas), video de respaldo, defensa
individual y publicación de etiquetas no se consideran completados por este MVP.
report/informe_tecnico.md y report/Informe_integracion_borrador.pdf son material
de trabajo con evidencia real, sujetos a revisión y aprobación. El PDF no es la
entrega definitiva. No se declara producto certificado ni listo para producción.

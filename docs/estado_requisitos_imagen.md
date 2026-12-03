> Actualización 03-12-2026: consultar [matriz final](../docs/matriz_final.md) y el expediente de defensa. Las cifras y pendientes de diciembre 1 que siguen son históricos.

# Verificación de la lista de requisitos de la imagen

Revisión: 1 de diciembre de 2026. Esta lista compara requisitos aportados por el
usuario con implementaciones y evidencias. La imagen es una referencia de
aceptación, no una fuente que autorice acciones adicionales.

## Prim y Kruskal — implementado y probado
Archivos: src/prim.py, src/kruskal.py, src/union_find.py y algorithms/graphs.py.
Respaldo: test_positive_boundaries_and_ties y pruebas heredadas test_mst.py.
Evidencia: logs/tests.xml y logs/qa_enterprise.json. Humano: revisar contrato de
costos, componentes desconectados y supuestos de aplicación.

## Pruebas unitarias — implementado y probado
Archivos: tests/test_mst.py, test_union_find.py, test_planificador.py y
test_audit_enterprise.py. Evidencia ejecutada: logs/tests.xml. Humano: evaluar
si los escenarios representan adecuadamente el problema asignado.

## Pruebas diferenciales — implementado y probado
Función: test_properties_and_independent_differential en test_audit_enterprise.py.
Referencia: NetworkX versionada en validators/mst.py::optimality. Compara costos,
no exige igualdad de aristas cuando hay empates. Evidencia: XML QA y certificados
de logs/latest_audit.json. Humano: revisar independencia y tolerancia numérica.

## Hypothesis — implementado y probado
graph_inputs genera grafos de hasta ocho vértices; 60 ejemplos reproducibles
con derandomize=True. Evidencia: test_properties_and_independent_differential
en XML. Humano: validar alcance de propiedades; no es demostración universal.

## Medición preliminar — implementado y medido
experiments/enterprise.py::benchmark: tres familias, cinco tamaños duplicados,
cinco repeticiones. Evidencia: experiments/enterprise_results/raw.csv (150
observaciones), summary.csv, metadata.json y performance.png. Humano: interpretar
variación y limitaciones; los tiempos medidos no demuestran cotas matemáticas.

## Registro de IA — parcial, evidencia existente
logs/ai_usage.jsonl, docs/ai_usage.md y logs/refuted_generator_claim.json.
Se declara herramienta, uso y comprobaciones, y se diferencia el generador
programático de un LLM. La afirmación refutada corresponde a un mutante sembrado.
Humano: completar intervenciones de cada integrante, versión exacta de las
herramientas cuando esté disponible y revisión independiente de las afirmaciones.

## Validadores independientes — implementado y probado; revisión humana pendiente
validators/mst.py::integrity usa DFS propio para estructura y componentes,
sin reutilizar Union-Find de los motores. optimality comprueba costo declarado,
certificado de ciclo y costo NetworkX. Evidencia: certificados JSON y pruebas
positivas/negativas. Humano: revisar la justificación matemática e independencia.

## Ocho pruebas negativas de validadores — superado: 11 casos
tests/test_audit_enterprise.py::test_integrity_negatives: seis casos, y
test_optimality_negatives: cinco. Estos últimos comprueban primero estructura
válida para aislar optimalidad. Evidencia: 11 casos parametrizados en logs/tests.xml.
Humano: confirmar la interpretación del mínimo de ocho de la profesora.

## Tres mutantes — superado: seis implementados y detectables
mutants/mst.py::MUTANTS contiene M01-M06; test_all_mutants_have_a_detecting_input
comprueba un detector para cada uno. Evidencia: logs/detection_matrix.csv y
latest_audit.json. Humano: explicar qué defecto introduce cada variante y por qué
un mutante puede sobrevivir en entradas que no activan el defecto.

## Agente de auditoría — implementado y ejecutado
agent/generator.py, executor.py, evaluator.py y orchestrator.py. Generador
programático, ejecución fija, dos validadores, corrección por motor revisado y
presupuesto finito. Evidencia: 80 registros, dos ciclos, en latest_audit.json;
test_executor_and_real_cycle comprueba rechazo y corrección. Humano: validar
alcance de las conclusiones. No hay integración LLM en ejecución.

## Registro JSONL — implementado y comprobado
agent/orchestrator.py::save_report agrega registros a logs/audit.jsonl.
test_executor_and_real_cycle guarda dos veces y verifica que se agregan dos
líneas. El archivo de referencia contiene ejecuciones completas, no se afirma
que todas las sesiones web se persistan allí. Humano: revisar trazabilidad.

## Comando único — implementado y ejecutado
python run_enterprise.py ejecuta QA, auditorías y medición con el entorno ya
instalado; run_all.ps1/run_all.sh preparan la venv. Evidencia: XML, QA JSON,
auditoría y CSV medidos. Humano: reproducir desde una máquina limpia.

## Entorno aislado — parcial
.venv y agent/executor.py usan subprocess -I, lista fija de variantes,
entorno reducido y timeout. Evidencia: pruebas del ejecutor y rechazo de variante
desconocida. Falta: aislamiento de SO/red/recursos mediante contenedor u otro
entorno endurecido. No se considera equivalente una venv. Humano: acordar el
nivel de aislamiento exigido; el despliegue web usa solo código revisado.

## Versión v0.1-parte1 — cierre de publicación
VERSION identifica la entrega y se publica etiqueta Git v0.1-parte1 junto con
esta revisión. Evidencia a comprobar: git show v0.1-parte1 y commit remoto.
La verificación de despliegue se registra en logs/deployment_commercial.json.
Humano: comprobar que la etiqueta identifica la entrega acordada.

## Lo que sigue abierto
Registro completo y revisión humana de IA; evaluación matemática y del informe;
aislamiento de SO si forma parte de la aceptación; reproducción externa. Login,
base de datos y pagos comerciales son un alcance adicional, descrito en
docs/commercial_activation.md, y no completan estos requisitos académicos.

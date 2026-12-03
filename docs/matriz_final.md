# Matriz final · criterios para la defensa del 04-12-2026

Referencia: requisitos finales pegados por el usuario el 03-12-2026 y guía corregida del integrador. Complementa docs/matriz_cumplimiento.md (ocho requisitos de Bitácora 1); no la sustituye. Estado “completo técnico” no implica aprobación académica humana.

## Identificación, línea y alcance — completo documental
Archivo: report/expediente_defensa.md, sección 1. Evidencia: repositorio/commit de logs/final_verification/clean_clone.json; responsabilidades y disponibilidad IA A declaradas por el equipo el 03-12. Validación humana: defender aportes, confirmar significado institucional de A y pertinencia del caso empresarial.

## Arquitectura y dos iteraciones — completo técnico
Archivos: agent/generator.py, executor.py, evaluator.py, orchestrator.py. Función audit(cycles=2); parada por presupuesto finito. Evidencia: latest_audit.json, audit.jsonl y detection_matrix.csv en logs/final_verification; cada registro incluye ciclo, entrada, hipótesis, salida, certificado y corrección. Humano: revisar decisiones y límites; la animación de Inicio es explicación, no evidencia de ejecución.

## Seis mutantes, incluido sutil — completo técnico
Archivo: mutants/mst.py, M01-M06; M05/M06 de frontera. Prueba: tests/test_audit_enterprise.py::test_all_mutants_have_a_detecting_input. Evidencia por mutante: report/banco_mutantes.md y registro enlazado. Humano: ejecutar manualmente al menos triángulo y frontera, distinguir FN de salida incorrecta.

## Clasificación y matriz — completo técnico
Archivo: agent/orchestrator.py::detection_rows. Evidencia: detection_matrix.csv con VP/FN/VN/FP por instancia. FN significa variante sembrada superviviente, incluso cuando no se activa el defecto. No se elimina esa limitación para mejorar cifras. Humano: comprobar definiciones con la profesora y analizar cobertura del banco.

## Dos validadores, positivos y cuatro negativas por cada uno — completo técnico
Archivo: validators/mst.py::integrity/optimality. Pruebas: test_integrity_negatives (6), test_optimality_negatives (5), test_positive_boundaries_and_ties. Evidencia de ejecución: tests.xml y qa_enterprise.json del clon. Humano: revisar independencia del DFS frente a Union-Find y suficiencia del certificado de ciclo; NetworkX también puede tener defectos.

## Propiedades, referencia y cobertura de casos — completo técnico
Archivo: tests/test_audit_enterprise.py::test_properties_and_independent_differential. Dominio 0..8 nodos, pesos 0..30, 60 ejemplos deterministas; comparación con NetworkX 3.4.2 y certificados. Otros tests cubren inválidos y fronteras. Evidencia: XML con IDs, entradas concretas de auditoría en latest_audit.json. Humano: no equiparar banco finito con demostración universal; dominio de propiedades menor al máximo de aplicación.

## Correctitud formal y costo — parcial académico
Archivos: report/expediente_defensa.md, secciones 3 y 4; docs/correctness.md y complexity.md para secuencias. Invariantes de extendibilidad, inicialización/mantenimiento/terminación; sumatorias de adyacencias y conteos con constantes explícitas. Evidencia: argumento escrito vinculado al código. Humano: reconstruir y aprobar demostración y análisis; no considerar cumplido por pruebas verdes.

## Medición reproducible — completo técnico preliminar
Archivo: experiments/enterprise.py::benchmark/save. Evidencia: raw.csv, summary.csv, metadata.json, performance.png en logs/final_verification/experiments. Tres familias, cinco tamaños, cinco repeticiones, semilla y orden; 150 filas si termina correctamente. Bitácora 1 tiene su experimento separado de seis tamaños en results/. Humano: revisar dispersión y conclusiones en el rango medido; no presentar segundos de motor como ahorro monetario real.

## Afirmación refutada — completo técnico; reflexión humana pendiente
Archivos: agent/generator.py y logs/final_verification/refuted_generator_claim.json. Caso M01 triángulo: afirmación emitida, salida 6, referencia 3, rechazo y sustitución aceptada. Es generador programático, permitido por el texto final; no se presenta como fallo espontáneo de Gemini. Humano: redactar reflexión propia sobre confiabilidad y límites.

## Transparencia y bitácora — parcial humano
Archivos: docs/ai_usage.md, logs/ai_usage.jsonl, bitacora/consolidada_2026-12-03.md, report/expediente_defensa.md. Evidencia: intervenciones, prompts disponibles, verificaciones y semáforo. Humano: añadir cualquier intervención personal fuera de este chat y aprobar declaración; no inventar identificación exacta de modelo si no está expuesta.

## Entorno aislado — parcial
Ejecución verificada: venv nuevo, Python -I, lista de motores fija y timeout. Preparado: Dockerfile.audit, scripts/run_isolated.py, docs/aislamiento.md. Evidencia faltante: ejecución con Docker, docker inspect y isolation_probe.json; motor local no activo. Humano: activar Docker y ejecutar receta si la entrega requiere demostrar bloqueo de red de SO.

## Gemini real — pendiente de configuración, opcional para banco determinista
Archivos: agent/gemini_client.py, scenario.py y scenario_ui.py; docs/gemini_setup.md. Evidencia disponible: HTTP simulado, esquema, CSV, revisión y UI; logs/gemini_integration_verification.json. Falta llamada real con clave privada del propietario. Humano: configurar Secrets sin compartir clave y revisar salida antes de cargar CSV.

## Reproducción y versiones — completo técnico para commit del anexo; cierre pendiente
Archivos: run_all.ps1, run_all.sh, run_enterprise.py y report/evidencia_clon_limpio.md. Evidencia: logs/final_verification/. La reproducción no se hace con la venv de desarrollo. v0.1-parte1 existe. v1.0-final no se crea antes de resolver o aceptar explícitamente límites y revisión humana. Humano: aprobación de entrega y defensa individual.

## Exposición y respaldo — parcial
Archivo: report/demo_5_diapositivas.md, cinco participantes, diez minutos y cinco de preguntas. Evidencia técnica y PDF permiten respaldo sin red. Video de demo no grabado; guion de captura en report/demo_respaldo.md. Humano: ensayo cronometrado y grabación del sistema real, sin simular resultados en vivo.

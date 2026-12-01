# Resultado ejecutivo del escenario Ciudad Guayana

Modelo de planificación con costos estimados; no corresponde a cotizaciones
confirmadas, una obra contratada ni ahorros realizados. No se atribuye a una
empresa real. Unidad de presupuesto: miles de USD, distinta de los planes VES.

La propuesta inicial se construye con BFS por orden de registro, sin priorizar
costos. Está explícitamente identificada; no se presenta como un diseño entregado
por un ingeniero. El validador exige existencia/peso de aristas, ausencia de
ciclos, misma partición de componentes y n-c conexiones. Se compara con un bosque
óptimo verificado, no con construir todas las aristas candidatas.

Para data/red_municipal.csv: 12 instalaciones, 22 conexiones candidatas,
11 conexiones en cada alternativa, presupuesto inicial 118, optimizado 92,
reducción estimada 26 miles de USD (22,0338983 %). Si la base ya es óptima la
reducción es cero; con presupuesto cero el porcentaje no aplica. Para una
entrada desconectada se muestra advertencia y se compara por componente.

Los tiempos se miden sobre exactamente el mismo grafo con perf_counter_ns:
calentamiento de una llamada por motor, siete repeticiones de diez llamadas,
orden alternado. Se informa mediana por llamada, Q1/Q3, reducción de mediana
respecto del motor más lento y razón de tiempos. La generación y validación
quedan fuera del cronometraje. Si los intervalos se superponen se advierte que
la ventaja no es concluyente. No se convierten microsegundos en dinero.

Prim y Kruskal deben conservar el mismo costo óptimo. La eficiencia de la
implementación es evidencia empírica por entrada y entorno; el presupuesto
óptimo es una propiedad del modelo respaldada por validadores y demostración.
El escenario no incluye capacidad, redundancia, protección ni flujo de carga.

Implementación: algorithms/business_case.py y ui_enterprise.py::executive_result.
Pruebas: tests/test_business_case.py y scripts/check_enterprise.py. Cada ejecución
permite descargar JSON ejecutivo y CSV crudo con metadatos y huella de entrada.
Evidencia de referencia: logs/business_case_reference.json; sus tiempos pertenecen
al entorno local, no se atribuyen al servidor publicado. La máquina y su carga
pueden cambiar tiempos aunque las entradas y el procedimiento sean reproducibles.

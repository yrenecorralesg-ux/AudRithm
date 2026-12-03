> Actualización 03-12-2026: consultar [matriz final](../docs/matriz_final.md) y el expediente de defensa. Las cifras y pendientes de diciembre 1 que siguen son históricos.

# AudRithm Enterprise: borrador de expediente técnico

**Estado:** material asistido por IA, pendiente de validación de estudiantes;
no es el PDF final ni una certificación comercial.

## Problema y supuestos
Conectar cada componente alcanzable con costo total mínimo, grafo no dirigido,
sin lazos, costos finitos no negativos. La salida es bosque con n-c aristas.
Secuencias conserva el contrato no vacío y desempate de la Bitácora 1.

## Paradigma, corrección y costo
Prim crece por aristas seguras del corte entre visitados y no visitados; Kruskal
ordena aristas y mantiene componentes mediante Union-Find. Ambos algoritmos
son voraces. El certificado de ciclo verifica que ninguna arista externa mejora
el camino único en el bosque: sustituir una arista más pesada reduciría costo.
La referencia NetworkX verifica costo, no igualdad literal ante empates.
El equipo debe reconstruir la justificación de suficiencia y la terminación.
Complejidad del núcleo original: Prim con heap perezoso O(E log E + V) en el
grafo simple (log E = O(log V) para componentes no triviales); Kruskal ordena
O(E log E) más Union-Find. El adaptador de Prim vuelve a reservar arreglos por
componente, con costo adicional hasta O(cV); no se oculta en grafos desconectados.
Validación estructural por búsquedas puede costar O(VE); certificado de ciclo
por caminos hasta O(EV), más referencia. La auditoría no es costo del algoritmo
y no se incluye dentro del intervalo cronometrado del experimento.

## Arquitectura y evidencia
Consultar docs/integration_provenance.md y bitacora/matriz_integrador.md. La
evidencia reproducible es logs/qa_enterprise.json, tests.xml, latest_audit.json,
audit.jsonl, detection_matrix.csv y experiments/enterprise_results/.

## Análisis crítico y límites
Los validadores reducen confianza ciega en el generador. Un certificado válido
se limita al dominio y tolerancia documentados. Un banco finito no prueba
ausencia de defectos ni sensibilidad universal; la supervivencia de una mutación
en un caso no siempre implica una salida incorrecta. La referencia independiente
tampoco es infalible. Evitar sobreajuste exige casos nuevos y revisión humana.
Optimalidad bajo costos no implica capacidad, redundancia ni conveniencia
empresarial. No se usa ni se requiere IA para decidir la validez del certificado.

## Conclusión a completar por el equipo
Describir tendencias y excepciones del CSV real, vincularlas con teoría y límites,
identificar afirmaciones refutadas y decisiones humanas. No completar este juicio
como si hubiera sido aprobado por estudiantes. Preparar PDF <=12 páginas más
anexos, video y declaración tecnológica antes de la entrega final.

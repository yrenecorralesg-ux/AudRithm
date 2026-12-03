# Banco de mutantes · evidencia ejecutada

Versión auditada: f412d128188f5681d6da68cd633a443969b607b9. Semilla y plataforma en los metadatos.

## M01 · Kruskal orden descendente
- Archivo: mutants/mst.py; versión: commit del encabezado.
- Expectativa: al activar el defecto, rechazar por estructura o costo.
- Detector observado: C1-triangulo-M01.
- Entrada: `{"n": 3, "edges": [[0, 1, 1], [0, 2, 4], [1, 2, 2]]}`.
- Salida: `{"edges": [[0, 2, 4], [1, 2, 2]], "cost": 6.0}`.
- Decisión: Rechazado; clasificación VP.
- Rechazos en este banco: 6/10.
- Certificado y corrección: logs/final_verification/latest_audit.json, mismo hypothesis.id.
- Revisión humana: comprobar manualmente entrada, defecto y certificado.

## M02 · Kruskal omite control de ciclos
- Archivo: mutants/mst.py; versión: commit del encabezado.
- Expectativa: al activar el defecto, rechazar por estructura o costo.
- Detector observado: C1-triangulo-M02.
- Entrada: `{"n": 3, "edges": [[0, 1, 1], [0, 2, 4], [1, 2, 2]]}`.
- Salida: `{"edges": [[0, 1, 1], [1, 2, 2], [0, 2, 4]], "cost": 7.0}`.
- Decisión: Rechazado; clasificación VP.
- Rechazos en este banco: 8/10.
- Certificado y corrección: logs/final_verification/latest_audit.json, mismo hypothesis.id.
- Revisión humana: comprobar manualmente entrada, defecto y certificado.

## M03 · Prim termina prematuramente
- Archivo: mutants/mst.py; versión: commit del encabezado.
- Expectativa: al activar el defecto, rechazar por estructura o costo.
- Detector observado: C1-triangulo-M03.
- Entrada: `{"n": 3, "edges": [[0, 1, 1], [0, 2, 4], [1, 2, 2]]}`.
- Salida: `{"edges": [[0, 1, 1]], "cost": 1.0}`.
- Decisión: Rechazado; clasificación VP.
- Rechazos en este banco: 8/10.
- Certificado y corrección: logs/final_verification/latest_audit.json, mismo hypothesis.id.
- Revisión humana: comprobar manualmente entrada, defecto y certificado.

## M04 · Kruskal descarta peso cero
- Archivo: mutants/mst.py; versión: commit del encabezado.
- Expectativa: al activar el defecto, rechazar por estructura o costo.
- Detector observado: C1-peso_cero-M04.
- Entrada: `{"n": 3, "edges": [[0, 1, 0], [0, 2, 4], [1, 2, 1]]}`.
- Salida: `{"edges": [[1, 2, 1], [0, 2, 4]], "cost": 5.0}`.
- Decisión: Rechazado; clasificación VP.
- Rechazos en este banco: 2/10.
- Certificado y corrección: logs/final_verification/latest_audit.json, mismo hypothesis.id.
- Revisión humana: comprobar manualmente entrada, defecto y certificado.

## M05 · Kruskal omite última arista ordenada
- Archivo: mutants/mst.py; versión: commit del encabezado.
- Expectativa: al activar el defecto, rechazar por estructura o costo.
- Detector observado: C1-puente-M05.
- Entrada: `{"n": 4, "edges": [[0, 1, 1], [0, 2, 3], [1, 2, 2], [2, 3, 10]]}`.
- Salida: `{"edges": [[0, 1, 1], [1, 2, 2]], "cost": 3.0}`.
- Decisión: Rechazado; clasificación VP.
- Rechazos en este banco: 4/10.
- Certificado y corrección: logs/final_verification/latest_audit.json, mismo hypothesis.id.
- Revisión humana: comprobar manualmente entrada, defecto y certificado.

## M06 · Prim excluye vecino con índice cero
- Archivo: mutants/mst.py; versión: commit del encabezado.
- Expectativa: al activar el defecto, rechazar por estructura o costo.
- Detector observado: C1-triangulo-M06.
- Entrada: `{"n": 3, "edges": [[0, 1, 1], [0, 2, 4], [1, 2, 2]]}`.
- Salida: `{"edges": [[2, 1, 2]], "cost": 2.0}`.
- Decisión: Rechazado; clasificación VP.
- Rechazos en este banco: 10/10.
- Certificado y corrección: logs/final_verification/latest_audit.json, mismo hypothesis.id.
- Revisión humana: comprobar manualmente entrada, defecto y certificado.

# Demo de respaldo · 90 segundos

Grabar el aplicativo real con la herramienta de captura disponible en el equipo. No se ha generado un video de esta ejecución. Si no se dispone de captura, usar PDF y CSV fechados identificándolos como evidencia archivada.

1. 0–15 s: Inicio, mostrar flujo animado. Explicar datos → hipótesis → ejecución → dos validadores → decisión → corrección → registro → humano.
2. 15–35 s: acceder al escenario JECANIRA, Optimización de redes. Mostrar 12 nodos, plan 118, óptimo 92, reducción estimada 26 (22,03%). Mantener visibles unidad y supuestos.
3. 35–65 s: Auditoría algorítmica → Demo rápida: correcto y mutante → Ejecutar auditoría. Triángulo con costos 1,2,4; Prim cuesta 3, M01 cuesta 6. Mostrar integridad aprobada, optimalidad rechazada y corrección aceptada en dos ciclos.
4. 65–80 s: Banco completo: seis mutantes, ejecutar si está precalculado durante grabación; mostrar matriz y explicar que FN es mutante superviviente por instancia. Alternativamente abrir CSV de evidencia con fecha y run_id.
5. 80–90 s: mostrar descarga JSONL/CSV y límites: banco finito, revisión humana. Cerrar con valor: revisar soluciones antes de decidir presupuesto.

Gemini no es necesario para esta demo estable. Si se incluye una llamada real, probar previamente la cuota y conservar una respuesta exportada con su procedencia. No presentar el ejemplo local como respuesta del proveedor.

Cuenta pública de demostración: analista@jecanira.example / AudRithm2026! . No usar datos confidenciales. Para exposición sin red: iniciar localmente `python -m streamlit run app.py` desde la venv instalada; conservar evidencias del clon como respaldo.

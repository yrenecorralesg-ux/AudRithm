# Bitácora consolidada · cierre técnico del 03-12-2026

El avance del 01-12 en avance.md es histórico; no representa el estado actual ni se reescribe como si conociera resultados posteriores.

## Integración conservada
Se integraron secuencias y árboles mínimos en una aplicación; motores originales y procedencia están documentados en docs/integration_provenance.md. Se añadieron validadores independientes, seis mutantes, agente de dos ciclos, JSONL, mediciones y caso empresarial. La etiqueta v0.1-parte1 ya fue publicada. La aplicación pública sigue main.

## Ampliación empresarial y Gemini
Se incorporaron sesión de empresa de prueba, roles preparados, contraste de plan de referencia 118 frente a óptimo 92, configuración empresarial, hipótesis estructuradas, revisión humana y exportación CSV por caso. Commit reproducido: f412d128188f5681d6da68cd633a443969b607b9. El proveedor Gemini está implementado y probado con HTTP simulado; llamada real pendiente de clave privada. Las cuentas OIDC y base privada no están activadas por existir el modo demo.

## Verificación de cierre
Se creó un clon independiente de main y una venv nueva, se ejecutó run_all.ps1 y se conservó evidencia en logs/final_verification. Resultado exacto: consultar clean_clone.json, qa_enterprise.json, tests.xml y report/evidencia_clon_limpio.md. No se usa el resultado de una ejecución anterior como si fuera de este clon.

Se preparó aislamiento Docker con usuario sin privilegios y red none. El motor Docker local no estaba activo: receta no validada en ejecución. Se documentó esa limitación en vez de afirmar que venv bloquea la red.

## Declaración del equipo
El usuario confirmó el 03-12: Yrene Corrales, arquitectura y diseño; David González, diseño de pruebas y mutantes; Johana Carvajal, carga CSV; Bryan Salazar, diseño comercial; José Ortiz, hipótesis. Disponibilidad IA A declarada. El equipo debe confirmar equivalencia con la docente, aportes y comprensión individual. Esta confirmación no se inventa a partir del historial de Git.

## Intervención de IA y juicio pendiente
Codex asistió en revisión, receta de aislamiento, expediente PDF, matriz final y preparación de defensa. Herramienta identificable: Codex; no se dispone aquí de versión exacta del modelo. Las verificaciones son automáticas y reproducibles; demostración, conclusión crítica, defensa y aceptación académica requieren revisión humana. No consta aprobación de esas partes.

## Entregables de revisión
report/expediente_defensa.md, output/pdf/AudRithm_Expediente_Defensa.pdf, report/evidencia_clon_limpio.md, report/banco_mutantes.md y docs/matriz_final.md. La matriz de ocho requisitos de Bitácora 1 sigue en docs/matriz_cumplimiento.md. Guion de respaldo: report/demo_respaldo.md. Falta grabar video y aprobar cierre antes de v1.0-final.

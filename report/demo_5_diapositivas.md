# Exposición: 10 minutos + 5 de preguntas

Actualización para el 04-12-2026. Presentación guardada en Spaces, cinco láminas.
Orden y tiempos: Yrene (1:20), David (2:40 con demo), Bryan (2:00), Johana (2:00), José (2:00).
Total 10:00. Si se usa el video de 90 segundos, forma parte del tiempo de David.
La descripción anterior por números que sigue conserva el esquema histórico de diciembre 1.

Estado verificado: clon limpio f412d12, 139 pruebas, 80 registros, 150 mediciones y diez vistas.
IA A declarada por el equipo. Matriz: 38 VP, 22 FN, 20 VN, 0 FP. Cada mutante tiene detector.
Gemini está implementado con revisión de hipótesis y CSV, pero falta llamada real del proveedor.
La receta Docker requiere ejecución. PDF de revisión en output/pdf/AudRithm_Expediente_Defensa.pdf.

Lámina 1: Yrene abre con «¿Cómo sabemos que una solución que conecta toda la red también utiliza bien el presupuesto?».
Explica alcance MST, contrato, arquitectura y diferencia entre propuesta y evaluación.

Lámina 2: David explica el ciclo y muestra Prim 3 frente a M01 6 en el triángulo, rechazo por optimalidad,
corrección aceptada y segundo ciclo. Vincula validadores con seis y cinco negativas y pruebas de propiedades.

Lámina 3: Bryan muestra comprador y caso JECANIRA, 118 frente a 92 y reducción estimada 26 (22,03%).
Los motores correctos conservan el óptimo; el ahorro del plan se compara contra la referencia válida.

Lámina 4: Johana explica CSV, perfil empresarial, prompt, revisión y aprobación de casos. Presenta matriz
de detección y la supervivencia por instancia; menciona CSV/JSON operativos y conectores futuros.

Lámina 5: José explica hipótesis refutable, propuesta comercial VES y límites. Cierra con diferencia
entre evidencia medida y argumento matemático, crítica humana, Gemini y aislamiento pendientes.

---

## 1. Problema, alcance y valor (1:30)
AudRithm integra análisis de secuencias y optimización de redes. Núcleo profundo:
Prim/Kruskal con Union-Find. Entrada: grafo no dirigido y costos no negativos.
Salida: bosque mínimo por componente. Mínimo costo no es redundancia, capacidad
ni aprobación de un diseño eléctrico. Mostrar dashboard con evidencia fechada.

## 2. Arquitectura y trazabilidad (1:30)
Generador programático propone condiciones refutables; ejecutor corre motores
fijos en subproceso -I con timeout; evaluador separado produce decisiones de
instancia; registro JSONL conserva entrada, versión, hipótesis y corrección.
Juicio humano pendiente. IA de desarrollo declarada Ámbar; no LLM runtime ni
sandbox de seguridad de SO. El código auditado y los datos son locales/sintéticos.

## 3. Certificados, pruebas y demo (3:00)
Mostrar triángulo (0-1=1,1-2=2,0-2=4). Prim correcto cuesta 3. M01 ordena al
revés y devuelve costo 6: estructura factible pero no mínima. En Auditoría,
ejecutar demo rápida. Abrir registro M01: integridad puede aprobar, optimalidad
rechaza con arista intercambiable y costo de referencia 3. Mostrar sustitución
por Kruskal y aceptación. Pasar al segundo ciclo y al log descargable. Esto
refuta una hipótesis realmente emitida por el generador sobre un mutante sembrado;
no se atribuye a un LLM. Una instancia aceptada no prueba correctitud universal.

## 4. Matriz y medición preliminar (2:00)
Abrir matriz: seis mutantes de orden, ciclos y fronteras. Explicar VP, FP y
supervivencia/FN por caso. Mostrar que cada mutante tiene al menos una entrada
detectora, incluyendo pesos cero y puentes. Abrir rendimiento: tres familias,
cinco repeticiones, medianas y dispersión. Citar cifras solo del CSV generado.
No afirmar una ventaja universal ni que una curva demuestre complejidad.

## 5. Riesgos, revisión y viernes (2:00)
Riesgos: sobreajuste al banco, tolerancia flotante, dependencia del verificador,
dominio limitado y aislamiento de proceso no adversarial. Para el viernes:
revisión matemática independiente, contribuciones reales, informe PDF <=12
páginas, video de respaldo, tags autorizados y defensa individual. Mostrar
bitacora/matriz_integrador.md y separar implementado de evidencia ejecutada.

## Contingencia
Sin red: venv ya instalada y python -m streamlit run app.py. Sin navegador:
python run_enterprise.py y abrir logs/latest_audit.json + detection_matrix.csv.
Los archivos archivados deben identificarse por fecha; no simular ejecución en vivo.

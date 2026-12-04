# Propuesta técnica y económica descargable

En Optimización de redes, después de Comparar alternativas, completar Preparar
propuesta para licitación. Registrar oferente, cliente, referencia, proyecto,
alcance, horas estimadas por actividad, moneda y tarifa. Preparar informe PDF y
descargar. No requiere otra llamada a IA ni cargos del proveedor.

El documento contiene resumen ejecutivo, red original y conexiones seleccionadas,
costos y reducción potencial frente a cobertura BFS, medianas medidas de Prim y
Kruskal, horas y honorarios, trazabilidad, límites y espacios de aprobación.
La numeración de nodos se relaciona con una tabla de instalaciones para evitar
etiquetas superpuestas. Las tablas largas continúan en páginas adicionales.

Antes de producir el PDF se compara la huella de la entrada y se recomputan los
costos con validadores. Si cambia la entrada o los datos comerciales, la descarga
anterior deja de estar disponible hasta preparar una nueva versión. El archivo se
genera en memoria por sesión; no se guardan propuestas de clientes en archivos
globales ni se envían ofertas a terceros.

Las horas son supuestos editables del oferente, no tiempos medidos ni ahorro
demostrado. Los honorarios (horas por tarifa) se separan del costo de conexiones.
No se convierten automáticamente microsegundos a dinero. El resultado es un
insumo para una licitación; el oferente adapta pliegos, requisitos legales,
impuestos, garantías, firmas y precios. No representa una oferta presentada.
La optimización es de cobertura al costo mínimo, no rutas mínimas de transporte.

Validación: tests/test_tender_pdf.py cubre generación, entrada desactualizada,
costos alterados, horas inválidas, texto especial y grafos desconectados.
tests/test_scenario_ui.py recorre generación local, verificación, carga,
comparación y preparación del PDF. El PDF de ejemplo de cuatro páginas se
renderiza con Poppler y se revisa visualmente.

Vista previa: después de preparar la propuesta se muestra el mismo PDF dentro
del sistema con el visor oficial streamlit-pdf, sin Adobe ni servicios externos.

Tarifa profesional de referencia: US$5/h. Tasa declarada por la usuaria para el
escenario: Bs 935/USD; equivalente Bs 4.675/h. Editable en el formulario.
Básico US$20 por empresa/mes (Bs 18.700), Avanzado US$50 por empresa/mes
(Bs 46.750) con propuestas de licitación y visor PDF. Precios propuestos
aprobados para exposición; cobros y control de suscripciones no activados.
La suscripción es independiente del esfuerzo profesional.

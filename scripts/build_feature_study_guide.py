"""Guía de estudio del flujo IA, evaluación y licitación; fuente editable compartida."""
from pathlib import Path
from html import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle

ROOT=Path(__file__).resolve().parents[1]
PAGES=[
('Qué resuelve el nuevo feature',[
('La explicación en una frase','AudRithm convierte una necesidad empresarial en escenarios de prueba propuestos por IA, verifica sus hipótesis mediante algoritmos y prepara una propuesta técnica y económica descargable para apoyar una licitación.'),
('Problema empresarial','Una empresa de ingeniería, telecomunicaciones o consultoría necesita comparar alternativas de conexión y justificar su oferta. El sistema reúne el contexto, los datos, la evaluación y el documento comercial en un mismo recorrido.'),
('Entrada y salida','Entrada: nombre y sector de la empresa, problemática, objetivo, casos de uso, restricciones y unidad de costo. Salida: tres casos de prueba, hipótesis verificadas, CSV, red recomendada, comparación económica y propuesta PDF con gráficos, horas y honorarios.'),
('Alcance que todos deben conocer','El formulario sirve a distintos sectores, pero el motor actual optimiza conexiones de costo mínimo con Prim y Kruskal. Una conexión puede representar un enlace VPN o una alternativa de infraestructura si el modelo y los costos son adecuados. No calcula rutas más cortas, capacidad, redundancia ni la factibilidad completa de una red VPN. Esas condiciones requieren ingeniería adicional.'),
('Responsabilidades','La IA propone hipótesis y datos sintéticos. El código comprueba las propiedades estructuradas y ejecuta los algoritmos. La persona revisa supuestos, pertinencia empresarial y datos, confirma la carga y aprueba la propuesta. La generación de un PDF no equivale a presentar o adjudicar una licitación.'),
('Mensaje para exponer','“Nuestro plus conecta el contexto del cliente con una evaluación verificable. La IA prepara una propuesta de datos; nuestros algoritmos la analizan y la empresa transforma la evidencia en una oferta comercial revisable.”'),
]),
('Recorrido de la demo paso a paso',[
('1. Describir la empresa','En Configurar escenario con IA, completar el perfil. Ejemplo: una contratista prepara una oferta para conectar sedes con el menor costo. Indicar enlaces bidireccionales, costos no negativos y datos de prueba. Mantener coherencia entre la cantidad de sedes y los ejemplos descritos.'),
('2. Preparar y generar','Pulsar Preparar prompt. Abrir la revisión del prompt. Autorizar el envío de información pública o sintética a OpenAI y pulsar Generar hipótesis y datos con IA. GPT devuelve una propuesta JSON, no ejecuta código. La clave permanece en los secretos del servidor.'),
('3. Revisar y verificar','Se muestran tres familias: normal, límite y adversa. Leer supuestos, hipótesis y conexiones. Se pueden editar las aristas. Pulsar Verificar hipótesis con los validadores: cada expectativa se compara con el resultado observado. Una hipótesis puede rechazarse; ese rechazo también es evidencia útil.'),
('4. Confirmar y evaluar','Revisar los tres casos, seleccionar el caso que se cargará, marcar la confirmación y pulsar Confirmar y cargar escenario. En Optimización de redes, usar Escenario configurado, elegir Ambos y pulsar Comparar alternativas. La carga preserva los vértices aislados junto al CSV.'),
('5. Preparar la licitación','Al final de la evaluación, completar Preparar propuesta para licitación: oferente, cliente, referencia, proyecto, alcance, horas, moneda, tasa y tarifa. Pulsar Preparar informe PDF de licitación. Revisar la vista previa y descargar el PDF.'),
('Cómo narrar el recorrido','“Primero contextualizamos el problema. La IA propone casos y expectativas. Después verificamos esas expectativas, comparamos las conexiones y finalmente preparamos una propuesta con resultados, horas y costos.” Si cambia la entrada, volver a comparar. Si cambia la oferta, volver a preparar el PDF.'),
]),
('Cómo funciona el código por debajo',[
('Formulario y contexto','agent/scenario_ui.py: config() selecciona proveedor, modelo y configuración privada. scenario_page() presenta el formulario y las acciones. capture() conserva la propuesta y su origen en la sesión. confirm_scenario() carga únicamente los datos confirmados por la persona.'),
('Construcción del prompt','agent/scenario.py: profile_data() valida campos y tamaños. build_prompt() combina el perfil con el alcance algorítmico y el contrato SCHEMA. Si el problema no encaja, el contrato exige supported=false y ningún caso ejecutable.'),
('Llamada a OpenAI','agent/openai_client.py: request_body() prepara Responses API con JSON Schema estricto y store=false. generate() envía el prompt, comprueba respuesta completa, detecta rechazos, valida el contenido y devuelve datos más trazabilidad. Modelo por defecto: gpt-6.2-sol, configurable. Una clave de Gemini no sirve para OpenAI.'),
('Validación y transformación','validate_bundle() comprueba estructura, tipos y reglas de negocio. graph_for() convierte nombres de sedes en índices para el grafo. verify_hypotheses() ejecuta Prim y Kruskal y contrasta expected con observed. case_csv() produce origen,destino,costo. export_zip() reúne CSV, vértices y metadatos.'),
('Evaluación y documento','algorithms/business_case.py: executive_analysis() valida resultados y mide ambos motores; budget_comparison() compara contra una cobertura inicial BFS. commercial/tender_pdf.py: check() verifica la entrada y los costos; build_tender_pdf() compone el documento; tender_download() gestiona formulario, descarga y vista previa. commercial/pricing.py centraliza tarifas y planes.'),
('Qué significa la trazabilidad','Se registran proveedor, modelo solicitado/devuelto, identificador de respuesta, uso reportado y huellas SHA-256 del prompt y respuesta. Una huella permite detectar cambios; no demuestra por sí sola que una afirmación sea correcta. No se exporta la clave API.'),
]),
('Algoritmos, hipótesis y pruebas',[
('Prim y Kruskal, explicado fácil','Prim construye la solución incorporando la conexión más barata disponible hacia un vértice nuevo, y el adaptador lo aplica por componente. Kruskal ordena las conexiones por costo y añade las que no forman ciclos. Pueden elegir aristas diferentes si hay empates, pero deben coincidir en el costo óptimo del bosque.'),
('Ejemplo pequeño para corrida manual','Sedes A, B y C. Conexiones: A-B cuesta 1; B-C cuesta 2; A-C cuesta 4. Prim desde A elige A-B y después B-C. Kruskal considera 1, 2 y 4 y elige las dos primeras. Costo mínimo: 3; aristas seleccionadas: 2; componentes: 1. Hipótesis minimum_cost=3: aceptada. La misma hipótesis con expected=6: rechazada.'),
('Cuatro propiedades verificables','minimum_cost: costo mínimo del bosque. components: cantidad de componentes. edge_count: cantidad de aristas que cubren los componentes sin ciclos. valid_forest: booleano de validez. La verificación se limita a property/expected para esa instancia; no certifica toda la explicación escrita por GPT.'),
('Validadores independientes','validators/mst.py: integrity() comprueba estructura, aristas existentes, pesos, ciclos y cobertura. optimality() utiliza un certificado de ciclos y una referencia NetworkX. Que Prim coincida con Kruskal ayuda, pero no sustituye estas verificaciones independientes.'),
('Qué son los mutantes','Son versiones con fallos de lógica introducidos deliberadamente, por ejemplo escoger conexiones caras o terminar antes. La auditoría intenta detectar sus efectos. No los genera GPT: pertenecen al banco programado. Un mutante puede sobrevivir si el caso no activa su defecto; no debe afirmarse detección universal.'),
('Qué evidencia puede mostrar el equipo','tests/test_scenario_generation.py cubre contratos y datos no confiables; test_openai_client.py cubre llamadas simuladas y errores; test_scenario_ui.py recorre la interfaz; test_tender_pdf.py cubre PDF, costos alterados y entradas desactualizadas. Una llamada simulada prueba el cliente, no demuestra disponibilidad real del proveedor.'),
]),
('Propuesta PDF y modelo comercial',[
('Qué recibe el cliente','Identificación del proceso, oferente y cliente; resumen ejecutivo; gráfico de la red con conexiones seleccionadas; tabla de sedes y aristas; presupuesto inicial y optimizado; mediciones de los motores; plan de horas; honorarios; trazabilidad y espacios de aprobación. La vista previa utiliza el mismo PDF descargable y no requiere Adobe.'),
('Cómo interpretar la reducción','La referencia inicial es un bosque BFS por orden de registro, con la misma cobertura, no una cotización real competidora. En el triángulo del ejemplo, BFS desde A puede seleccionar costos 1 y 4: total 5. Frente al óptimo 3, la reducción potencial es 2/5 = 40 %. Prim y Kruskal dan el mismo costo óptimo: la reducción económica no se atribuye a que uno de ellos sea más barato que el otro.'),
('Tiempos medidos y horas estimadas','El análisis habitual mide siete repeticiones de diez llamadas por motor con orden alternado y calentamiento. Esos tiempos computacionales no se convierten automáticamente en dinero. Las horas de análisis, revisión y documentación son estimaciones editables del oferente, no horas registradas ni ahorro demostrado.'),
('Tarifa profesional y tasa','US$5/hora. Referencia indicada para el escenario: Bs 935/USD. Cálculo: 5 x 935 = Bs 4.675/hora. Ejemplo de 18 horas: US$90 = Bs 84.150. La tasa es editable y no se presenta como una cotización oficial actual. El PDF conserva la tarifa final elegida.'),
('Dos suscripciones por empresa','Básico: US$20/mes, equivalente de referencia Bs 18.700. Ofrece configuración de escenarios con IA, CSV, comparación y validadores. Avanzado: US$50/mes, equivalente Bs 46.750. Añade la propuesta de licitación, gráficos, horas y PDF con vista previa. Los servicios profesionales se cotizan aparte.'),
('Estado de la oferta','Precios aprobados para la propuesta comercial de exposición. La demo permite explorar ambas modalidades y no cobra ni activa suscripciones. Proveedor IA externo, infraestructura dedicada, integraciones e impuestos se cotizan aparte. La empresa adapta el documento al pliego, garantías, firmas y requisitos de cada proceso.'),
]),
('Preparación del equipo y preguntas de defensa',[
('Yrene Corrales: arquitectura y diseño','Explicar cómo se conectan formulario, proveedor IA, validadores, motores y PDF. Mostrar el flujo inicial y las funciones build_prompt(), generate() y confirm_scenario(). Idea central: cada etapa tiene una responsabilidad y la carga exige revisión humana.'),
('David Gonzalez: pruebas y mutantes','Mostrar el triángulo, una hipótesis correcta y otra incorrecta, y describir integrity()/optimality(). Distinguir pruebas unitarias, diferenciales y mutantes. Explicar por qué la coincidencia de dos algoritmos no certifica cualquier salida por sí sola.'),
('Johana: carga CSV','Explicar origen,destino,costo; cómo se revisan y editan conexiones y cómo case_csv()/export_zip() conservan los datos. Los vértices aislados requieren su listado JSON, porque un CSV de aristas vacío no los representa.'),
('Bryan Salazar: propuesta comercial','Presentar comprador, problema, Básico y Avanzado. Distinguir suscripción, honorarios y costo de conexiones. Mostrar el PDF, su vista previa y el cálculo de tarifa. La oferta requiere revisión de la empresa antes de presentarse.'),
('Jose: hipótesis e IA','Explicar cómo el perfil se convierte en prompt, las tres familias y las propiedades comprobables. Mostrar expected, observed y decision. La IA es la autora de una propuesta pendiente de contraste, no el juez de su propia corrección.'),
('Preguntas rápidas con respuesta','¿La IA decide la mejor red? Los motores calculan y los validadores contrastan. ¿Funciona para cualquier problema? El perfil es genérico, el núcleo actual es conexión mínima. ¿Los datos de GPT son reales? Son sintéticos salvo datos aportados y verificados por la empresa. ¿El PDF completa todos los requisitos legales? Es un insumo que debe adaptarse al pliego. ¿Se ejecuta código de GPT? No. ¿La demo guarda proyectos privados de forma permanente? Los escenarios actuales viven en sesión; la activación empresarial persistente sigue pendiente.'),
('Comprobaciones antes de exponer','Confirmar acceso y saldo de la API; generar un caso pequeño y conservar su exportación; revisar las hipótesis; comprobar que costos y moneda coinciden; preparar y abrir el PDF; verificar el tipo de cambio de referencia. Evitar afirmar ahorros de horas, cumplimiento legal, rentabilidad o aprobación técnica sin evidencia independiente.'),
])]


def build():
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='GuideTitle',fontName='Helvetica-Bold',fontSize=21,leading=25,textColor=colors.HexColor('#006653'),spaceAfter=14))
    styles.add(ParagraphStyle(name='GuideHeading',fontName='Helvetica-Bold',fontSize=11,leading=14,textColor=colors.HexColor('#006653'),spaceBefore=10,spaceAfter=4))
    styles['BodyText'].fontSize=9.2
    styles['BodyText'].leading=12.5
    story=[]
    markdown=['# AudRithm: guía de estudio del nuevo feature','',
              'Versión de estudio: 4 de diciembre de 2026. Flujo IA, evaluación y propuesta de licitación.',
              'Base de código revisada: e4c0bba. Categoría de disponibilidad de IA declarada por el equipo: A.','']
    for i,(title,sections) in enumerate(PAGES):
        if i:story.append(PageBreak())
        story.append(Paragraph(escape(title),styles['GuideTitle']))
        markdown+=['## '+str(i+1)+'. '+title,'']
        if i==0:
            story.append(Paragraph('GUÍA DE ESTUDIO DEL EQUIPO / 04 DIC 2026',styles['BodyText']))
            story.append(Spacer(1,8))
        for heading,body in sections:
            story.append(Paragraph(escape(heading),styles['GuideHeading']))
            story.append(Paragraph(escape(body),styles['BodyText']))
            markdown+=['### '+heading,'',body,'']
    markdown+=['## Fuentes internas y mantenimiento','',
              'agent/scenario_ui.py; agent/scenario.py; agent/openai_client.py; algorithms/business_case.py;',
              'validators/mst.py; commercial/tender_pdf.py; commercial/pricing.py; docs/openai_setup.md;',
              'docs/propuesta_licitacion.md; tests/test_scenario_generation.py; tests/test_openai_client.py;',
              'tests/test_scenario_ui.py; tests/test_tender_pdf.py.', '',
              'Documento elaborado con asistencia de IA. El equipo debe comprobar independientemente las afirmaciones indicadas en la última página. No contiene claves privadas.', '',
              'Regenerar: .\\.venv\\Scripts\\python.exe scripts/build_feature_study_guide.py','']
    (ROOT/'docs/guia_estudio_feature_ia_licitaciones.md').write_text('\n'.join(markdown),encoding='utf-8')
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor('#006653'))
        canvas.line(45,799,550,799)
        canvas.setFont('Helvetica',8)
        canvas.setFillColor(colors.HexColor('#006653'))
        canvas.drawString(45,29,'AudRithm | Guía de estudio | IA, algoritmos y licitaciones')
        canvas.drawRightString(550,29,f'{doc.page} / 6')
    path=ROOT/'output/pdf/AudRithm_Guia_Estudio_IA_y_Licitaciones.pdf'
    SimpleDocTemplate(str(path),pagesize=(595,842),leftMargin=45,rightMargin=45,topMargin=58,bottomMargin=48,
                      title='AudRithm - Guía de estudio IA y licitaciones',author='Equipo 5 - asistencia de IA').build(story,onFirstPage=footer,onLaterPages=footer)
    print(path)


if __name__=='__main__':build()

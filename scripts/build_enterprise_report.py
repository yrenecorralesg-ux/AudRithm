"""Informe de trabajo con evidencia real; no sustituye aprobación del equipo."""
import json
from pathlib import Path
from xml.sax.saxutils import escape
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,Image

ROOT=Path(__file__).resolve().parents[1]


def build():
    report=json.loads((ROOT/'logs/latest_audit.json').read_text(encoding='utf-8'))
    qa=json.loads((ROOT/'logs/qa_enterprise.json').read_text(encoding='utf-8'))
    matrix=pd.read_csv(ROOT/'logs/detection_matrix.csv')
    performance=pd.read_csv(ROOT/'experiments/enterprise_results/summary.csv')
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='AudTitle',fontSize=22,leading=27,textColor=colors.HexColor('#064e3b'),spaceAfter=18))
    styles.add(ParagraphStyle(name='AudBody',fontSize=10,leading=15,spaceAfter=11))
    styles.add(ParagraphStyle(name='AudNote',fontSize=8,leading=11,textColor=colors.HexColor('#596f65'),spaceAfter=10))
    story=[]
    def p(text,style='AudBody'):story.append(Paragraph(escape(str(text)),styles[style]))
    def heading(text):p('AudRithm Enterprise / Equipo 5 / 01-12-2026','AudNote');p(text,'AudTitle')
    def table(data,widths=None):
        t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#064e3b')),('TEXTCOLOR',(0,0),(-1,0),colors.white),
                              ('FONTSIZE',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
                              ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#edf7f0'),colors.white])]))
        story.append(t);story.append(Spacer(1,14))
    heading('1. Integración y alcance')
    p('BORRADOR ASISTIDO POR IA. Pendiente de revisión matemática, contribuciones reales y aprobación del equipo. No es certificación de producto ni informe definitivo.','AudNote')
    p('Una aplicación Streamlit integra Kadane, fuerza bruta, Prim y Kruskal. El núcleo de auditoría profunda son los dos motores de expansión mínima con Union-Find, según la guía corregida de UNEG. Se conservan servicios y pruebas de ambas bitácoras.')
    p('Entrada de redes: grafo no dirigido, sin lazos, con costos finitos no negativos. Salida: bosque mínimo dentro de cada componente. Para n vértices y c componentes se requieren n-c aristas, ausencia de ciclos y conectividad por componente.')
    p('El escenario Ciudad Guayana conserva los datos originales de la Bitácora 2. Se identifica como ejemplo académico ilustrativo: costos no verificados como cotización real. Un mínimo matemático no garantiza capacidad, redundancia, permisos ni continuidad operativa.')
    table([['Evidencia local','Resultado'],['Pruebas Pytest',str(qa['tests'])],['Fallos / errores',f"{qa['failures']} / {qa['errors']}"],['Hipótesis registradas',str(len(report['records']))],['Ciclos',str(len(set(r['cycle'] for r in report['records'])))],['Mediciones',str(len(pd.read_csv(ROOT/'experiments/enterprise_results/raw.csv')))]],[8*cm,8*cm])
    p('Procedencia: AudRithm base f4a21cf; Bitácora 2 bee5cb7c75b9bc2a6d222933893db74f34a48f56. Rama local feature/audrithm-enterprise-integration. Cambios sin publicar; el estado dirty y el hash fuente se conservan en metadatos.','AudNote')
    story.append(PageBreak());heading('2. Arquitectura, correctitud y límites')
    p('Generador programático propone hipótesis identificadas y refutables. El ejecutor usa una lista fija de motores, JSON de entrada, timeout y subprocess Python -I con variables de entorno reducidas. El evaluador verifica fuera del motor. El registro agrega informes JSONL sin borrar ejecuciones previas. El juicio humano no se automatiza.')
    p('Integridad: DFS propio verifica endpoints, pertenencia y peso de aristas, duplicados, ciclos, partición de componentes y cantidad n-c. No se utiliza el Union-Find auditado. Pruebas: seis negativas y casos positivos vacíos, aislados, desconectados y con empates.')
    p('Optimalidad: exige estructura válida, recalcula costo y verifica que ninguna arista externa mejore el camino único del bosque. Es un certificado por propiedad del ciclo equivalente a cortes fundamentales. Además contrasta el costo con NetworkX 3.4.2. La identidad de aristas puede diferir en óptimos con empates. Hay cinco negativas con estructura válida. Tolerancia relativa y absoluta: 1e-12.')
    p('Hypothesis explora grafos de 0 a 8 vértices y costos enteros 0..30; los resultados se contrastan con la referencia independiente. Esto amplía las entradas revisadas y no demuestra correctitud universal. La justificación matemática final debe reconstruirse y defenderse por el equipo.')
    p('Prim usa un heap y aristas seguras de cortes; Kruskal ordena y une componentes. El adaptador de Prim se ejecuta por componente y reserva arreglos para cada una: puede añadir O(cV) en redes desconectadas. La verificación cuesta más que el motor; no se incluye en el tiempo medido del algoritmo.')
    p('Aislamiento declarado: venv y separación de procesos para código local inspeccionado. No es sandbox de seguridad de SO ni bloqueo físico de red. No se aceptan scripts, comandos o código arbitrario del usuario. No hay LLM decidiendo resultados en ejecución.')
    story.append(PageBreak());heading('3. Banco de mutantes y ciclo observado')
    counts=matrix.groupby(['variant','classification']).size().unstack(fill_value=0)
    data=[['Variante','VP','FN*','VN','FP']]
    for variant,row in counts.iterrows():data.append([variant,*[str(int(row.get(c,0))) for c in ('VP','FN','VN','FP')]])
    table(data,[5*cm,2.75*cm,2.75*cm,2.75*cm,2.75*cm])
    p('* Clasificación para detectar variantes sembradas por caso. FN indica supervivencia de un mutante en esa instancia; puede significar que el defecto no se activó, no que una salida incorrecta fue aceptada. VP corresponde a mutante rechazado; VN y FP a originales.','AudNote')
    p('M01: orden descendente. M02: omisión del control de ciclos. M03: terminación prematura de Prim. M04: descartar costos cero. M05: frontera que omite la última arista. M06: exclusión del vecino con índice cero. Son alteraciones de lógica, no salidas fabricadas. Cada variante tiene al menos un caso detector en el banco ejecutado.')
    rejected=next(r for r in report['records'] if r['evaluation']['decision']=='Rechazado')
    p('Ejemplo registrado: '+rejected['hypothesis']['claim']+'. Decisión observada: '+rejected['evaluation']['decision']+'. Se conserva entrada, salida y certificado en logs/refuted_generator_claim.json.')
    p('Corregir significa sustituir la variante rechazada por un motor revisado y reejecutarlo. El mismo proceso se repite en dos ciclos; parada declarada por presupuesto fijo de cinco casos y ocho variantes. No se afirma aprendizaje autónomo ni convergencia universal.')
    p('El caso refutado procede realmente del generador programático frente a un mutante sembrado. No se presenta como un error espontáneo de IA. La revisión humana continúa pendiente.')
    story.append(PageBreak());heading('4. Rendimiento preliminar reproducible')
    p('Familias: aleatoria, cadena estructurada y densa adversa con empates. Tamaños 8,16,32,64,128; cinco repeticiones y entradas idénticas por par. Semilla base 20261201 con derivación por caso; orden alternado y calentamiento. perf_counter_ns cronometra solo el motor, no generación, validación, escritura o interfaz.')
    paired=performance.pivot(index=['family','vertices'],columns='algorithm',values='median_ns')
    data=[['Familia','V','Prim (ms)','Kruskal (ms)']]
    for (family,n),row in paired.iterrows():data.append([family,str(n),f"{row['Prim']/1e6:.4f}",f"{row['Kruskal']/1e6:.4f}"])
    table(data,[5*cm,2*cm,4.75*cm,4.75*cm])
    story.append(Image(str(ROOT/'experiments/enterprise_results/performance.png'),width=17*cm,height=4.8*cm))
    p('Bandas: Q1-Q3. summary.csv conserva desviación, mínimo y máximo. Una medición o un rango finito no demuestra una cota asintótica ni superioridad universal. Interpretación crítica y conclusión final: pendientes del equipo.','AudNote')
    story.append(PageBreak());heading('5. Reproducción, IA y pendientes')
    p('Comando único desde clon limpio: Windows, powershell -File run_all.ps1; Linux/macOS, sh run_all.sh. Crean venv e instalan dependencias antes de ejecutar run_enterprise.py. Con entorno instalado: python run_enterprise.py. Interfaz: python -m streamlit run app.py. La instalación inicial necesita red para paquetes; la auditoría no usa API externa.')
    p('Artefactos: logs/tests.xml y qa_enterprise.json; latest_audit.json y audit.jsonl; detection_matrix.csv; refuted_generator_claim.json; app_enterprise.json; experiments/enterprise_results/{raw.csv,summary.csv,metadata.json,performance.png}. Fecha de evidencia: '+report['environment']['date'])
    p('Entorno: Python '+report['environment']['python'].split()[0]+'; '+report['environment']['os']+'; CPU '+report['environment']['cpu']+'. Dependencias versionadas en metadata y requirements.txt. Las pruebas de interfaz automatizadas cubren ocho módulos, ejemplo de secuencias, comparación de redes y rechazo de un mutante.')
    p('Se recuperó el navegador integrado al recrear vacía su antigua carpeta de trabajo. Se revisó el dashboard local y se ejecutó la demo: Prim aceptado con costo 3, M01 rechazado con costo 6 y corrección por Kruskal aceptada con costo 3. El servidor respondió HTTP 200. AppTest cubrió los ocho módulos; no se desplegó esta rama.')
    p('Uso de IA: asistencia en implementación, pruebas y documentación, semáforo Ámbar, a revisar por el equipo. Generador en ejecución programático. Disponibilidad A-D debe confirmarse con docente: la guía recibida exige la categoría pero no define equivalencias. Registro y solicitud conservados en logs/.')
    p('Pendientes para entrega final: revisión de demostración y certificados, juicio crítico y aportes reales, aprobación del equipo, clasificación A-D, video de respaldo, defensa individual y versión PDF final aprobada. El contenido de cinco diapositivas está preparado. Commit/tag v0.1-parte1, v1.0-final, push, merge y despliegue requieren autorización: no se han efectuado.')
    p('Referencia académica: UNEG, Proyecto Integrador: Agente de Auditoría Algorítmica, guía corregida suministrada por el usuario, siete páginas. Hash del documento en logs/input_manifest.json. No se añadieron referencias bibliográficas no verificadas.','AudNote')
    def footer(c,d):
        c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#596f65'))
        c.drawString(2*cm,1.1*cm,'AudRithm / Borrador asistido por IA / Revisión humana pendiente')
        c.drawRightString(19*cm,1.1*cm,str(d.page))
    SimpleDocTemplate(str(ROOT/'report/Informe_integracion_borrador.pdf'),pagesize=(21*cm,29.7*cm),leftMargin=2*cm,rightMargin=2*cm,
                      topMargin=1.7*cm,bottomMargin=2*cm,title='AudRithm Enterprise: integración y evidencia (borrador)').build(story,onFirstPage=footer,onLaterPages=footer)

if __name__=='__main__':build()

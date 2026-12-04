"""Propuesta técnica comercial desde evidencia validada, sin llamadas a IA."""
from datetime import datetime, timezone
from html import escape
import hashlib
import io
import json
import math

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from commercial.pricing import professional_rate, REFERENCE_VES_PER_USD
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from matplotlib.figure import Figure
import networkx as nx
from algorithms.graphs import build_graph, prim_forest, serialize_graph
from algorithms.business_case import budget_comparison, initial_proposal

GREEN = '#006653'
MINT = '#E5F5EF'
GOLD = '#D9AE52'


def check(report, graph, names, offer):
    g = build_graph(graph['n'], graph['edges'])
    if len(names) != g.n_vertices:
        raise ValueError('Los nombres no corresponden a la red evaluada.')
    fingerprint = hashlib.sha256(json.dumps(serialize_graph(g), sort_keys=True).encode()).hexdigest()
    if fingerprint != report['environment']['input_sha256']:
        raise ValueError('La red cambió. Vuelve a comparar antes de generar la propuesta.')
    fresh = budget_comparison(g, initial_proposal(g), prim_forest(g))
    for field in ('initial_cost', 'optimized_cost', 'reduction'):
        if not math.isclose(fresh[field], report['budget'][field], rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError('Los costos del informe no coinciden con la red validada.')
    for field in ('bidder', 'client', 'reference', 'project', 'currency', 'scope'):
        if not isinstance(offer.get(field), str) or not offer[field].strip() or len(offer[field]) > 1800:
            raise ValueError('Completa los datos comerciales de la propuesta.')
    for field in ('analysis_hours', 'validation_hours', 'documentation_hours', 'rate'):
        value = offer[field]
        if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value) or not 0 <= value <= 1_000_000:
            raise ValueError('Horas o tarifa fuera de límites.')
    return g, fresh


def chart_image(fig, width=465, height=225):
    stream = io.BytesIO()
    fig.savefig(stream, format='png', dpi=150, bbox_inches='tight', facecolor='white')
    stream.seek(0)
    return Image(stream, width=width, height=height, kind='proportional')


def build_tender_pdf(report, graph, names, offer):
    g, budget = check(report, graph, names, offer)
    output = io.BytesIO()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Brand', fontSize=28, leading=33, textColor=colors.HexColor(GREEN), spaceAfter=16))
    styles.add(ParagraphStyle(name='Section', fontSize=17, leading=21, textColor=colors.HexColor(GREEN), spaceAfter=12))
    styles['BodyText'].fontSize = 9
    styles['BodyText'].leading = 13
    def p(text, style='BodyText'):
        return Paragraph(escape(str(text)).replace('\n', '<br/>'), styles[style])
    def table(rows, widths):
        t = Table([[p(c) for c in row] for row in rows], colWidths=widths, repeatRows=1, hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(MINT)),
            ('VALIGN',(0,0),(-1,-1),'TOP'), ('BOTTOMPADDING',(0,0),(-1,-1),8),
            ('TOPPADDING',(0,0),(-1,-1),8), ('LINEBELOW',(0,0),(-1,0),1,colors.HexColor(GREEN)),
            ('LINEBELOW',(0,1),(-1,-1),.25,colors.HexColor('#DDE6E1'))]))
        return t
    money = lambda x: f'{x:,.2f}'
    unit = report.get('cost_unit', 'unidades de costo estimado')
    total_hours = sum(offer[k] for k in ('analysis_hours','validation_hours','documentation_hours'))
    fee = total_hours * offer['rate']
    issued = datetime.now(timezone.utc).strftime('%d/%m/%Y %H:%M UTC')
    provenance = report.get('scenario_provenance', {})
    profile = provenance.get('profile', {})
    story = [p('AudRithm', 'Brand'), p('PROPUESTA TÉCNICA Y ECONÓMICA', 'Section'),
             p('Evaluación de alternativas para licitación'), Spacer(1,20),
             table([['Identificación','Detalle'], ['Proyecto', offer['project']],
                    ['Oferente',offer['bidder']], ['Cliente / entidad contratante',offer['client']],
                    ['Referencia del proceso',offer['reference']], ['Fecha de emisión',issued]], [160,325]),
             Spacer(1,18), p('Resumen ejecutivo','Section'),
             p(f'Se evaluaron {g.n_vertices} instalaciones y {len(graph["edges"])} conexiones candidatas. '
               f'La alternativa recomendada presenta un costo modelado de {money(budget["optimized_cost"])} {unit}, '
               f'frente a {money(budget["initial_cost"])} de la referencia inicial. '
               f'La reducción potencial es {money(budget["reduction"])} {unit}.'), Spacer(1,10),
             p('Alcance de la propuesta','Section'), p(offer['scope']), Spacer(1,10),
             p('Documento de apoyo a la oferta, pendiente de aprobación técnica y comercial. '
               'La referencia inicial usa cobertura BFS por orden de registro; no constituye una cotización competidora. '
               'La reducción es estimada con los costos ingresados, no un ahorro realizado.'),
             PageBreak(), p('01 / Alternativa de conexión recomendada','Section')]
    h = nx.Graph()
    h.add_nodes_from(range(g.n_vertices))
    h.add_weighted_edges_from(graph['edges'])
    pos = nx.spring_layout(h, seed=20261201)
    chosen = prim_forest(g).aristas_mst
    fig = Figure(figsize=(8,4))
    ax = fig.subplots()
    nx.draw_networkx_nodes(h,pos,ax=ax,node_color=MINT,edgecolors=GREEN,node_size=430)
    nx.draw_networkx_edges(h,pos,ax=ax,edge_color='#CCD9D3',width=1)
    nx.draw_networkx_edges(h,pos,ax=ax,edgelist=[(u,v) for u,v,w in chosen],edge_color=GREEN,width=3)
    # Identificadores cortos mantienen legibilidad; correspondencia completa en tabla.
    nx.draw_networkx_labels(h,pos,ax=ax,labels={i:str(i+1) for i in h},font_size=9)
    ax.set_title('Verde: conexiones seleccionadas | Gris: alternativas evaluadas',fontsize=10)
    ax.axis('off')
    story += [chart_image(fig), Spacer(1,10),
              p(f'Componentes independientes: {budget["components"]}. '
                + ('La red tiene cobertura conectada.' if budget['components']==1 else
                   'La entrada no permite conectar todas las instalaciones: se obtiene un bosque por componentes. Se requieren enlaces adicionales y reevaluación.')),
              Spacer(1,10), table([['Nodo','Instalación / sede']]+[[i+1,name] for i,name in enumerate(names)], [55,430]),
              Spacer(1,12), table([['Origen','Destino','Costo ('+unit+')']]+
                [[names[u],names[v],money(w)] for u,v,w in chosen] or [['Sin enlaces','','']], [170,170,145]),
              PageBreak(), p('02 / Comparación económica y evidencia','Section')]
    fig = Figure(figsize=(8,3.4))
    ax = fig.subplots()
    vals = [budget['initial_cost'],budget['optimized_cost']]
    ax.barh(['Referencia inicial','Alternativa optimizada'],vals,color=[GOLD,GREEN])
    for i,v in enumerate(vals): ax.text(v,i,'  '+money(v),va='center',fontsize=10)
    ax.set_xlim(0,max(max(vals)*1.35,1))
    ax.set_xlabel(unit)
    ax.spines[['top','right']].set_visible(False)
    story += [chart_image(fig, height=195), Spacer(1,12),
              table([['Indicador','Resultado'],['Reducción potencial',money(budget['reduction'])+' '+unit],
                     ['Reducción porcentual', f'{budget["reduction_pct"]:.2f} %' if budget['reduction_pct'] is not None else 'No aplica: base cero'],
                     ['Prim y Kruskal','Mismo costo óptimo validado para esta entrada']], [200,285]), Spacer(1,16),
              p('Rendimiento observado','Section'),
              table([['Motor','Mediana por llamada (microsegundos)']]+[[name,f'{value/1000:.3f}']
                    for name,value in report['timing']['median_ns'].items()], [200,285]), Spacer(1,10),
              p(f'Medición: {report["environment"]["repetitions"]} repeticiones, lotes de '
                f'{report["environment"]["batch"]} llamadas. Los tiempos corresponden a este entorno; '
                'no demuestran superioridad universal ni se convierten en ahorro de horas de trabajo.'),
              PageBreak(), p('03 / Plan de trabajo y honorarios','Section'),
              p('Estimación editable declarada por el oferente. No corresponde a horas registradas ni a una predicción de la IA.'),
              Spacer(1,12), table([['Actividad','Horas estimadas'],['Análisis y preparación',offer['analysis_hours']],
                    ['Validación y revisión técnica',offer['validation_hours']],['Documentación de la oferta',offer['documentation_hours']],
                    ['Total de esfuerzo',total_hours]], [340,145]), Spacer(1,12),
              table([['Concepto','Estimación'],['Tarifa por hora',money(offer['rate'])+' '+offer['currency']],
                     ['Honorarios estimados',money(fee)+' '+offer['currency']],
                     ['Base de cálculo',f'{total_hours:g} horas x {money(offer["rate"])}']], [240,245]), Spacer(1,12),
              p(f'Referencia comercial: US$5 por hora. Tasa usada: Bs {offer.get("exchange_ves_per_usd", REFERENCE_VES_PER_USD):g}/USD, declarada por el oferente. La tarifa final es la indicada en la tabla. Suscripción del software no incluida en estos honorarios.'),
              p('Los honorarios se presentan separados del presupuesto de conexiones. No se suman importes con unidades distintas. '
                'Impuestos, materiales, implementación física, permisos y servicios externos no incluidos; deben cotizarse según el pliego.'),
              Spacer(1,16), p('Entregables y revisión','Section'),
              p('Red recomendada y conexiones; comparación económica; evidencia algorítmica; plan de esfuerzo y propuesta documental. '
                'El oferente debe adaptar esta propuesta al pliego, fechas, documentos legales, garantías y condiciones del mercado correspondiente. '
                'No contiene firmas, certificaciones ni adjudicación automática.'), Spacer(1,12),
              p('Trazabilidad y límites','Section'),
              p('Origen del escenario: '+provenance.get('provider','Datos ingresados / caso precargado')+'. '
                +provenance.get('data_origin','Origen y costos sujetos a confirmación del oferente')+'.'),
              p('Problemática: '+profile.get('problem',offer['scope'])),
              p('Supuestos: costos no negativos, red no dirigida y objetivo de cobertura al menor costo. '
                'No calcula rutas mínimas, capacidad, redundancia ni factibilidad de ingeniería. '
                'El costo óptimo se verifica algorítmicamente; la pertinencia empresarial requiere revisión humana.'),
              p('Huella de la entrada: '+report['environment']['input_sha256']), Spacer(1,14),
              p('Responsable técnico: ____________________    Aprobación comercial: ____________________')]
    def page(canvas, doc):
        canvas.setStrokeColor(colors.HexColor(GREEN))
        canvas.line(40,800,555,800)
        canvas.setFont('Helvetica',8)
        canvas.setFillColor(colors.HexColor(GREEN))
        canvas.drawString(40,27,'AudRithm | Propuesta para revisión | '+issued)
        canvas.drawRightString(555,27,str(doc.page))
    SimpleDocTemplate(output,pagesize=(595,842),leftMargin=55,rightMargin=55,topMargin=58,bottomMargin=50,
                      title='AudRithm - Propuesta técnica y económica',author=offer['bidder']).build(story,onFirstPage=page,onLaterPages=page)
    return output.getvalue()


def tender_download(report, graph, names, company):
    import streamlit as st
    st.subheader('Preparar propuesta para licitación')
    st.caption('Función del plan Avanzado disponible para explorar en esta demo.')
    st.write('Personaliza el destinatario, el alcance y el esfuerzo profesional para descargar un informe de la evaluación actual.')
    with st.expander('Datos de la propuesta y estimación de horas', expanded=True):
        bidder=st.text_input('Empresa oferente',value=company,max_chars=160)
        client=st.text_input('Cliente o entidad contratante',max_chars=160)
        reference=st.text_input('Referencia de la licitación',max_chars=120)
        project=st.text_input('Nombre del proyecto a licitar',value='Propuesta de conexión de instalaciones',max_chars=160)
        scope=st.text_area('Alcance de la oferta',value='Evaluar alternativas de conexión de costo mínimo y documentar la solución recomendada.',max_chars=1800)
        a,b,c=st.columns(3)
        analysis=a.number_input('Horas de análisis estimadas',0.0,1000000.0,8.0)
        validation=b.number_input('Horas de validación estimadas',0.0,1000000.0,6.0)
        documentation=c.number_input('Horas de documentación estimadas',0.0,1000000.0,4.0)
        currency=st.selectbox('Moneda de honorarios',['VES','USD','COP'])
        exchange=st.number_input('Tasa de referencia Bs por USD',1.0,1000000.0,REFERENCE_VES_PER_USD)
        st.caption('Referencia comercial: US$5 por hora. La tasa es un supuesto editable, no una cotización en tiempo real.')
        rate=st.number_input('Tarifa por hora estimada',0.0,1000000.0,professional_rate(currency,exchange),key='tender_rate_'+currency+'_'+str(exchange))
        st.caption(f'Esfuerzo estimado: {analysis+validation+documentation:g} horas. Honorarios: {(analysis+validation+documentation)*rate:,.2f} {currency}. Sin impuestos ni implementación física.')
        offer=dict(bidder=bidder,client=client,reference=reference,project=project,scope=scope,
                   analysis_hours=analysis,validation_hours=validation,documentation_hours=documentation,currency=currency,rate=rate,exchange_ves_per_usd=exchange)
        signature=hashlib.sha256(json.dumps([report,graph,names,offer],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        if st.button('Preparar informe PDF de licitación',type='primary'):
            try:
                with st.spinner('Componiendo propuesta, gráficos y evidencia…'):
                    data=build_tender_pdf(report,graph,names,offer)
                st.session_state.tender_pdf=(signature,data)
            except (ValueError,KeyError,TypeError) as exc:st.error(str(exc))
        ready=st.session_state.get('tender_pdf')
        if ready and ready[0]==signature:
            st.download_button('Descargar propuesta de licitación PDF',ready[1],'AudRithm_Propuesta_Licitacion.pdf','application/pdf')
            st.markdown('#### Vista previa de la propuesta')
            st.pdf(ready[1], height=760, key='tender_preview_'+signature,
                   alt='Propuesta técnica y económica para licitación')

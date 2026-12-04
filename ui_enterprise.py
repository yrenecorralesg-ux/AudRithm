"""Presentación empresarial: las decisiones provienen de servicios verificables."""
import io
import json
from pathlib import Path
import time
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st
from algorithms.graphs import build_graph, components, prim_forest, kruskal, serialize_result, serialize_graph
from validators.mst import integrity, optimality, original
from agent.orchestrator import audit, detection_rows

ROOT=Path(__file__).resolve().parent


def latest_audit():
    if 'enterprise_audit' in st.session_state:return st.session_state.enterprise_audit
    path=ROOT/'logs/latest_audit.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else None


def downloads(report):
    st.download_button('Descargar evidencia JSON',json.dumps(report,ensure_ascii=False,indent=2),'auditoria.json','application/json')
    rows=detection_rows(report)
    st.download_button('Descargar matriz CSV',pd.DataFrame(rows).to_csv(index=False),'detection_matrix.csv','text/csv')


def dashboard():
    st.image(str(ROOT/'assets/audrithm-auditoria-empresarial.png'),width='stretch')
    st.title('Algorithm Intelligence & Decision Assurance')
    st.write('Decisiones inteligentes. Resultados verificables.')
    st.caption('Para equipos de ingeniería: compare alternativas, detecte errores y documente cada decisión.')
    st.button('Explorar empresa y planes', on_click=lambda: st.session_state.update(enterprise_navigation='Empresa y planes'))
    st.button('Configurar mi empresa con IA',on_click=lambda:st.session_state.update(enterprise_navigation='Configurar escenario con IA'))
    st.iframe(ROOT/'assets/agent_workflow.html',height='content',alt='Diagrama animado del agente de auditoría')
    report=latest_audit();network=st.session_state.get('network_analysis')
    cols=st.columns(4)
    cols[0].metric('Algoritmos disponibles',4)
    cols[1].metric('Hipótesis verificadas',len(report['records']) if report else 'Sin ejecuciones')
    cols[2].metric('Hallazgos rechazados',sum(r['evaluation']['decision']=='Rechazado' for r in report['records']) if report else 'Sin datos')
    cols[3].metric('Costo de la red analizada',next(iter(network.values()))['result']['cost'] if network else 'Sin análisis')
    if report:st.caption(f"Evidencia: {report['environment']['date']} · ejecución {report['run_id'][:10]} · revisión humana pendiente")
    st.subheader('De los datos a una decisión defendible')
    for col,(title,description,dest) in zip(st.columns(3),[
        ('Inteligencia financiera','Identifique períodos de mayor beneficio observado. No predice el futuro.','Inteligencia financiera'),
        ('Infraestructura y redes','Compare el costo mínimo de conectar componentes bajo restricciones explícitas.','Optimización de redes'),
        ('Auditoría independiente','Ponga a prueba una solución y examine certificados y contraejemplos.','Auditoría algorítmica')]):
        with col,st.container(border=True):
            st.subheader(title);st.write(description)
            st.button('Explorar',key=dest,on_click=lambda d=dest:st.session_state.update(enterprise_navigation=d))
    st.info('Prototipo empresarial académico. Optimalidad matemática, factibilidad operativa y conveniencia empresarial se evalúan por separado. No es un producto certificado.')


def read_network(frame, n=None):
    if len(frame)>10000:raise ValueError('Máximo 10000 aristas')
    if not {'origen','destino','costo'}.issubset(frame.columns):raise ValueError('El CSV debe contener origen,destino,costo')
    if frame[['origen','destino','costo']].isna().any().any():raise ValueError('No se admiten valores vacíos')
    labels=list(dict.fromkeys(frame.origen.astype(str).tolist()+frame.destino.astype(str).tolist()))
    if len(labels)>300:raise ValueError('Máximo 300 nodos')
    mapping={name:i for i,name in enumerate(labels)}
    g=build_graph(max(len(labels),int(n or 0)),[(mapping[str(row.origen)],mapping[str(row.destino)],float(row.costo)) for row in frame.itertuples()])
    labels += [f'Aislado {i}' for i in range(len(labels),g.n_vertices)]
    return g,labels


def network_page():
    st.title('Optimización de infraestructura y redes')
    st.write('Entrada: ubicaciones, conexiones candidatas y costos. Salida: bosque de costo mínimo por componente; no calcula rutas más cortas.')
    active=st.session_state.get('scenario_active')
    sources=['Demostración Ciudad Guayana','Editar conexiones','Cargar CSV']+(['Escenario configurado'] if active else [])
    source=st.radio('Fuente',sources,horizontal=True,key='network_source')
    default=pd.read_csv(ROOT/'data/red_municipal.csv')
    configured=source=='Escenario configurado'
    unit=active['metadata']['profile']['cost_unit'] if configured else 'miles USD'
    if configured:
        from agent.scenario import graph_for
        case=next(c for c in active['bundle']['cases'] if c['id']==active['case_id'])
        default=pd.DataFrame(case['edges'],columns=['origen','destino','costo'])
        st.text(active['metadata']['profile']['company']+' / '+case['title'])
        st.caption('Datos sintéticos de prueba · origen: '+active['metadata']['provider']+' · unidad: '+unit)
        st.download_button('Descargar CSV activo',active['csv'],case['id']+'.csv','text/csv')
    else:
        st.caption('Escenario de planificación Ciudad Guayana · costos estimados de conexiones, expresados en miles de USD. Requieren cotización y validación técnica antes de ejecutar una obra. La oferta del software en VES es independiente de este presupuesto.')
    n=None
    if source=='Editar conexiones':
        default=st.data_editor(default,num_rows='dynamic',key='graph_editor',width='stretch')
        n=st.number_input('Cantidad total de nodos (incluye aislados)',min_value=0,max_value=300,value=12)
    elif source=='Cargar CSV':
        file=st.file_uploader('CSV: origen,destino,costo',type='csv')
        if file is None:return
        if file.size>2_000_000:st.error('Máximo 2 MB');return
        try:default=pd.read_csv(file)
        except (ValueError,UnicodeError) as exc:st.error(str(exc));return
        n=st.number_input('Total de nodos; 0 para inferir',0,300,0)
    try:
        if configured:g,names=graph_for(case),case['vertices']
        else:g,names=read_network(default,n)
    except (ValueError,TypeError,KeyError) as exc:st.error(str(exc));return
    st.dataframe(default,hide_index=True,width='stretch')
    selected=st.selectbox('Motor',['Ambos','Prim','Kruskal'])
    if st.button('Comparar alternativas',type='primary'):
        from algorithms.business_case import executive_analysis
        with st.spinner('Validando propuestas y midiendo ambos motores con repeticiones…'):
            st.session_state.network_executive=executive_analysis(g)
            st.session_state.network_executive['cost_unit']=unit
            if configured:st.session_state.network_executive['scenario_provenance']=active['metadata']
        results={}
        for name,fn in [('Prim',prim_forest),('Kruskal',kruskal)]:
            if selected not in ('Ambos',name):continue
            started=time.perf_counter_ns();r=fn(g);elapsed=time.perf_counter_ns()-started
            results[name]=dict(result=serialize_result(r),elapsed_ns=elapsed,integrity=integrity(g,r),optimality=optimality(g,r))
        st.session_state.network_analysis=results
        st.session_state.network_input=serialize_graph(g)
    results=st.session_state.get('network_analysis')
    if results:
        if st.session_state.get('network_input')!=serialize_graph(g):st.warning('La entrada cambió. Reejecute para actualizar los resultados.');return
        if 'network_executive' in st.session_state:
            executive_result(st.session_state.network_executive,names,unit)
        h=original(g);pos=nx.spring_layout(h,seed=20261201)
        for name,data in results.items():
            st.subheader(name)
            r=data['result'];cols=st.columns(3)
            cols[0].metric('Costo seleccionado',r['cost']);cols[1].metric('Componentes',len(components(g)));cols[2].metric('Tiempo observado (ms)',f"{data['elapsed_ns']/1e6:.4f}")
            chosen={(min(u,v),max(u,v)) for u,v,w in r['edges']}
            st.dataframe(pd.DataFrame([dict(origen=names[u],destino=names[v],costo=w,estado='Seleccionada' if (min(u,v),max(u,v)) in chosen else 'Descartada') for w,u,v in g.aristas()]),hide_index=True)
            fig,axes=plt.subplots(1,2,figsize=(12,4))
            for ax,title in zip(axes,['Red original','Bosque seleccionado']):
                nx.draw_networkx_nodes(h,pos,ax=ax,node_color='#a7f3d0',node_size=350)
                nx.draw_networkx_labels(h,pos,ax=ax,font_size=8)
                nx.draw_networkx_edges(h,pos,ax=ax,edge_color='#b4c8c0',alpha=.5)
                if title.startswith('Bosque'):nx.draw_networkx_edges(h,pos,ax=ax,edgelist=list(chosen),edge_color='#059669',width=3)
                ax.set_title(title);ax.axis('off')
            st.pyplot(fig);plt.close(fig)
            st.json(dict(integrity=data['integrity'],optimality=data['optimality']))
        st.download_button('Descargar comparación',json.dumps(results,ensure_ascii=False,indent=2),'network_analysis.json','application/json')
        if 'network_executive' in st.session_state:
            from commercial.tender_pdf import tender_download
            tender_download(st.session_state.network_executive, st.session_state.network_input, names,
                            st.session_state.get('demo_company', 'Empresa oferente'))
    st.warning('Un bosque no conecta componentes sin aristas entre ellos. Minimizar costo no garantiza redundancia, capacidad eléctrica, permisos, continuidad ni tolerancia a fallos. Se requiere evaluación profesional.')


def executive_result(report,names,unit='miles USD'):
    st.subheader('Resultado ejecutivo · evaluación de alternativas')
    budget=report['budget']; timing=report['timing']
    st.write('Objetivo: mantener la cobertura de las instalaciones y reducir el presupuesto de conexiones, con resultados verificados.')
    cols=st.columns(4)
    cols[0].metric('Presupuesto inicial ('+unit+')',f"{budget['initial_cost']:,.2f}")
    cols[1].metric('Presupuesto optimizado ('+unit+')',f"{budget['optimized_cost']:,.2f}")
    cols[2].metric('Reducción estimada ('+unit+')',f"{budget['reduction']:,.2f}")
    cols[3].metric('Reducción del presupuesto',f"{budget['reduction_pct']:.2f} %" if budget['reduction_pct'] is not None else 'No aplica: base cero')
    st.caption('Propuesta inicial: cobertura por orden de registro (BFS), sin seleccionar por costo. Ambas propuestas cubren los mismos componentes. No se compara contra construir todas las conexiones.')
    st.bar_chart(pd.DataFrame({'Alternativa':['Inicial','Optimizada'],'Costo estimado ('+unit+')':[budget['initial_cost'],budget['optimized_cost']]}).set_index('Alternativa'))
    if budget['reduction']>0:
        st.success(f"Se identifica una reducción potencial de {budget['reduction']:g} {unit} en el presupuesto de conexiones. Prim y Kruskal coinciden en el costo mínimo de {budget['optimized_cost']:g} {unit}.")
    else:
        st.info('La propuesta inicial ya tiene costo mínimo; no se identifica reducción adicional en esta entrada.')
    st.subheader('Eficiencia computacional · misma entrada y mismo costo óptimo')
    st.dataframe(pd.DataFrame([{'Algoritmo':name,'Mediana por llamada (µs)':value/1000,'Q1 (µs)':timing['iqr_ns'][name][0]/1000,'Q3 (µs)':timing['iqr_ns'][name][1]/1000} for name,value in timing['median_ns'].items()]),hide_index=True,width='stretch')
    if timing['faster_observed']:
        st.write(f"En esta medición, {timing['faster_observed']} presentó la menor mediana: {timing['time_reduction_pct']:.1f} % menos tiempo que el otro motor ({timing['speedup']:.2f}× de relación de tiempos). Ambos conservan el mismo costo óptimo.")
    else:st.write('Las medianas medidas son iguales; no hay diferencia de tiempo observable.')
    if timing['iqr_overlap']:st.caption('Los intervalos intercuartílicos se superponen; la diferencia observada no permite afirmar una ventaja concluyente.')
    st.caption('Siete repeticiones de diez llamadas por motor; orden alternado y calentamiento previo. Preparación y validadores fuera del cronometraje. En grafos pequeños los tiempos son sensibles al ruido del entorno. No se infiere ahorro de dinero de la diferencia en microsegundos.')
    if budget['components']>1:st.warning(f"La entrada contiene {budget['components']} componentes: el resultado optimiza cada componente, pero no conecta la red completa.")
    with st.expander('Conexiones y evidencia del presupuesto inicial'):
        st.dataframe(pd.DataFrame([{'Origen':names[u],'Destino':names[v],'Costo estimado ('+unit+')':w} for u,v,w in budget['baseline']['edges']]),hide_index=True)
        st.json(report['environment'])
    st.info('Conclusión: la reducción de presupuesto corresponde al modelo de costos y conexiones ingresado; los tiempos son evidencia empírica de esta ejecución. El criterio de optimalidad se respalda en los validadores y su justificación matemática. La aprobación de ingeniería queda pendiente.')
    st.download_button('Descargar resultado ejecutivo',json.dumps(report,ensure_ascii=False,indent=2),'resultado_ejecutivo.json','application/json')
    st.download_button('Descargar mediciones de esta comparación',pd.DataFrame(report['measurements']).to_csv(index=False),'comparacion_tiempos.csv','text/csv')


def audit_page():
    st.title('Agente de auditoría algorítmica')
    st.write('Proponer → Ejecutar → Verificar → Corregir. Banco con generador programático y validadores deterministas. La configuración opcional con Gemini aporta casos e hipótesis que se verifican por separado.')
    active=st.session_state.get('scenario_active')
    scopes=['Demo rápida: correcto y mutante','Banco completo: seis mutantes']+(['Casos del escenario configurado'] if active else [])
    mode=st.radio('Alcance',scopes,horizontal=True)
    st.caption('La demo rápida usa un triángulo con costos 1, 2 y 4; óptimo 3. El escenario configurado usa los datos confirmados por el usuario. Los mutantes son errores de lógica sembrados.')
    if st.button('Ejecutar auditoría',type='primary'):
        from agent.orchestrator import cases
        generated=mode=='Casos del escenario configurado'
        graphs={'triangulo':cases()['triangulo']} if mode.startswith('Demo') else None
        if generated:
            from agent.scenario import graph_for,verify_hypotheses
            graphs={c['id']:graph_for(c) for c in active['bundle']['cases']}
        bar=st.progress(0.0)
        with st.spinner('Ejecutando hipótesis en subprocesos revisados…'):
            report=audit(variants=['Prim','M01'] if mode.startswith('Demo') else None,
                         graphs=graphs,
                         cycles=2,progress=bar.progress)
        if generated:
            report['scenario_provenance']=active['metadata']
            report['generated_hypotheses']=verify_hypotheses(active['bundle'])
            report['ai_availability']='Propuestas del configurador: '+active['metadata']['provider']+'. Hipótesis estructuradas verificadas por separado; generador del banco de mutantes programático.'
        st.session_state.enterprise_audit=report
    report=latest_audit()
    if not report:st.info('Sin evidencia todavía. Ejecute una auditoría.');return
    st.dataframe(pd.DataFrame(detection_rows(report)),hide_index=True,width='stretch')
    if 'generated_hypotheses' in report:
        with st.expander('Verificación de las hipótesis del escenario'):
            st.json(report['generated_hypotheses'])
    with st.expander('Hipótesis, resultados, certificados y correcciones',expanded=True):
        index=st.selectbox('Registro',range(len(report['records'])),format_func=lambda i:report['records'][i]['hypothesis']['id'])
        st.json(report['records'][index])
    st.caption(report['stop'])
    st.caption('VP/FN se refieren a detección de la variante sembrada por caso: un mutante puede sobrevivir si la entrada no activa su defecto. VN/FP corresponden a originales. Una aceptación se limita a la instancia.')
    downloads(report)
    st.selectbox('Juicio humano',['Pendiente de revisión','Revisado: acepto el alcance de la evidencia','Revisado: solicito más evidencia'],key='human_judgment')
    justification=st.text_area('Justificación humana (no se completa automáticamente)')
    st.download_button('Descargar revisión humana',json.dumps(dict(run_id=report['run_id'],judgment=st.session_state.human_judgment,justification=justification),ensure_ascii=False),'human_review.json','application/json')
    st.warning('La venv y los subprocesos reducen interferencias; no son un sandbox de seguridad del sistema operativo. No se ejecuta código ingresado ni generado por el usuario. La decisión académica final corresponde al equipo.')


def performance_page():
    st.title('Laboratorio de rendimiento')
    domain=st.radio('Dominio',['Redes','Secuencias'],horizontal=True)
    if domain=='Secuencias':
        from legacy_views import render
        render(st.selectbox('Vista',['Experimentos','Resultados']));return
    from experiments.enterprise import benchmark,aggregate
    st.write('Familias aleatoria, cadena estructurada y densa adversa con empates. Cinco tamaños duplicados, cinco repeticiones y orden alternado. La banda intercuartílica y la desviación describen dispersión.')
    if st.button('Medir Prim y Kruskal',type='primary'):
        try:
            with st.spinner('Midiendo llamadas; validación fuera del cronometraje…'):rows,meta=benchmark()
            st.session_state.graph_performance=(rows,meta)
        except (ValueError,TimeoutError,AssertionError) as exc:st.error(str(exc))
    data=st.session_state.get('graph_performance')
    directory=ROOT/'experiments/enterprise_results'
    if data:frame=pd.DataFrame(data[0]);meta=data[1]
    elif (directory/'raw.csv').exists():frame=pd.read_csv(directory/'raw.csv');meta=json.loads((directory/'metadata.json').read_text())
    else:st.info('Sin mediciones de redes. Ejecuta el comando único o usa el botón.');return
    st.dataframe(aggregate(frame),hide_index=True,width='stretch')
    family=st.selectbox('Familia',['aleatoria','estructurada','adversa'])
    table=aggregate(frame);part=table[table.family==family]
    st.line_chart(part.pivot(index='vertices',columns='algorithm',values='median_ns'))
    st.caption('Eje vertical en nanosegundos. Prim usa heap; Kruskal ordena aristas. La densidad E y V influyen; medir no demuestra una cota.')
    st.download_button('Descargar tiempos crudos',frame.to_csv(index=False),'mst_raw.csv','text/csv')
    st.download_button('Descargar entorno y configuración',json.dumps(meta,ensure_ascii=False,indent=2),'mst_metadata.json','application/json')


def reports_page():
    st.title('Reportes y certificados')
    packet=ROOT/'output/pdf/AudRithm_Expediente_Defensa.pdf'
    if packet.exists():
        st.download_button('Descargar expediente de defensa (8 páginas)',packet.read_bytes(),packet.name,'application/pdf')
    with st.expander('Matriz de cumplimiento para la defensa final'):
        st.markdown((ROOT/'docs/matriz_final.md').read_text(encoding='utf-8'))
    with st.expander('Ocho requisitos de la Bitácora 1'):
        st.markdown((ROOT/'docs/matriz_cumplimiento.md').read_text(encoding='utf-8'))
    with st.expander('Estado de los requisitos de la imagen'):
        st.markdown((ROOT/'docs/estado_requisitos_imagen.md').read_text(encoding='utf-8'))
    with st.expander('Activación comercial y pendientes'):
        st.markdown((ROOT/'docs/commercial_activation.md').read_text(encoding='utf-8'))
    report=latest_audit()
    if report:
        downloads(report)
        st.code(json.dumps(report,ensure_ascii=False),language='json')
    for directory in ['logs','experiments/enterprise_results','bitacora','report']:
        with st.expander(directory):
            folder=ROOT/directory
            for p in sorted(folder.glob('*')):
                if p.is_file() and p.suffix in ('.csv','.json','.jsonl','.md','.pdf','.png'):
                    st.download_button(p.name,p.read_bytes(),p.name,key=str(p))
    if st.checkbox('Consultar reporte académico original de secuencias'):
        from legacy_views import render
        render('Reporte')

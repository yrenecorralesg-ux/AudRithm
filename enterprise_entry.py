import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
import pandas as pd
import streamlit as st

MENU=['Centro de decisiones','Inteligencia financiera','Optimización de redes','Auditoría algorítmica',
      'Laboratorio de rendimiento','Reportes','Trazabilidad','Acerca de AudRithm','Empresa y planes','Configurar escenario con IA']


def main():
    st.set_page_config(page_title='AudRithm Enterprise',page_icon='◈',layout='wide')
    st.html('<style>.aud-label{letter-spacing:2px;font-size:11px;color:#059669}h1{letter-spacing:-1px}</style>')
    from commercial.ui import ready
    if not ready():
        from commercial.demo_access import demo_gate, demo_sidebar
        demo_gate()
        demo_sidebar()
    st.sidebar.title('◈ AudRithm')
    st.sidebar.caption('ALGORITHM INTELLIGENCE\n& DECISION ASSURANCE')
    st.sidebar.button('Configurar nuevo escenario',on_click=lambda:st.session_state.update(enterprise_navigation='Configurar escenario con IA'))
    from commercial.ui import sidebar_access, commercial_page
    sidebar_access()
    page=st.sidebar.radio('Navegación',MENU,key='enterprise_navigation')
    st.sidebar.link_button('Repositorio del equipo ↗','https://github.com/yrenecorralesg-ux/AudRithm')
    st.sidebar.caption('Prototipo empresarial académico · UNEG · Equipo 5\nDecisiones inteligentes. Resultados verificables.')
    from ui_enterprise import dashboard,network_page,audit_page,performance_page,reports_page
    from legacy_views import render
    if page==MENU[0]:dashboard()
    elif page==MENU[1]:
        st.title('Inteligencia financiera y análisis de secuencias')
        st.write('Identifique el período consecutivo de mayor beneficio observado. Entrada: ganancias y pérdidas enteras por período; salida: intervalo y suma máxima. No es predicción ni recomendación de inversión.')
        with st.expander('Cargar serie desde CSV'):
            file=st.file_uploader('CSV con una columna numérica',type='csv')
            if file:
                try:
                    if file.size>2_000_000:raise ValueError('Máximo 2 MB')
                    frame=pd.read_csv(file)
                    column=st.selectbox('Columna de valores',frame.columns)
                    if st.button('Usar serie'):
                        values=pd.to_numeric(frame[column],errors='raise')
                        if not 1<=len(values)<=1000 or values.isna().any() or any(not float(v).is_integer() or abs(v)>9999999999 for v in values):
                            raise ValueError('Entre 1 y 1000 enteros finitos de hasta diez dígitos')
                        st.session_state.array_text=str([int(v) for v in values])
                except (ValueError,TypeError,UnicodeError) as exc:st.error(str(exc))
        render('Algoritmos')
    elif page==MENU[2]:network_page()
    elif page==MENU[3]:audit_page()
    elif page==MENU[4]:performance_page()
    elif page==MENU[5]:reports_page()
    elif page==MENU[6]:
        st.title('Trazabilidad y validación')
        tab=st.selectbox('Evidencia',['Pruebas QA','Guía y cumplimiento','Registro de IA','Proveniencia'])
        if tab=='Pruebas QA':render('Pruebas QA')
        else:
            name={'Guía y cumplimiento':'bitacora/matriz_integrador.md','Registro de IA':'logs/ai_usage.jsonl','Proveniencia':'docs/integration_provenance.md'}[tab]
            path=ROOT/name
            if path.exists():st.markdown(path.read_text(encoding='utf-8'))
            else:st.info('Documento en preparación; sin evidencia para afirmar cumplimiento.')
    elif page==MENU[8]:commercial_page()
    elif page==MENU[9]:
        from agent.scenario_ui import scenario_page
        scenario_page()
    else:
        st.title('Acerca de AudRithm')
        st.write('UNEG · Maestría en Tecnologías de la Información · Análisis y Diseño de Algoritmos · Equipo 5')
        st.write('Integra la Bitácora 1 (secuencias), la Bitácora 2 (redes) y el agente de auditoría determinista. Las responsabilidades y autorías originales se preservan en los archivos e historial.')
        st.info('Núcleo profundo: Prim y Kruskal con Union-Find. Gemini opcional propone casos e hipótesis en el configurador. El banco usa generador programático y los validadores son deterministas. La aprobación final pertenece a las personas.')

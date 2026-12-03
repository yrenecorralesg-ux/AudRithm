"""Acceso público de demostración: no autentica identidades ni datos privados."""
from pathlib import Path
import hmac
import pandas as pd
import streamlit as st

DEMO_USER = 'analista@jecanira.example'
DEMO_PASSWORD = 'AudRithm2026!'
COMPANY = 'JECANIRA C.A. · escenario de demostración'
ROOT = Path(__file__).resolve().parents[1]


def demo_credentials_match(user, password):
    return hmac.compare_digest(user.strip().lower().encode(), DEMO_USER.encode()) and hmac.compare_digest(password.encode(), DEMO_PASSWORD.encode())


def load_case():
    from ui_enterprise import read_network
    from algorithms.graphs import prim_forest, kruskal, serialize_result, serialize_graph
    from algorithms.business_case import executive_analysis
    from validators.mst import integrity, optimality
    frame = pd.read_csv(ROOT/'data/red_municipal.csv')
    graph, names = read_network(frame)
    executive = executive_analysis(graph)
    st.session_state.network_executive = executive
    st.session_state.network_analysis = {
        name: dict(result=serialize_result(fn(graph)), elapsed_ns=executive['timing']['median_ns'][name],
                   integrity=integrity(graph,fn(graph)), optimality=optimality(graph,fn(graph)))
        for name,fn in [('Prim',prim_forest),('Kruskal',kruskal)]
    }
    st.session_state.network_input = serialize_graph(graph)
    st.session_state.demo_projects = ['Evaluación de conexiones · Ciudad Guayana']
    st.session_state.demo_company = COMPANY


def demo_gate():
    if st.session_state.get('demo_signed_in'):
        return
    st.title('◈ AudRithm Enterprise')
    st.subheader('Accede al espacio de tu empresa')
    st.write('Planificación de conexiones · Ciudad Guayana · revisión de costos y eficiencia algorítmica.')
    st.info('Escenario de presentación con JECANIRA C.A. como empresa de referencia. Esta cuenta de demostración no es oficial de la empresa ni implica una relación comercial. Credenciales públicas; sin acceso a información privada.')
    with st.form('demo_login'):
        user = st.text_input('Correo de acceso', placeholder=DEMO_USER, max_chars=100)
        password = st.text_input('Contraseña', type='password', max_chars=100)
        submit = st.form_submit_button('Iniciar sesión',type='primary')
    if submit:
        if not demo_credentials_match(user,password):
            st.error('Los datos no coinciden con la cuenta de demostración.')
        else:
            with st.spinner('Preparando el caso y midiendo los algoritmos…'):
                load_case()
            st.session_state.demo_signed_in = True
            st.session_state.enterprise_navigation = 'Optimización de redes'
            st.rerun()
    with st.expander('Cuenta para la presentación',expanded=True):
        st.write(f'Empresa: {COMPANY}')
        st.code(f'Usuario: {DEMO_USER}\nContraseña: {DEMO_PASSWORD}',language=None)
        st.caption('Perfil: Analista de planificación. Proyecto precargado: 12 instalaciones y 22 conexiones candidatas. Resultados y proyectos temporales por sesión.')
    st.stop()


def demo_sidebar():
    st.sidebar.caption(st.session_state.get('demo_company',COMPANY))
    st.sidebar.caption('Analista de planificación · acceso de demostración')
    if st.sidebar.button('Cerrar sesión de demostración'):
        st.session_state.clear()
        st.rerun()

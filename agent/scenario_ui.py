"""Configurar, proponer, revisar, confirmar y cargar escenarios en la sesión."""
import copy
from datetime import datetime, timezone
import json
import os
import time
import uuid
import pandas as pd
import streamlit as st
from . import gemini_client, openai_client
from .gemini_client import GeminiError
from .openai_client import OpenAIError
from .scenario import profile_data, build_prompt, validate_bundle, digest, case_csv, export_zip, verify_hypotheses


def config():
    try:
        root = st.secrets
        provider = root.get("ai", {}).get("provider", "openai" if "openai" in root else "gemini")
        if provider not in ("openai", "gemini"):
            provider = "openai"
        settings = dict(root.get(provider, {}))
    except (FileNotFoundError, st.errors.StreamlitSecretNotFoundError):
        provider = "openai" if os.environ.get("OPENAI_API_KEY") else "gemini"
        settings = {}
    client = openai_client if provider == "openai" else gemini_client
    return dict(key=settings.get("api_key") or os.environ.get(provider.upper()+"_API_KEY", ""),
                model=settings.get("model", client.DEFAULT_MODEL), enabled=settings.get("enabled", False),
                limit=settings.get("max_calls_per_hour", 12), client=client,
                label="OpenAI GPT" if provider == "openai" else "Google Gemini")


def local_example():
    # Es un ejemplo declarado, no una respuesta atribuida a Gemini.
    return dict(supported=True,reason='Ejemplo local del contrato de conectividad mínima.',
        assumptions=['Costos sintéticos no negativos; grafo no dirigido.'],
        limitations=['No modela capacidad, redundancia ni costos reales.'],
        cases=[dict(id='normal',title='Conectar tres instalaciones',family='normal',vertices=['Centro A','Centro B','Centro C'],
                    edges=[dict(origen='Centro A',destino='Centro B',costo=1),dict(origen='Centro B',destino='Centro C',costo=2),dict(origen='Centro A',destino='Centro C',costo=4)]),
               dict(id='limite',title='Una instalación aislada',family='limite',vertices=['Centro único'],edges=[]),
               dict(id='adverso',title='Alternativas con empates',family='adverso',vertices=['Nodo A','Nodo B','Nodo C'],
                    edges=[dict(origen='Nodo A',destino='Nodo B',costo=1),dict(origen='Nodo B',destino='Nodo C',costo=1),dict(origen='Nodo A',destino='Nodo C',costo=1)])],
        hypotheses=[dict(case_id='normal',claim='El bosque mínimo cuesta tres unidades.',property='minimum_cost',expected=3),
                    dict(case_id='limite',claim='La instalación aislada forma un componente.',property='components',expected=1),
                    dict(case_id='adverso',claim='El bosque con empates tiene dos aristas.',property='edge_count',expected=2)])


def capture(proposal,metadata,profile,prompt):
    metadata=dict(metadata,id=uuid.uuid4().hex,date=datetime.now(timezone.utc).isoformat(),
                  profile=profile,prompt=prompt,review='Pendiente',data_origin='Datos sintéticos de prueba')
    st.session_state.scenario_draft=dict(proposal=proposal,metadata=metadata)
    st.session_state.pop('scenario_verification',None)
    st.session_state.pop('scenario_review_accept',None)


def confirm_scenario(proposal,metadata,case_id):
    validate_bundle(proposal)
    if not proposal['supported']:raise ValueError('La problemática no está soportada por los motores actuales.')
    selected=next(c for c in proposal['cases'] if c['id']==case_id)
    # Se generan CSV en memoria y se preserva el listado de vértices, incluidos aislados.
    csv_text=case_csv(selected)
    for key in ('network_analysis','network_executive','network_input','enterprise_audit','generated_hypothesis_report'):
        st.session_state.pop(key,None)
    st.session_state.scenario_active=dict(bundle=copy.deepcopy(proposal),case_id=case_id,
        csv=csv_text,vertices=list(selected['vertices']),
        metadata=dict(metadata,approved_at=datetime.now(timezone.utc).isoformat(),review='Confirmado por el usuario',
                      approved_bundle_sha256=digest(proposal),case_id=case_id))
    st.session_state.demo_company=metadata['profile']['company']+' · escenario de prueba'
    st.session_state.demo_projects=[selected['title']]
    st.session_state.enterprise_navigation='Optimización de redes'
    st.session_state.network_source='Escenario configurado'


def scenario_page():
    st.title('Configurar empresa y escenario con IA')
    st.write('Describe la necesidad de tu empresa. Revisa la propuesta, confirma los datos de prueba y cárgalos en el laboratorio.')
    st.info('Empresas de cualquier sector; soporte algorítmico actual: conexiones de costo mínimo con Prim y Kruskal. La IA puede señalar que una problemática requiere otro módulo.')
    st.caption('Los datos generados son sintéticos para pruebas. No sustituyen datos aportados por la empresa ni cotizaciones verificadas.')
    st.subheader('1. Contexto de la empresa')
    with st.form('scenario_profile_form'):
        company=st.text_input('Nombre de la empresa',max_chars=100)
        sector=st.selectbox('Tipo de empresa o sector',['Ingeniería e infraestructura','Telecomunicaciones','Manufactura','Logística','Comercio y servicios','Otro'])
        problem=st.text_area('Problemática que necesita resolver',max_chars=1800,placeholder='Ej.: conectar instalaciones con el menor costo estimado…')
        objective=st.text_input('Objetivo de la evaluación',max_chars=800)
        use_cases=st.text_area('Información de los casos de uso',max_chars=1500,placeholder='Instalaciones, conexiones, situaciones límite, ejemplos…')
        constraints=st.text_area('Restricciones y supuestos',max_chars=1200,placeholder='Ej.: costos no negativos, datos sintéticos, sin capacidades eléctricas…')
        unit=st.text_input('Unidad de costo del escenario',value='unidades de costo estimado',max_chars=80)
        prepare=st.form_submit_button('Preparar prompt',type='primary')
    if prepare:
        try:
            profile=profile_data(dict(company=company,sector=sector,problem=problem,objective=objective,use_cases=use_cases,constraints=constraints,cost_unit=unit))
            st.session_state.scenario_profile=profile
            st.session_state.pop('scenario_draft',None)
            st.session_state.pop('scenario_verification',None)
            st.session_state.pop('scenario_consent',None)
        except ValueError as exc:st.error(str(exc))
    profile=st.session_state.get('scenario_profile')
    if not profile:return
    prompt=build_prompt(profile)
    st.subheader('2. Prompt y generación')
    cfg=config()
    provider_label=cfg['label']
    with st.expander('Revisar el prompt que se enviará a '+provider_label):
        st.code(prompt,language='text')
        st.download_button('Descargar prompt',prompt,'audrithm_prompt.txt','text/plain')
    enabled=bool(cfg['enabled'] and cfg['key'])
    st.caption('Modelo configurado: '+cfg['model'])
    if not enabled:
        st.warning(provider_label+' todavía no está habilitado. Configura los secretos del servidor; mientras tanto puedes recorrer el flujo con un ejemplo local identificado.')
    consent=st.checkbox('Autorizo enviar a '+provider_label+' el perfil y la descripción mostrados en el prompt. Usaré solo información pública o sintética.',key='scenario_consent')
    st.caption('La generación consume la cuota del proveedor configurado. Revisa sus condiciones de tratamiento de datos.')
    if st.button('Generar hipótesis y datos con '+('GPT' if provider_label=='OpenAI GPT' else 'Gemini'),disabled=not(enabled and consent),type='primary'):
        if time.monotonic()-st.session_state.get('gemini_last_request',-1000)<30:
            st.warning('Espera 30 segundos entre solicitudes.')
        else:
            st.session_state.gemini_last_request=time.monotonic()
            try:
                with st.spinner(provider_label+' está proponiendo casos e hipótesis…'):
                    data,meta=cfg['client'].generate(prompt,cfg['key'],cfg['model'],cfg['limit'])
                capture(data,meta,profile,prompt)
            except (GeminiError,OpenAIError) as exc:st.error(str(exc))
    if st.button('Probar el flujo con ejemplo local (sin IA)'):
        capture(local_example(),dict(provider='Ejemplo programático local',requested_model=None,returned_model=None,
            prompt_sha256=digest(prompt),response_sha256=digest(local_example())),profile,prompt)
    draft=st.session_state.get('scenario_draft')
    if not draft:return
    st.subheader('3. Revisar casos e hipótesis')
    st.caption('Origen: '+draft['metadata']['provider']+' · '+draft['metadata']['data_origin'])
    st.download_button('Descargar respuesta y trazabilidad',json.dumps(draft,ensure_ascii=False,indent=2),'propuesta_y_trazabilidad.json','application/json')
    try:data=validate_bundle(draft['proposal'])
    except (ValueError,TypeError,KeyError) as exc:
        st.error(str(exc));st.json(draft['proposal']);return
    st.text(data['reason'])
    if not data['supported']:
        st.warning('Necesidad fuera del alcance actual. Ajusta el caso de uso o incorpora un módulo compatible. No se cargaron datos.')
        return
    for heading,items in [('Supuestos',data['assumptions']),('Limitaciones',data['limitations'])]:
        with st.expander(heading):
            for item in items:st.text(item)
    st.dataframe(pd.DataFrame(data['hypotheses']),hide_index=True,width='stretch')
    case_id=st.selectbox('Caso para revisar y cargar',[c['id'] for c in data['cases']])
    selected=next(c for c in data['cases'] if c['id']==case_id)
    st.text(selected['title'])
    st.caption('Vértices declarados: '+', '.join(selected['vertices']))
    edited=st.data_editor(pd.DataFrame(selected['edges'],columns=['origen','destino','costo']),num_rows='dynamic',
                          key='scenario_editor_'+draft['metadata']['id']+'_'+case_id,width='stretch')
    updated=copy.deepcopy(draft.get('reviewed',data))
    next(c for c in updated['cases'] if c['id']==case_id)['edges']=edited.to_dict(orient='records')
    try:validate_bundle(updated)
    except (ValueError,TypeError,KeyError) as exc:st.error('Revisa la tabla: '+str(exc));return
    draft['reviewed']=updated
    # Expectativas de la IA se preservan al editar datos y se vuelven a comprobar.
    st.download_button('Descargar CSV del caso revisado',case_csv(next(c for c in updated['cases'] if c['id']==case_id)),case_id+'.csv','text/csv')
    st.download_button('Descargar paquete de casos CSV y metadatos',export_zip(updated,draft['metadata']),'escenarios_audrithm.zip','application/zip')
    if st.button('Verificar hipótesis con los validadores'):
        st.session_state.scenario_verification=verify_hypotheses(updated)
    verification=st.session_state.get('scenario_verification')
    if verification and verification['bundle_sha256']==digest(updated):
        st.dataframe(pd.DataFrame([{k:r[k] for k in ('case_id','property','expected','observed','decision')} for r in verification['records']]),hide_index=True,width='stretch')
        st.download_button('Descargar verificación JSONL',json.dumps(verification,ensure_ascii=False)+'\n','hipotesis_verificadas.jsonl','application/x-ndjson')
        st.caption('Aceptación limitada al campo property/expected de esta instancia. La prosa, los supuestos y la pertinencia empresarial requieren revisión humana.')
    approved=st.checkbox('He revisado los tres casos y sus supuestos. Confirmo cargar estos datos de prueba en mi sesión.',key='scenario_review_'+draft['metadata']['id']+'_'+digest(updated)+'_'+case_id)
    st.button('Confirmar y cargar escenario',disabled=not approved,type='primary',on_click=confirm_scenario,
              args=(updated,dict(draft['metadata'],edited=digest(updated)!=digest(data)),case_id))

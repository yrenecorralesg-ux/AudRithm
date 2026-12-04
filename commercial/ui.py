"""Demo comercial pública y espacio privado activado solo con OIDC + Postgres."""
import hashlib
import json
import streamlit as st
from commercial.store import Store, ROLES, PERMISSIONS


def configuration():
    try:
        return dict(st.secrets.get('commercial', {})), dict(st.secrets.get('auth', {}))
    except (FileNotFoundError, st.errors.StreamlitSecretNotFoundError):
        return {}, {}


def ready():
    config, auth = configuration()
    return bool(config.get('database_url') and config.get('issuer') and all(auth.get(k) for k in ('client_id', 'client_secret', 'server_metadata_url', 'cookie_secret', 'redirect_uri')))


def identity():
    config, _ = configuration()
    if not ready() or not st.user.is_logged_in:
        return None
    claims = st.user.to_dict()
    # OIDC verifica firma, audiencia y nonce; aquí se restringe además emisor y expiración.
    import time
    if claims.get('iss') != config['issuer'] or not claims.get('sub') or float(claims.get('exp', 0)) <= time.time():
        st.error('Identidad expirada o emisor no autorizado. Cierra sesión e ingresa nuevamente.')
        return None
    return {
        'subject': hashlib.sha256((claims['iss'] + '\0' + claims['sub']).encode()).hexdigest(),
        'email': claims.get('email', ''), 'verified': claims.get('email_verified') is True,
    }


def reset_on_identity_change(subject):
    if st.session_state.get('_commercial_subject') != subject:
        for key in list(st.session_state):
            if key not in ('enterprise_navigation',):
                del st.session_state[key]
        st.session_state['_commercial_subject'] = subject


def sidebar_access():
    if ready() and st.user.is_logged_in:
        person = identity()
        reset_on_identity_change(person['subject'] if person else None)
        st.sidebar.caption('Cuenta autenticada · espacio privado en Empresa y planes')
        if st.sidebar.button('Cerrar sesión'):
            st.session_state.clear()
            st.logout()
    else:
        reset_on_identity_change(None)
        st.sidebar.caption('DEMO PÚBLICA · datos de sesión temporales')
        if ready():
            if st.sidebar.button('Iniciar sesión empresarial'):
                st.login()
        else:
            st.sidebar.button('Acceso empresarial por configurar', disabled=True)


def commercial_page():
    st.title('Un espacio para cada empresa')
    st.write('Compare soluciones, conserve evidencias y someta sus decisiones a una revisión independiente.')
    account, plans, status = st.tabs(['Espacio de trabajo', 'Planes y tarifas', 'Estado comercial'])
    with account:
        if not ready():
            demo_workspace()
        elif not st.user.is_logged_in:
            st.info('Inicia sesión para acceder a tus empresas y proyectos privados. La recuperación de acceso se realiza con el proveedor de identidad.')
            if st.button('Ingresar a mi empresa', type='primary'):
                st.login()
        else:
            person = identity()
            if person:
                try:
                    private_workspace(person)
                except (PermissionError, ValueError) as exc:
                    st.error(str(exc))
                except Exception:
                    # Nunca mostrar DSN, contraseñas, SQL ni tokens en errores públicos.
                    st.error('El servicio privado no está disponible. Contacta al administrador; no se han mostrado credenciales.')
    with plans:
        from commercial.pricing import PLANS, HOURLY_USD, REFERENCE_VES_PER_USD
        for col, plan in zip(st.columns(2), PLANS):
            with col, st.container(border=True):
                st.subheader(plan["name"])
                st.metric("Suscripción propuesta por empresa / mes", f"US${plan['monthly_usd']}")
                st.write(f"Equivalente de referencia: Bs {plan['monthly_usd']*REFERENCE_VES_PER_USD:,.0f}")
                st.write(plan["description"])
                st.write(plan["features"])
        st.info(f"Servicios profesionales adicionales: US${HOURLY_USD:g}/hora = Bs {HOURLY_USD*REFERENCE_VES_PER_USD:,.0f}/hora a la tasa de referencia de Bs {REFERENCE_VES_PER_USD:g}/USD indicada para este escenario. La suscripción y el esfuerzo profesional se cotizan por separado.")
        st.caption("Precios mensuales propuestos para la presentación, sujetos a validación comercial. La tasa no es una cotización oficial en tiempo real. IA externa, infraestructura dedicada, integraciones e impuestos se cotizan aparte. La demo permite explorar ambos planes sin cobros ni control de suscripciones activo.")
        company = st.text_input('Empresa para preparar solicitud de piloto', max_chars=100)
        need = st.text_area('Describe el caso de uso (sin información confidencial)', max_chars=1500)
        if company.strip() and need.strip():
            st.download_button('Descargar solicitud de piloto', json.dumps({'empresa': company, 'caso': need, 'moneda': 'VES', 'estado': 'borrador no enviado'}, ensure_ascii=False, indent=2), 'solicitud_piloto.json', 'application/json')
            st.caption('Descarga local: esta solicitud no se envía ni constituye una contratación.')
    with status:
        st.success('Disponible: demo pública, cuatro roles definidos, proyectos y evidencias versionadas con control por empresa en el servicio privado.')
        st.warning('Activación pendiente: proveedor OIDC y PostgreSQL externo. Sin estas credenciales, el espacio privado permanece cerrado.')
        st.write('Pendiente antes de cobrar: validar pasarela venezolana, facturación y condiciones; correo transaccional; administración de bajas y cambios de rol; cola de trabajos durable, cuotas de ejecución, copias de seguridad y pruebas de carga.')
        st.caption('No existe actualmente un superadministrador con lectura universal de datos de clientes.')


def demo_workspace():
    st.info('Espacio empresarial de demostración. Los roles son una simulación; no conceden acceso a empresas reales. La información se pierde al cerrar o reiniciar la sesión.')
    role = st.selectbox('Explorar rol de demostración', ROLES)
    st.write({'Administrador': 'Gestiona integrantes y proyectos. Puede revisar evidencia de otro autor.', 'Analista': 'Prepara casos y guarda versiones de resultados.', 'Revisor': 'Examina evidencia y registra decisiones justificadas.', 'Lector': 'Consulta proyectos, resultados y revisiones.'}[role])
    projects = st.session_state.setdefault('demo_projects', ['Evaluación de red de ejemplo'])
    if 'create' in PERMISSIONS[role]:
        with st.form('demo_create_project'):
            title = st.text_input('Nombre del proyecto demo', max_chars=120)
            submit = st.form_submit_button('Crear proyecto demo')
        if submit:
            if not 2 <= len(title.strip()) <= 120:
                st.error('Escribe un nombre de al menos dos caracteres.')
            elif len(projects) >= 3:
                st.warning('La demo permite tres proyectos por sesión.')
            else:
                projects.append(title.strip())
                st.success('Proyecto temporal creado.')
    st.selectbox('Proyectos de esta sesión', projects)
    if role == 'Administrador':
        st.caption('En el espacio privado el administrador registra invitaciones por correo verificado. Esta demo no envía invitaciones.')
    st.caption('Ejecuta los módulos de redes o auditoría para producir resultados. La conservación privada se habilita al configurar los servicios externos.')


def private_workspace(person):
    config, _ = configuration()
    store = Store(config['database_url'])
    # Migración deliberada: ejecutar scripts/init_commercial_db.py antes de activar.
    store.claim_invitations(person['subject'], person['email'], person['verified'])
    orgs = store.organizations(person['subject'])
    with st.expander('Crear mi empresa', expanded=not orgs):
        with st.form('create_org'):
            name = st.text_input('Nombre de la empresa', max_chars=100)
            submit = st.form_submit_button('Crear espacio piloto')
        if submit:
            store.create_organization(person['subject'], name)
            st.rerun()
    if not orgs:
        st.info('Crea una empresa o solicita una invitación al administrador.')
        return
    org = st.selectbox('Empresa', orgs, format_func=lambda o: o['name'])
    subject, oid, role = person['subject'], org['id'], org['role']
    st.caption(f"Rol: {role} · Plan: Piloto · tres proyectos y 30 versiones. Sin cobros activos.")
    if role == 'Administrador':
        with st.expander('Registrar invitación'):
            with st.form('invite'):
                email = st.text_input('Correo del integrante', max_chars=254)
                invite_role = st.selectbox('Rol del integrante', ROLES)
                submit = st.form_submit_button('Autorizar incorporación')
            if submit:
                store.invite(subject, oid, email, invite_role)
                st.success('Invitación registrada. Comparte la URL de la aplicación; se incorpora al iniciar sesión con ese correo verificado. No se envió correo automático.')
    if 'create' in PERMISSIONS[role]:
        with st.form('project'):
            title = st.text_input('Nuevo proyecto', max_chars=120)
            submit = st.form_submit_button('Guardar proyecto')
        if submit:
            store.create_project(subject, oid, title)
            st.rerun()
    projects = store.projects(subject, oid)
    if not projects:
        st.info('No hay proyectos todavía.')
        return
    project = st.selectbox('Proyecto privado', projects, format_func=lambda p: p['title'])
    if 'create' in PERMISSIONS[role]:
        options = {k: st.session_state[k] for k in ('network_analysis', 'network_executive', 'enterprise_audit') if k in st.session_state}
        if options:
            source = st.selectbox('Resultado de esta sesión para conservar', list(options))
            if st.button('Guardar nueva versión de evidencia'):
                store.save_report(subject, oid, project['id'], options[source])
                st.success('Versión guardada con huella SHA-256 y autor.')
        else:
            st.caption('Ejecuta Redes o Auditoría para guardar aquí una nueva versión del resultado.')
    reports = store.reports(subject, oid, project['id'])
    if not reports:
        st.info('No hay versiones guardadas.')
        return
    report = st.selectbox('Versión de evidencia', reports, format_func=lambda r: r['created'] + ' · ' + r['digest'][:12])
    st.json(json.loads(report['payload']))
    st.download_button('Descargar versión privada', report['payload'], 'evidencia_privada.json', 'application/json')
    for review in store.reviews(subject, oid, report['id']):
        st.write(f"{review['verdict']} · {review['created']}")
        st.text(review['reason'])
    if 'review' in PERMISSIONS[role]:
        with st.form('review'):
            verdict = st.selectbox('Decisión de revisión', ['Aprobado', 'Requiere cambios'])
            reason = st.text_area('Justificación de la revisión', max_chars=4000)
            submit = st.form_submit_button('Registrar revisión de esta versión')
        if submit:
            store.review(subject, oid, report['id'], verdict, reason)
            st.success('Revisión registrada y vinculada a la huella de esta versión.')

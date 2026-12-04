from pathlib import Path
from streamlit.testing.v1 import AppTest
from commercial.demo_access import DEMO_USER,DEMO_PASSWORD


def test_configuration_review_csv_and_application_flow():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=90).run()
    next(t for t in app.text_input if t.label=='Correo de acceso').set_value(DEMO_USER)
    next(t for t in app.text_input if t.label=='Contraseña').set_value(DEMO_PASSWORD)
    next(b for b in app.button if b.label=='Iniciar sesión').click().run()
    app.sidebar.radio[0].set_value('Configurar escenario con IA').run()
    assert not app.exception
    for label,value in [('Nombre de la empresa','Telecom de prueba'),('Objetivo de la evaluación','Conectividad mínima'),('Unidad de costo del escenario','VES estimados')]:
        next(t for t in app.text_input if t.label==label).set_value(value)
    for label,value in [('Problemática que necesita resolver','Conectar sedes con menor costo'),('Información de los casos de uso','Tres centros con enlaces alternativos')]:
        next(t for t in app.text_area if t.label==label).set_value(value)
    next(b for b in app.button if b.label=='Preparar prompt').click().run()
    assert not app.exception
    assert next(b for b in app.button if b.label=='Generar hipótesis y datos con IA').disabled
    next(b for b in app.button if b.label=='Probar el flujo con ejemplo local (sin IA)').click().run()
    assert not app.exception
    assert next(b for b in app.button if b.label=='Confirmar y cargar escenario').disabled
    next(b for b in app.button if b.label=='Verificar hipótesis con los validadores').click().run()
    assert all(r['decision']=='Aceptado' for r in app.session_state['scenario_verification']['records'])
    next(c for c in app.checkbox if c.label.startswith('He revisado los tres casos')).set_value(True).run()
    next(b for b in app.button if b.label=='Confirmar y cargar escenario').click().run()
    assert not app.exception
    assert app.session_state['enterprise_navigation']=='Optimización de redes'
    assert app.session_state['scenario_active']['metadata']['profile']['company']=='Telecom de prueba'
    assert app.session_state['scenario_active']['csv'].startswith('origen,destino,costo')
    next(b for b in app.button if b.label=='Comparar alternativas').click().run()
    assert not app.exception
    assert app.session_state['network_executive']['cost_unit']=='VES estimados'
    assert app.session_state['network_executive']['budget']['optimized_cost']==3
    assert next(n for n in app.number_input if n.label=='Tarifa por hora estimada').value==4675
    next(t for t in app.text_input if t.label=='Cliente o entidad contratante').set_value('Cliente prueba')
    next(t for t in app.text_input if t.label=='Referencia de la licitación').set_value('LIC-001')
    next(b for b in app.button if b.label=='Preparar informe PDF de licitación').click().run()
    assert not app.exception
    assert app.session_state['tender_pdf'][1].startswith(b'%PDF-')
    app.sidebar.radio[0].set_value('Auditoría algorítmica').run()
    assert 'Casos del escenario configurado' in next(r for r in app.radio if r.label=='Alcance').options

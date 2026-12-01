from pathlib import Path
from streamlit.testing.v1 import AppTest
from commercial.demo_access import demo_credentials_match,DEMO_USER,DEMO_PASSWORD


def test_demo_access_is_explicit_and_logout_clears_case():
    assert demo_credentials_match(DEMO_USER,DEMO_PASSWORD)
    assert not demo_credentials_match(DEMO_USER,'incorrecta')
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=60).run()
    assert not app.exception
    assert not app.sidebar.radio
    next(t for t in app.text_input if t.label=='Correo de acceso').set_value(DEMO_USER)
    next(t for t in app.text_input if t.label=='Contraseña').set_value('incorrecta')
    next(b for b in app.button if b.label=='Iniciar sesión').click().run()
    assert app.error and not app.sidebar.radio
    next(t for t in app.text_input if t.label=='Contraseña').set_value(DEMO_PASSWORD)
    next(b for b in app.button if b.label=='Iniciar sesión').click().run()
    assert not app.exception
    assert app.session_state['network_executive']['budget']['reduction']==26
    assert app.session_state['enterprise_navigation']=='Optimización de redes'
    next(b for b in app.sidebar.button if b.label=='Cerrar sesión de demostración').click().run()
    assert not app.exception and not app.sidebar.radio
    assert 'network_executive' not in app.session_state

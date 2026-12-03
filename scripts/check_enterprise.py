"""AppTest de diez módulos, flujos originales y auditoría real de demo."""
from pathlib import Path
import json
from datetime import datetime, timezone
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]
app=AppTest.from_file(str(ROOT/'app.py'),default_timeout=90).run()
assert not app.exception,app.exception
next(t for t in app.text_input if t.label=='Correo de acceso').set_value('analista@jecanira.example')
next(t for t in app.text_input if t.label=='Contraseña').set_value('AudRithm2026!')
next(b for b in app.button if b.label=='Iniciar sesión').click().run()
assert not app.exception,app.exception
views=['Centro de decisiones','Inteligencia financiera','Optimización de redes','Auditoría algorítmica','Laboratorio de rendimiento','Reportes','Trazabilidad','Acerca de AudRithm','Empresa y planes','Configurar escenario con IA']
checked=[]
for view in views:
    app.sidebar.radio[0].set_value(view).run()
    assert not app.exception,(view,app.exception)
    if view=='Empresa y planes':
        assert any('Espacio empresarial de demostración' in item.value for item in app.info)
        next(s for s in app.selectbox if s.label=='Explorar rol de demostración').set_value('Lector').run()
        assert not any(b.label=='Crear proyecto demo' for b in app.button)
        next(s for s in app.selectbox if s.label=='Explorar rol de demostración').set_value('Analista').run()
        next(t for t in app.text_input if t.label=='Nombre del proyecto demo').set_value('Proyecto QA comercial')
        next(b for b in app.button if b.label=='Crear proyecto demo').click().run()
        assert 'Proyecto QA comercial' in app.session_state['demo_projects']
        assert not app.exception,app.exception
    if view=='Inteligencia financiera':
        next(b for b in app.button if b.label=='Ejecutar análisis').click().run()
        assert not app.exception,app.exception
        assert any(m.value=='6' for m in app.metric)
    elif view=='Optimización de redes':
        next(b for b in app.button if b.label=='Comparar alternativas').click().run()
        assert not app.exception,app.exception
        assert 'network_analysis' in app.session_state
        assert app.session_state['network_executive']['budget']['initial_cost']==118
        assert app.session_state['network_executive']['budget']['optimized_cost']==92
        assert len(app.session_state['network_executive']['measurements'])==14
    elif view=='Auditoría algorítmica':
        next(b for b in app.button if b.label=='Ejecutar auditoría').click().run()
        assert not app.exception,app.exception
        report=app.session_state['enterprise_audit']
        assert any(r['evaluation']['decision']=='Rechazado' for r in report['records'])
        assert any(r['evaluation']['decision']=='Aceptado' for r in report['records'])
    elif view=='Laboratorio de rendimiento':
        app.radio[0].set_value('Secuencias').run()
        assert not app.exception,app.exception
        next(s for s in app.selectbox if s.label=='Vista').set_value('Resultados').run()
        assert not app.exception,app.exception
    print('OK:',view)
    checked.append(view)
(ROOT/'logs/app_enterprise.json').write_text(json.dumps(dict(date=datetime.now(timezone.utc).isoformat(),views=checked,
    exceptions=0,sequence_example_sum=6,network_comparison=True,mutant_rejected=True),indent=2,ensure_ascii=False),encoding='utf-8')

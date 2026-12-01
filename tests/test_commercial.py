import json
import pytest
from commercial.store import Store


@pytest.fixture
def store(tmp_path):
    s = Store(str(tmp_path/'test.sqlite'), local_test=True)
    s.initialize()
    return s


def test_tenant_isolation_and_forged_ids(store):
    a = store.create_organization('alice', 'Empresa A')
    b = store.create_organization('bob', 'Empresa B')
    p = store.create_project('alice', a, 'Red privada')
    report = store.save_report('alice', a, p, {'cost': 3})
    with pytest.raises(PermissionError):store.projects('bob', a)
    with pytest.raises(PermissionError):store.save_report('bob', b, p, {})
    with pytest.raises(PermissionError):store.review('bob', b, report, 'Aprobado', 'No me pertenece este caso')
    assert store.reports('bob', b, p) == []


@pytest.mark.parametrize('role', ['Analista', 'Revisor', 'Lector'])
def test_roles_and_verified_invitations(store, role):
    org = store.create_organization('owner', 'Equipo')
    store.invite('owner', org, 'person@example.com', role)
    store.claim_invitations('person', 'person@example.com', False)
    assert store.organizations('person') == []
    store.claim_invitations('person', 'person@example.com', True)
    assert store.organizations('person')[0]['role'] == role
    with pytest.raises(PermissionError):store.invite('person', org, 'other@example.com', 'Administrador')
    if role == 'Analista':
        store.create_project('person', org, 'Puede crear')
    else:
        with pytest.raises(PermissionError):store.create_project('person', org, 'No puede crear')


def test_review_bound_to_version_and_separation(store):
    org = store.create_organization('author', 'Equipo')
    p = store.create_project('author', org, 'Red de prueba')
    r = store.save_report('author', org, p, {'cost': 3})
    with pytest.raises(PermissionError):store.review('author', org, r, 'Aprobado', 'Mi propio resultado válido')
    store.invite('author', org, 'reviewer@example.com', 'Revisor')
    store.claim_invitations('reviewer', 'reviewer@example.com', True)
    store.review('reviewer', org, r, 'Aprobado', 'He revisado la evidencia adjunta')
    saved = store.reports('author', org, p)[0]
    assert store.reviews('author', org, r)[0]['digest'] == saved['digest']
    r2 = store.save_report('author', org, p, {'cost': 4})
    assert not store.reviews('author', org, r2)
    assert json.loads(store.reports('author', org, p)[0]['payload']) == {'cost': 4}


def test_pilot_quota_and_sql_parameters(store):
    org = store.create_organization('owner', 'Empresa')
    for title in ["Proyecto '); DROP TABLE ar_orgs; --", 'Segundo', 'Tercero']:
        store.create_project('owner', org, title)
    with pytest.raises(ValueError):store.create_project('owner', org, 'Cuarto')
    assert len(store.projects('owner', org)) == 3


def test_unknown_roles_fail_closed(store):
    org = store.create_organization('owner', 'Empresa')
    with pytest.raises(ValueError):store.invite('owner', org, 'person@example.com', 'root')
    with pytest.raises(ValueError):Store('sqlite:///unsafe')

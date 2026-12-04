import copy
import io
import json
import zipfile
from urllib.error import HTTPError
import pytest
from agent.scenario import profile_data,build_prompt,validate_bundle,verify_hypotheses,export_zip,case_csv
from agent.scenario_ui import local_example
from agent import gemini_client as client

PROFILE=dict(company='Empresa de prueba',sector='Telecomunicaciones',problem='Conectar sedes al menor costo',
             objective='Costo mínimo',constraints='Costos no negativos',use_cases='Sedes y enlaces',cost_unit='VES estimados')


def test_prompt_contract_and_profile_bounds():
    p=build_prompt(PROFILE)
    assert 'PERFIL_EMPRESA_JSON' in p and 'CONTRATO_JSON_SCHEMA' in p
    assert 'Prim' in p and 'sintéticos' in p
    with pytest.raises(ValueError):profile_data({**PROFILE,'company':''})
    with pytest.raises(ValueError):profile_data({**PROFILE,'problem':'x'*1801})


def test_valid_data_and_hypothesis_refutation():
    data=local_example();validate_bundle(data)
    result=verify_hypotheses(data)
    assert all(r['decision']=='Aceptado' for r in result['records'])
    data['hypotheses'][0]['expected']=6
    result=verify_hypotheses(data)
    assert result['records'][0]['decision']=='Rechazado'
    assert result['records'][0]['observed']==3


@pytest.mark.parametrize('mutation',[
    lambda d:d['cases'][0]['edges'][0].update(costo=-1),
    lambda d:d['cases'][0]['edges'][0].update(costo=float('nan')),
    lambda d:d['cases'][0]['edges'][0].update(destino='inexistente'),
    lambda d:d['cases'][0]['edges'][0].update(destino='Centro A'),
    lambda d:d['cases'][0]['edges'].append(copy.deepcopy(d['cases'][0]['edges'][0])),
    lambda d:d['cases'][1]['vertices'].__setitem__(0,'=HYPERLINK("bad")'),
    lambda d:d['cases'][1]['vertices'].append('Centro único'),
    lambda d:d['hypotheses'][0].update(property='execute_code'),
    lambda d:d['hypotheses'][0].update(expected=True),
    lambda d:d['cases'][1].update(id='../escape'),
    lambda d:d.update(supported=False),
])
def test_reject_untrusted_proposals(mutation):
    d=local_example();mutation(d)
    with pytest.raises(ValueError):validate_bundle(d)


def test_export_preserves_isolated_vertices_and_safe_names():
    data=local_example();package=export_zip(data,{'provider':'test'})
    with zipfile.ZipFile(io.BytesIO(package)) as z:
        assert json.loads(z.read('limite_vertices.json'))==['Centro único']
        assert z.read('limite.csv').decode().strip()=='origen,destino,costo'
        assert 'escenarios.json' in z.namelist()
    assert 'Centro A' in case_csv(data['cases'][0])


def test_unsupported_problem_does_not_load_cases():
    d=dict(supported=False,reason='Rutas mínimas requieren otro módulo',assumptions=[],limitations=[],cases=[],hypotheses=[])
    assert not validate_bundle(d)['supported']


class Response:
    def __init__(self,envelope):self.raw=json.dumps(envelope).encode()
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def read(self,n):return self.raw[:n]


@pytest.fixture
def reset_client():
    client._calls.clear();client._busy=False
    yield
    client._calls.clear();client._busy=False


def test_gemini_request_contract_and_secret_header(monkeypatch,reset_client):
    calls=[]
    def send(req,timeout):
        calls.append(req)
        assert timeout==45
        body=json.loads(req.data)
        assert body['generationConfig']['responseMimeType']=='application/json'
        assert 'responseJsonSchema' in body['generationConfig']
        assert req.get_header('X-goog-api-key')=='fake-key-for-tests'
        assert 'fake-key-for-tests' not in req.full_url
        return Response({'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':json.dumps(local_example())}]}}],
                         'modelVersion':'gemini-test','usageMetadata':{'totalTokenCount':20}})
    monkeypatch.setattr(client,'urlopen',send)
    proposal,meta=client.generate(build_prompt(PROFILE),'fake-key-for-tests',limit_per_hour=1)
    assert proposal['supported'] and meta['returned_model']=='gemini-test'
    assert 'fake-key-for-tests' not in json.dumps(meta)
    with pytest.raises(client.GeminiError,match='Límite'):client.generate('x','fake-key-for-tests',limit_per_hour=1)
    assert len(calls)==1


def test_provider_failure_is_sanitized_without_retry(monkeypatch,reset_client):
    def fail(*args,**kwargs):raise HTTPError('contains-secret',429,'secret',None,None)
    monkeypatch.setattr(client,'urlopen',fail)
    with pytest.raises(client.GeminiError,match='Cuota') as error:client.generate('prompt','fake-key-for-tests')
    assert 'secret' not in str(error.value)
    assert not client._busy


def test_truncated_model_output_is_not_accepted(monkeypatch,reset_client):
    monkeypatch.setattr(client,'urlopen',lambda *a,**k:Response({'candidates':[{'finishReason':'MAX_TOKENS','content':{'parts':[{'text':'{}'}]}}]}))
    with pytest.raises(client.GeminiError,match='no completó'):client.generate('prompt','fake-key-for-tests')


@pytest.mark.parametrize('reason',[
    'FREE_TIER_VERIFICATION_REQUIRED','SERVICE_DISABLED','API_KEY_SERVICE_BLOCKED',
    'API_KEY_HTTP_REFERRER_BLOCKED','API_KEY_IP_ADDRESS_BLOCKED','API_KEY_INVALID',
    'API_KEY_EXPIRED','CONSUMER_SUSPENDED',
])
def test_provider_diagnostic_never_exposes_secrets(reason):
    body={'error':{'message':'private-credential-do-not-display','details':[{'reason':reason,'metadata':{'key':'private-credential-do-not-display'}}]}}
    error=HTTPError('private-url',403,'private-message',None,io.BytesIO(json.dumps(body).encode()))
    result=client.provider_error(error)
    assert reason in result
    assert 'private' not in result


def test_provider_leak_notice_and_malformed_response_are_safe():
    body={'error':{'message':'Your API key SECRET was reported as leaked.'}}
    result=client.provider_error(HTTPError('url',403,'secret',None,io.BytesIO(json.dumps(body).encode())))
    assert 'filtrada' in result and 'SECRET' not in result
    for body in [b'not JSON SECRET',b'{"error":null}',b'x'*10001]:
        result=client.provider_error(HTTPError('url',403,'SECRET',None,io.BytesIO(body)))
        assert 'Acceso denegado' in result and 'SECRET' not in result


def test_unknown_provider_detail_redacts_key_links_and_metadata():
    secret='short-test-key'
    body={'error':{'message':f'Credential {secret}: user location is unavailable; https://example.test/?key={secret} owner@example.test',
                   'details':[{'reason':'UNKNOWN','metadata':{'credential':secret}}]}}
    result=client.provider_error(HTTPError('url',403,'secret',None,io.BytesIO(json.dumps(body).encode())),secret)
    assert 'user location is unavailable' in result
    assert secret not in result and 'https://' not in result and '@' not in result
    assert 'metadata' not in result and 'UNKNOWN' not in result

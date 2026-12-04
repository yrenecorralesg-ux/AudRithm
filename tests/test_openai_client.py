import json
from urllib.error import HTTPError
import pytest
from agent import openai_client as client
from agent.scenario_ui import local_example
from tests.test_scenario_generation import Response


@pytest.fixture(autouse=True)
def reset():
    client._calls.clear()
    client._busy = False
    yield
    client._calls.clear()
    client._busy = False


def envelope(data=None):
    return dict(status='completed', model='test-model', id='response-test', usage={'output_tokens': 100},
                output=[dict(type='message', content=[dict(type='output_text', text=json.dumps(data or local_example()))])])


def test_request_validation_trace_and_limit(monkeypatch):
    calls=[]
    def send(req, timeout):
        calls.append(req)
        body=json.loads(req.data)
        assert req.full_url == 'https://api.openai.com/v1/responses'
        assert req.get_header('Authorization') == 'Bearer fake-test-key'
        assert body['store'] is False and body['text']['format']['strict'] is True
        assert body['text']['format']['schema']['additionalProperties'] is False
        assert timeout == 60
        return Response(envelope())
    monkeypatch.setattr(client, 'urlopen', send)
    data, meta=client.generate('prompt', 'fake-test-key', limit_per_hour=1)
    assert data['supported'] and meta['provider']=='OpenAI GPT'
    assert 'fake-test-key' not in json.dumps(meta)
    with pytest.raises(client.OpenAIError, match='Límite'):
        client.generate('prompt', 'fake-test-key', limit_per_hour=1)
    assert len(calls)==1 and not client._busy


@pytest.mark.parametrize('response', [dict(status='incomplete'),
    dict(status='completed', output=[dict(type='message', content=[dict(type='refusal', refusal='private')])]),
    envelope({'supported': True})])
def test_reject_incomplete_refusal_invalid(monkeypatch,response):
    monkeypatch.setattr(client, 'urlopen', lambda *a,**k:Response(response))
    with pytest.raises(client.OpenAIError): client.generate('prompt','fake-test-key')
    assert not client._busy


@pytest.mark.parametrize('code',[400,401,403,404,429,500])
def test_errors_never_leak_or_retry(monkeypatch,code):
    calls=[]
    def fail(*a,**k):
        calls.append(1)
        raise HTTPError('secret-url',code,'private-key',None,None)
    monkeypatch.setattr(client,'urlopen',fail)
    with pytest.raises(client.OpenAIError) as error:client.generate('prompt','fake-test-key')
    assert 'secret-url' not in str(error.value) and 'private-key' not in str(error.value)
    assert len(calls)==1 and not client._busy

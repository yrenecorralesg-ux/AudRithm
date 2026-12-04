"""OpenAI Responses API con JSON Schema, sin almacenamiento ni reintentos."""
from collections import deque
import hashlib
import json
import re
import threading
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from .scenario import SCHEMA, validate_bundle
from .gemini_client import SYSTEM

DEFAULT_MODEL = 'gpt-6.2-sol'
_lock = threading.Lock()
_calls = {}
_busy = False


class OpenAIError(ValueError):
    pass


def request_body(prompt, model):
    return dict(model=model, store=False, instructions=SYSTEM, input=prompt,
                max_output_tokens=6000,
                text={'format': {'type': 'json_schema', 'name': 'audrithm_scenario',
                                 'strict': True, 'schema': SCHEMA}})


def provider_error(exc):
    # Nunca mostrar el cuerpo externo: podría contener credenciales o datos del perfil.
    return {400: 'OpenAI rechazó el modelo o el contrato JSON configurado.',
            401: 'OpenAI no reconoce la clave del servidor. Revisa los secretos de Streamlit.',
            403: 'OpenAI denegó el acceso. Revisa permisos del proyecto y disponibilidad regional.',
            404: 'El modelo de OpenAI no está disponible para esta cuenta.',
            429: 'OpenAI alcanzó una cuota o límite. Revisa saldo y límites del proyecto.'}.get(
                exc.code, 'OpenAI no está disponible temporalmente. Inténtalo después.')


def generate(prompt, key, model=DEFAULT_MODEL, limit_per_hour=12):
    if not isinstance(key, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{10,512}', key):
        raise OpenAIError('Falta configurar OPENAI_API_KEY en los secretos del servidor.')
    if not isinstance(model, str) or not re.fullmatch(r'gpt-[a-zA-Z0-9.-]{1,80}', model):
        raise OpenAIError('Modelo de OpenAI no válido.')
    if not isinstance(prompt, str) or len(prompt) > 20000:
        raise OpenAIError('Prompt fuera de límites.')
    global _busy
    fingerprint = hashlib.sha256(key.encode()).hexdigest()
    with _lock:
        history = _calls.setdefault(fingerprint, deque())
        while history and time.monotonic() - history[0] > 3600:
            history.popleft()
        if _busy:
            raise OpenAIError('Hay otra generación en curso. Inténtalo al terminar.')
        if len(history) >= max(1, min(int(limit_per_hour), 60)):
            raise OpenAIError('Límite de generaciones del servidor alcanzado para esta hora.')
        history.append(time.monotonic())
        _busy = True
    try:
        req = Request('https://api.openai.com/v1/responses',
                      data=json.dumps(request_body(prompt, model), allow_nan=False).encode(),
                      headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key},
                      method='POST')
        try:
            with urlopen(req, timeout=60) as response:
                raw = response.read(200001)
            if len(raw) > 200000:
                raise OpenAIError('La respuesta excedió el límite. Reduce el escenario.')
            envelope = json.loads(raw)
            if envelope.get('status') != 'completed':
                raise OpenAIError('OpenAI no completó la propuesta. No se cargó ningún dato.')
            parts = [part for item in envelope.get('output', []) if item.get('type') == 'message'
                     for part in item.get('content', [])]
            if any(p.get('type') == 'refusal' for p in parts):
                raise OpenAIError('OpenAI rechazó generar esta propuesta. Revisa el contexto.')
            text = ''.join(p.get('text', '') for p in parts if p.get('type') == 'output_text')
            proposal = validate_bundle(json.loads(text))
            return proposal, dict(provider='OpenAI GPT', requested_model=model,
                returned_model=envelope.get('model', model), response_id=envelope.get('id'),
                usage=envelope.get('usage', {}), prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                response_sha256=hashlib.sha256(text.encode()).hexdigest())
        except HTTPError as exc:
            raise OpenAIError(provider_error(exc)) from None
        except (URLError, TimeoutError, OSError):
            raise OpenAIError('No fue posible conectar con OpenAI dentro del tiempo permitido.') from None
        except (ValueError, IndexError, KeyError, TypeError, AttributeError, UnicodeError) as exc:
            if isinstance(exc, OpenAIError):
                raise
            raise OpenAIError('OpenAI devolvió una propuesta incompleta o inválida. No se cargó el escenario.') from None
    finally:
        with _lock:
            _busy = False

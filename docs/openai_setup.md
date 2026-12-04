# OpenAI en AudRithm

En Streamlit Community Cloud → aplicación AudRithm → Settings → Secrets,
añade estos bloques, conservando los demás secretos. Nunca guardes una clave real en Git.

```toml
[ai]
provider = "openai"

[openai]
enabled = true
api_key = "REEMPLAZAR_PRIVADAMENTE"
model = "gpt-6.2-sol"
max_calls_per_hour = 12
```

Guardar y reiniciar si Streamlit lo solicita. La pantalla debe mostrar OpenAI GPT
y el botón «Generar hipótesis y datos con GPT». El proveedor Gemini se conserva
y solo se utiliza si se selecciona explícitamente; no hay fallback silencioso.

La cuenta API necesita acceso al modelo, saldo y permisos de Responses API.
El pago y la habilitación de la cuenta corresponden al propietario.
No se activa facturación desde AudRithm. Uso desde países admitidos por OpenAI.

La llamada usa Responses API, JSON Schema estricto, store=false, hasta 6000 tokens
de salida y 60 segundos. No hay herramientas, ejecución de código ni reintentos
automáticos. Límite por proceso/clave de 12 intentos por hora y 30 segundos entre
solicitudes por sesión; no representa un límite monetario global de facturación.

Prueba manual: describir empresa → preparar prompt → consentimiento explícito a
OpenAI → generar → revisar origen y modelo → verificar hipótesis → revisar datos →
confirmar carga → comparar alternativas. Una hipótesis incorrecta debe conservarse
como rechazada, nunca corregirse silenciosamente. Exportar respuesta/trazabilidad
y CSV. Hasta realizar esta prueba con una clave habilitada, la conexión real queda
pendiente; las pruebas automatizadas usan respuestas simuladas.

Referencia: https://developers.openai.com/api/docs/guides/structured-outputs

# Configuración empresarial y Gemini

## Qué incluye

En el menú **Configurar escenario con IA**, registrar empresa, sector, problemática,
objetivo, restricciones, casos de uso y unidad de costo. El sector es genérico;
el contrato ejecutable de esta versión es Prim/Kruskal para grafos no dirigidos
de costo no negativo. Problemas de rutas, capacidad u otros dominios deben
declararse no compatibles, sin inventar implementaciones.

El prompt se puede consultar y descargar. Gemini propone tres casos (normal,
límite y adverso) y hasta nueve hipótesis estructuradas. Los resultados esperados
son afirmaciones de IA pendientes de verificación, no certificados.

AudRithm valida JSON, tipos, límites, aristas y nombres seguros para CSV. El usuario
revisa y puede editar costos/conexiones. **Verificar hipótesis** contrasta propiedades
declaradas con motores y validadores independientes. Solo se verifica el campo
property/expected para esa entrada, no toda la prosa del modelo.

**Confirmar y cargar escenario** crea CSV en memoria de la sesión y lo utiliza en
Redes. Se exportan también los vértices en JSON para conservar instalaciones
aisladas (un CSV de aristas vacío no las representa). El paquete ZIP incluye los
tres CSV, JSON completo y trazabilidad. No se sobrescribe data/red_municipal.csv
ni se guardan datos de una empresa en archivos globales del servidor público.

La auditoría puede seleccionar **Casos del escenario configurado**: ejecuta motores
y mutantes sobre los casos confirmados y adjunta la verificación separada de las
hipótesis del configurador. El banco conserva sus hipótesis programáticas.

## Activar Gemini para una prueba

1. Entrar en https://aistudio.google.com/apikey con una cuenta propia. Revisar y
   aceptar personalmente las condiciones que Google presente. Crear o seleccionar
   un proyecto y obtener una clave API. Verificar que el proyecto esté en Free Tier
   y que el modelo elegido disponga de cuota gratuita. No es lo mismo que una
   suscripción al chat de Gemini.
2. En Streamlit Community Cloud, administrar AudRithm, abrir **Settings > Secrets**.
   Agregar únicamente el bloque siguiente, conservando otros secretos existentes:

```toml
[gemini]
enabled = true
api_key = "PEGAR_LA_CLAVE_EN_ESTE_CAMPO_PRIVADO"
model = "gemini-2.5-flash-lite"
max_calls_per_hour = 12
```

3. Guardar los secretos y reiniciar la aplicación si Streamlit lo solicita. La clave
   no va en GitHub, capturas, formularios públicos ni el chat. No subir la plantilla
   completa con valores OIDC ficticios: esa configuración es independiente.
4. Ingresar a AudRithm, abrir **Configurar escenario con IA**, completar el contexto,
   pulsar **Preparar prompt**, revisar el envío, marcar autorización y pulsar
   **Generar hipótesis y datos con Gemini**.
5. Revisar supuestos, hipótesis y tabla. Pulsar **Verificar hipótesis**, revisar los
   resultados y luego confirmar la carga del caso. En Redes, seleccionar **Ambos**
   y comparar. La unidad es la indicada por el usuario, no siempre USD.

Sin clave funciona **Probar el flujo con ejemplo local (sin IA)**, identificado
expresamente. No se etiqueta ese ejemplo como respuesta de Gemini. No hay
reintentos automáticos ni sustitución silenciosa por datos de ejemplo ante errores.

## Cuotas, privacidad y costo

Google ofrece un nivel gratuito para ciertos modelos y límites por proyecto.
La aplicación no puede convertir un proyecto facturado en gratuito ni garantizar
que una llamada sea gratis. Verificar plan, modelo y cuotas en AI Studio. No es
necesario activar facturación para probar cuando el proyecto dispone de Free Tier;
si la cuenta no es elegible, resolverlo con Google antes de habilitar pagos.

Esta integración fija un máximo configurable de 12 intentos/hora por clave y
proceso, una generación simultánea y 30 segundos entre solicitudes por sesión.
Los límites se reinician al reiniciar el proceso y no sustituyen las cuotas del
proveedor. Un servidor replicado necesita limitación distribuida antes de vender.
No se usan herramientas de búsqueda, ejecución de código, grounding ni agentes
pagados. El presupuesto de salida es 6000 tokens y el timeout 45 segundos.

En el nivel gratuito Google puede usar entradas/salidas para mejorar productos.
Usar perfiles públicos o sintéticos, sin datos de clientes ni documentos laborales
confidenciales. El checkbox autoriza explícitamente el envío del perfil y prompt.
La clave solo viaja en cabecera HTTPS a generativelanguage.googleapis.com.

Errores: 403 revisar clave/proyecto/región, 404 revisar modelo, 429 cuota agotada.
No se muestran cuerpos de error del proveedor ni secretos. Respuestas truncadas o
fuera del contrato no se cargan. Ajustar la clave o modelo en Secrets, no en código.

## Evidencia y límites

Descargas: prompt, propuesta original y metadatos (modelo solicitado/devuelto,
fecha, ID cuando está disponible, uso de tokens y hashes), CSV revisado y paquete
completo. Las ediciones se distinguen mediante hash y quedan pendientes de nueva
comprobación; el permiso de carga se vincula a la versión y caso revisados.

Las pruebas automatizadas usan respuestas HTTP simuladas y comprueban rechazo,
cuotas, cabecera de clave, CSV, aislados, hipótesis falsas y recorrido completo.
Sin clave del propietario no se ha probado una llamada real a Gemini. El modelo
no es determinista: para reproducir la evaluación conservar la respuesta y CSV
exactos, no solo el prompt. El usuario debe descargar la evidencia antes de cerrar
sesión; no se ha activado la persistencia comercial.

Fuentes consultadas el 3 de diciembre de 2026:
- https://aistudio.google.com/docs/api-key
- https://aistudio.google.com/docs/pricing#gemini-2.5-flash-lite
- https://aistudio.google.com/docs/available-regions (incluye Venezuela)
- https://aistudio.google.com/docs/structured-output
- https://aistudio.google.com/api-reference/generate-content

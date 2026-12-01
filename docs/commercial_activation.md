# Activación comercial · Venezuela / VES

## Estado de esta entrega

La aplicación pública sigue siendo una demostración. Los roles seleccionables
en la demo no autentican a nadie. Los proyectos demo viven solo en la sesión.
El espacio privado no abre si faltan OIDC o PostgreSQL. No hay pagos activos.

Implementado en commercial/store.py: empresas, membresías, invitaciones por
correo verificado, autorización por empresa en cada operación, tres proyectos
por piloto, 30 versiones de evidencia, SHA-256 por versión, revisión por persona
distinta del autor y registro de eventos. Sin edición de versiones existentes.
Los límites son de almacenamiento; aún no hay cuotas de cómputo comerciales.

## Servicios que debe configurar el propietario

1. Registrar una aplicación OIDC en el proveedor elegido. Usar callback exacto
   https://audrithm.streamlit.app/oauth2callback. Registro, contraseña, recuperación,
   MFA y políticas de sesión corresponden al proveedor. No se guardan contraseñas.
2. Contratar o provisionar PostgreSQL externo con TLS y copias de seguridad.
   Crear el esquema con scripts/init_commercial_db.py desde un entorno de
   administración que tenga AUDRITHM_DATABASE_URL. Usar una cuenta de ejecución
   con permisos mínimos de SELECT/INSERT/UPDATE/DELETE sobre ar_*, sin DDL.
3. Completar .streamlit/secrets.example.toml en Settings > Secrets, nunca en Git.
   issuer debe coincidir exactamente con el claim iss. No exponer tokens.
4. Verificar login y logout, identidad expirada, correo no verificado y dos
   empresas diferentes. Las pruebas SQL locales usan SQLite; no sustituyen
   una prueba real de PostgreSQL ni del proveedor OIDC. La demo no usa SQLite.
5. Probar invitaciones: se registran en servidor y se consumen con correo OIDC
   verificado. El administrador comparte la URL de la aplicación; no hay envío
   de correo automatizado, caducidad ni gestión de bajas en esta entrega.

El acceso privado usa identidad derivada de emisor y subject OIDC. Los roles
se consultan en la base de datos; no se toman de selectores ni de parámetros URL.
Los módulos académicos continúan como laboratorio público de sesión, separados
del archivo privado. Solo un miembro autorizado puede guardar evidencia privada.

## Comercialización y cobro

Mercado: Venezuela. Moneda de oferta: VES. Planes propuestos: Piloto (por proyecto),
Equipo (mensual por organización), Empresa (anual con condiciones acordadas).
Precios sin fijar: requieren validar costos y disposición de pago. La solicitud
de piloto se descarga como borrador, no se transmite a un equipo comercial.

Pendiente seleccionar banco/pasarela que admita al comerciante y VES; definir
facturación, impuestos, términos, cancelaciones y tratamiento de datos con
asesoría local. No se ha afirmado compatibilidad con Stripe ni otro proveedor.
La futura activación de planes debe provenir de un webhook firmado, validado,
idempotente y conciliado con proveedor; nunca de la vuelta del navegador o del
botón de un usuario. Las revisiones no se cobran según el resultado aceptado.

## Antes de tratarlo como servicio comercial de producción

- Probar OIDC y PostgreSQL reales; auditoría externa de controles por empresa.
- Gestión de altas, bajas, revocaciones, invitaciones con vencimiento y SSO/MFA.
- Cola durable y workers con límites de CPU/memoria/tiempo, cuotas y concurrencia.
- Copias/restauraciones probadas, monitorización, retención y eliminación.
- Aislamiento de sistema operativo y red si se incorpora código de terceros.
- Pasarela/facturación, condiciones y soporte acordados; ensayo de carga.

No se ejecuta código arbitrario subido. La venv y subprocess -I no son un sandbox
de seguridad. No introducir datos confidenciales en el laboratorio público.

Referencias de implementación: https://docs.streamlit.io/develop/api-reference/user/st.login
y https://www.psycopg.org/psycopg3/docs/basic/params.html

## Acceso para la presentación

La entrada pública muestra un formulario de demostración. Cuenta:
`analista@jecanira.example`, contraseña pública `AudRithm2026!`.
JECANIRA C.A. se utiliza como empresa de referencia del escenario; no se afirma
que sea una cuenta oficial, cliente o patrocinador. El dominio .example no envía
correo. No reutilizar estas credenciales en servicios reales.

Tras ingresar se carga el proyecto Ciudad Guayana y se calculan de nuevo las
mediciones: 12 instalaciones, 22 conexiones, presupuesto de cobertura 118,
óptimo 92 y reducción potencial 26 (22,03 %), en miles USD estimados. No se usa
la base privada ni se llama al proveedor de identidad. Logout elimina el estado
de sesión. Es una navegación demostrativa; el acceso real sigue requiriendo OIDC.

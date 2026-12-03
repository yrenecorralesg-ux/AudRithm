# Procedencia e integración

AudRithm es el repositorio principal, base f4a21cf. Rama local:
feature/audrithm-enterprise-integration. La integración se publicó en main; el clon de cierre verificó f412d128188f5681d6da68cd633a443969b607b9.

Fuente de redes: Joha0012/Bitacora-2-Arbol-de-expansion-minima-Prim-y-Kruskal,
commit bee5cb7c75b9bc2a6d222933893db74f34a48f56. Se copiaron sin modificaciones
grafo.py, prim.py, kruskal.py, union_find.py, mst_algorithms.py y planificador.py
a src/, junto con las tres suites originales, data/red_municipal.csv y el informe
docs/Equipo_5_Bitacora2.md. Se conservan sus encabezados y atribuciones originales.
Los nombres allí declarados no acreditan contribuciones nuevas a esta integración.

algorithms/graphs.py adapta Prim a componentes sin sustituir su implementación.
La representación heredada admite multiaristas y conserva el menor peso; la
fachada de entrada rechaza lazos, costos no finitos/negativos e índices inválidos.
El modelo de costos no negativos conserva el contrato original; MST en general
puede admitir pesos negativos, pero este aplicativo no los ofrece.

El escenario municipal de Ciudad Guayana mantiene exactamente los datos originales.
Se trata como escenario académico ilustrativo, no como cotización ni inventario
eléctrico verificado. Los nombres geográficos no convierten los pesos en datos reales.

AudRithm-integrado-prototipo.zip se inspeccionó como referencia, sin adoptar sus
resultados como evidencia. Se detectó un M03 que cortaba una salida ya calculada,
un log sobrescrito y componentes del agente mezclados. Se implementaron módulos
separados y mutaciones reales de lógica. No se añadió Tkinter ni servidor_web.py:
una sola entrada Streamlit integra servicios y conserva la lógica de planificador.

La versión original de app.py queda preservada por Git y sus vistas se encapsulan
en legacy_views.py. No se eliminan los archivos de bitácoras, datos o resultados
anteriores. Evidencias nuevas se guardan por separado en logs/ y experiments/.

Aceptación académica: guía oficial Proyecto_Integrador_Agente_Auditoria_Guia_Corregida.pdf,
suministrada por el usuario, leída íntegramente (7 páginas). Se conserva su hash
en logs/input_manifest.json para identificar la versión usada sin duplicar su publicación.

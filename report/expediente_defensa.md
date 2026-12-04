# AudRithm · Equipo 5 · Identificación y alcance

Entrega de revisión para la defensa del 04-12-2026. Repositorio: https://github.com/yrenecorralesg-ux/AudRithm. Aplicación: https://audrithm.streamlit.app/. El anexo de reproducción identifica el commit ejecutado; esta revisión documental añade material posterior a ese commit.

Responsabilidades declaradas por el equipo el 03-12-2026: Yrene Corrales, arquitectura y diseño; David González, diseño de pruebas y mutantes; Johana Carvajal, diseño de carga CSV; Bryan Salazar, diseño comercial; José Ortiz, hipótesis. Disponibilidad de IA declarada: categoría A. La equivalencia normativa de esa categoría corresponde a la guía/docente; no se deduce de disponer de una API. La declaración no sustituye la defensa individual ni prueba por sí sola la autoría de cada commit.

Línea: árbol de expansión mínima, Prim y Kruskal con Union-Find. Auditoría profunda: selección de aristas y costo del bosque mínimo, porque una salida conectada puede ser más cara de lo necesario. Se conserva Kadane/fuerza bruta como módulo de Bitácora 1; no se confunde su análisis con el de redes.

Contexto: escenario de evaluación para JECANIRA C.A., Ciudad Guayana. Se comparan un plan conectado de referencia y un bosque mínimo sobre la misma red y costos. El aplicativo apoya decisiones; no dimensiona capacidad eléctrica, redundancia, seguridad industrial ni permisos. Los costos son estimaciones del escenario, no un presupuesto contratado ni ahorro contable realizado.

Entrada: grafo no dirigido, vértices enteros 0..n-1, n entre 0 y 300, máximo 10 000 conexiones, sin lazos y pesos numéricos finitos no negativos. Salida: aristas, costo, tiempos observados y certificados; para c componentes debe haber n-c aristas. Los empates pueden producir distintas selecciones con igual costo. En importaciones se revisa el contrato de duplicados y etiquetas antes de confirmar.

Alcance comercial: MVP de auditoría y demostración. Sesión empresarial de prueba y roles preparados; identidad real y persistencia privada requieren proveedor OIDC y PostgreSQL configurados. No se declara multitenencia privada operativa por existir la pantalla de login.

---
# Arquitectura y dos ciclos verificables

Generador: agent/generator.py propone una afirmación refutable por caso y variante. Ejecutor: agent/executor.py lanza código local de una lista fija con JSON, Python -I, entorno reducido y límite de tiempo. Evaluador: agent/evaluator.py consulta validadores separados. Orquestador: agent/orchestrator.py registra observación, decisión y eventual sustitución. Juicio humano: revisar supuestos, certificados y pertinencia empresarial; no lo reemplaza la decisión automática.

Flujo: cargar datos → proponer → ejecutar → comprobar integridad → comprobar optimalidad → aceptar o rechazar → sustituir variante rechazada → revalidar → registrar → revisión humana. La animación de Inicio explica este flujo; los JSON/CSV aportan la evidencia ejecutada.

Se ejecutan dos ciclos sobre cinco casos (triángulo, peso cero, puente, desconectado y empates) y ocho variantes (dos motores y seis mutantes): 2 × 5 × 8 = 80 registros. Parada: completar ese presupuesto finito. No se afirma que el sistema aprenda ni converja a correctitud universal. La sustitución usa un motor revisado, no modifica código automáticamente.

Caso manual: triángulo con aristas (0,1,1), (1,2,2), (0,2,4). El óptimo es 1+2=3. M01 ordena de mayor a menor, elige 4+2=6 y mantiene un árbol válido: pasa integridad, falla optimalidad. La corrección lo sustituye por Kruskal y obtiene 3. Los dos ciclos y sus IDs están en latest_audit.json y detection_matrix.csv.

Registro: logs/audit.jsonl agrega un informe completo por línea; latest_audit.json es la última ejecución y detection_matrix.csv su vista tabular. run_id une los artefactos. Las descargas de una sesión web no equivalen a persistencia global de cada auditoría de usuarios.

Gemini es opcional: perfil empresarial → prompt revisable → JSON estructurado → validación de esquema y de hipótesis numéricas → edición y aprobación humana → CSV por caso. La evidencia disponible verifica el cliente con HTTP simulado y el ejemplo local. Una llamada real queda pendiente de clave del propietario; no se atribuye a Gemini una salida no obtenida del proveedor.

---
# Correctitud: invariante y tres momentos

Prim. Sea S el conjunto de vértices incorporados de la componente y F el conjunto de aristas elegidas. Invariante: F es un árbol sobre S y existe un árbol de expansión mínima T* de esa componente tal que F está contenido en T*. Para cada v fuera de S, clave[v] es el menor peso de una arista desde S hacia v (infinito si no existe), con padre correspondiente; el heap conserva una entrada vigente para cada clave finita, además de entradas obsoletas.

Inicialización: con la raíz sola, F vacío se extiende a cualquier MST. Después de explorar la raíz quedan establecidas las claves. Antes de extraer la primera raíz se trata su clave cero como caso inicial especial. Mantenimiento: se descartan entradas de vértices ya incorporados. La menor entrada vigente elige una arista mínima del corte (S, V-S). Si no está en T*, agregarla crea un ciclo; una arista de ese ciclo cruza el mismo corte y pesa al menos lo mismo. Intercambiarla conserva costo mínimo y todas las aristas previas de F. Se incorpora el vértice y se actualizan claves y padres.

Terminación: cada incorporación reduce el número de vértices pendientes; cada inserción del heap proviene de una exploración de adyacencia finita y cada extracción elimina una entrada. Al agotarse el heap se cubre la componente alcanzable. F tiene |S|-1 aristas y, por extendibilidad, es un MST. prim_forest repite por componente; la unión es un bosque mínimo con n-c aristas.

Kruskal. Invariante: F es un bosque contenido en algún bosque mínimo y Union-Find representa exactamente sus componentes. Inicialización: F vacío y conjuntos unitarios. Mantenimiento: una arista con extremos ya unidos crearía ciclo y se omite; en otro caso es una arista mínima disponible que cruza el corte de una componente de F. El intercambio con un óptimo que contiene F conserva extendibilidad. Union-Find y F se actualizan juntos.

Terminación: se procesa una lista finita de E aristas, o se alcanzan n-1 en el caso conectado. Si quedan componentes distintas conectables existiría una arista que debió unirse al procesarla; contradicción. F conecta cada componente original, tiene n-c aristas y es mínimo por el invariante. Para n=0 la salida vacía cumple el contrato.

Certificado: en un bosque estructuralmente válido, para cada arista externa e, su peso debe ser al menos el máximo del camino único entre sus extremos. De lo contrario un intercambio reduce el costo. Recíprocamente esta condición garantiza que cada arista elegida es mínima en su corte fundamental y el bosque es mínimo. La implementación compara flotantes con tolerancia 1e-12; la proposición matemática usa pesos exactos. El equipo debe reconstruir y defender estos argumentos; el texto asistido no prueba comprensión individual.

---
# Costo y diferencia entre motor y auditoría

Modelo: RAM con pesos y comparaciones de costo acotado. V vértices, E aristas no dirigidas, c componentes. La cuenta de operaciones no predice por sí sola microsegundos ni incluye generación, validación, interfaz o proceso hijo.

Prim perezoso: exploraciones de adyacencia suman Σv grado(v)=2E. Hay como máximo E mejoras de clave y c inserciones de raíz en el conjunto de componentes; las entradas obsoletas también se extraen. Definiendo Q=E+c, el número de comparaciones de heap se acota conservadoramente por 4Q·ceil(log2(Q+1))+4Q: cada push usa a lo sumo altura+1 y cada pop a lo sumo 2·altura+2, redondeando al alza. Son constantes explícitas de ese conteo, no de todo CPython. El adaptador reserva arreglos de longitud V por componente: O(cV), además de recorrer componentes. Tiempo O(cV+V+E log(E+V+1)); espacio O(V+E).

Kruskal: extraer adyacencias implica Σv grado(v)=2E; ordenar la lista cuesta O(E log(E+1)) comparaciones; por arista se realizan dos búsquedas y como máximo una unión. Compresión de caminos y unión por rango dan O((V+E)·α(V)) amortizado para Union-Find. Cota conjunta O(V+E log(E+1)+(V+E)·α(V)); espacio O(V+E). El orden inicial puede beneficiar a Timsort; no se supone igual tiempo para toda entrada ni se identifica un promedio sin distribución.

Bitácora 1: Kadane efectúa K(n)=n-1 extensiones; para n≥2, n/2 ≤ K(n) ≤ n (c=1, n0=2 para O(n)). Fuerza bruta acumulativa evalúa B(n)=Σ[l=0..n-1](n-l)=n(n+1)/2; para n≥1, n²/2 ≤ B(n) ≤ n² (c=1, n0=1). Estas cotas se refieren a las operaciones dominantes definidas. docs/complexity.md amplía los supuestos.

Validadores: DFS propio comprueba estructura independientemente de Union-Find. Buscar caminos repetidamente puede costar O(VE) en una salida bosque; el certificado comprueba aristas externas con caminos de hasta V vértices y añade la referencia NetworkX. No se oculta ese costo dentro del tiempo del motor. La auditoría completa tarda más que resolver un MST.

El rendimiento depende de densidad, empates y orden, además de V. Por eso los experimentos separan familias y conservan E. Una curva finita es evidencia empírica compatible o incompatible en el rango medido; no demuestra por sí sola una cota asintótica.

---
# Validadores, propiedades y mutantes

Integridad, validators/mst.py::integrity: extremos, existencia y peso original, duplicados, ausencia de ciclos, partición de componentes y n-c aristas. Seis negativas alteran cobertura, ciclo, duplicado invertido, peso, extremo y lazo/arista inexistente. Optimalidad: costo declarado, certificado de ciclo y costo independiente; cinco negativas incluyen dos árboles caros y tres costos declarados alterados, incluso NaN. Las salidas de estas cinco conservan integridad para aislar el segundo validador.

tests/test_audit_enterprise.py registra esos negativos, positivos vacíos, unitarios, aislados, desconectados y empates. Hypothesis genera 60 ejemplos deterministas de grafos de 0..8 vértices, costos enteros 0..30 y posibles desconexiones. Propiedad: ambos motores producen bosque íntegro y costo mínimo independiente. NetworkX 3.4.2 usa Boruvka si todos los pesos difieren y Kruskal si hay empates; es otra implementación, no otra teoría infalible. Se comparan costos y certificados, no igualdad literal de aristas.

Banco en mutants/mst.py, identificado por commit y hash fuente del anexo: M01 Kruskal descendente; M02 omite control de ciclos; M03 Prim termina antes del último vértice; M04 descarta peso cero; M05 excluye la última arista ordenada; M06 Prim excluye vecinos con índice 0. M05 y M06 son defectos sutiles de frontera. Cada mutante tiene al menos un caso detector; el anexo banco_mutantes.md enlaza entrada y resultado observado.

VP significa mutante sembrado rechazado; FN, mutante aceptado en esa instancia; VN, motor base aceptado; FP, motor base rechazado. Un FN puede corresponder a una entrada que no activa el defecto y cuya salida es correcta: no equivale automáticamente a un fallo del validador. Los errores/timeout se clasifican como “Sin evidencia”, no se convierten en aceptación.

La suite XML prueba los veredictos esperados y la matriz conserva entradas, salidas y certificados de las ejecuciones de auditoría. Una prueba parametrizada aparece con su ID completo en tests.xml. La cobertura de líneas no se ha medido; no se declara 100% de cobertura por tener todos los casos verdes.

---
# Experimento, resultado empresarial y límites

experiments/enterprise.py mide cinco tamaños duplicados 8,16,32,64,128; cinco repeticiones y tres familias: aleatoria conectada, cadena y densa con empates. Dos motores producen 150 observaciones. Semilla base 20261201; cada fila conserva la derivada. Hay calentamiento y orden alternado. Se cronometra solo la función con perf_counter_ns; generación y validación quedan fuera. summary.csv incluye mediana, mínimo, máximo, desviación y cuartiles; performance.png deriva de raw.csv. No extrapolar a producción desde una máquina ni llamar repetición idéntica a grafos distintos de una misma familia.

La Bitácora 1 conserva su experimento de seis tamaños y razones T(2n)/T(n), con escalas normal y log-log en results/. La medición preliminar de redes tiene cinco tamaños; no se declara que cumpla el criterio de seis tamaños de la Bitácora 1, que corresponde al experimento de secuencias.

Caso empresarial precargado: 12 nodos y 22 conexiones posibles. El plan conectado de referencia usa 11 aristas y cuesta 118 unidades de miles USD; el MST cuesta 92. Diferencia estimada: 26, equivalente a 22,03% frente al plan de referencia. Ambos planes se validan sobre el mismo grafo. Se demuestra reducción de costo del plan, no ingreso facturado ni ahorro por comparar segundos. Ambos motores correctos deben obtener igual costo óptimo; el tiempo puede diferir y se informa por medición.

Compradores potenciales: contratistas de redes e ingeniería, consultoras, universidades y equipos internos de QA. Integración prevista: CSV/JSON con sistemas de proyectos y presupuestos; API y ERP requieren desarrollo y acuerdos de datos. La carga asistida por Gemini propone datos sintéticos y expectativas para revisión, no convierte información insuficiente en una cotización real.

Costos privados del modelo comercial actualizado: Básico US$20 por empresa/mes (Bs 18.700) y Avanzado US$50 por empresa/mes (Bs 46.750), con licitaciones y PDF. Tarifa profesional adicional US$5/h = Bs 4.675/h. Tasa de referencia aportada por la usuaria: Bs 935/USD, editable y no oficial en tiempo real. Ejemplo: 48 h cuestan US$240 = Bs 224.400. Suscripción y horas se cotizan por separado. Son precios propuestos para exposición, sin cobros activos. IA externa, infraestructura dedicada, integraciones e impuestos se cotizan aparte.

Conclusión técnica sometida a revisión: el banco produce evidencia reproducible de detección de errores sembrados y de sustitución verificada; no demuestra ausencia universal de defectos. La demostración matemática explica el algoritmo bajo sus supuestos. El ahorro empresarial depende de la calidad y pertinencia de los costos ingresados. El juicio crítico y la aprobación final corresponden a los integrantes.

---
# Transparencia de IA, aislamiento y cierre humano

Asistencia: Codex durante arquitectura, código, pruebas, documentación y preparación de materiales; el identificador exacto de modelo/compilación de esta intervención no está expuesto de forma verificable. Prompts y salidas relevantes se trazan en docs/user_request.txt, docs/ai_usage.md y logs/ai_usage.jsonl. Gemini 2.5 Flash Lite está configurado como opción, no consta llamada real en esta revisión. El ejemplo local está identificado como tal.

Semáforo operativo para revisión del equipo: VERDE, automatización de exportaciones y comprobaciones reproducibles; ÁMBAR, propuestas de hipótesis, datos, código y argumentos asistidos que necesitan revisión; ROJO, presentar autoría, aprobación, pruebas o resultados no realizados, o delegar juicio crítico no permitido por la asignación. La clasificación institucional debe ser ratificada por el equipo/docente.

Afirmación refutada real: el generador programático afirma que M01 cumple integridad y optimalidad en el triángulo. El resultado cuesta 6; certificado y NetworkX dan óptimo 3. Se rechaza y sustituye por Kruskal. logs/refuted_generator_claim.json conserva contexto y comprobación. No es un error espontáneo de un LLM: la rúbrica permite una afirmación del generador programático. Reflexión propuesta: una salida plausible y estructuralmente válida puede ser subóptima; el equipo debe redactar y defender su propia valoración.

Aislamiento actual comprobado: venv nuevo y subprocess -I, lista de variantes fija, límites de entrada y timeout, sin heredar claves mediante el entorno del ejecutor. Falta prueba de bloqueo de red de SO. Dockerfile.audit y scripts/run_isolated.py preparan ejecución sin red, usuario no root y restricciones; Docker local no tenía motor activo. docs/aislamiento.md explica cómo generar inspect y sondeo. No se declara ejecutada esa receta.

Para cerrar: equipo revisa demostración y conclusión, confirma comprensión y aportes individuales, verifica categoría IA A con la docente; ejecuta contenedor si el aislamiento de SO es obligatorio; configura clave privada si mostrará Gemini en vivo; ensaya defensa y graba respaldo. La etiqueta v1.0-final se reserva para el estado efectivamente aprobado. v0.1-parte1 ya existe; esta entrega conserva trazabilidad sin inventar la aprobación humana.

Reproducción principal en Windows: git clone del repositorio, entrar a la carpeta y ejecutar .\run_all.ps1. En Linux: bash run_all.sh. Para UI: .venv\Scripts\python.exe scripts/check_enterprise.py. El anexo evidencia_clon_limpio.md conserva comando, commit, estado inicial y resultados. Los artefactos generados cambian archivos versionados; un árbol posterior “dirty” por evidencia no significa que el código se haya alterado antes de probar.

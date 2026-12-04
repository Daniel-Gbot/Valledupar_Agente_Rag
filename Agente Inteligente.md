# Desarrollo de un agente inteligente basado en recuperación de información y generación de texto mediante un modelo de lenguaje, orientado a la consulta de información cultural y turística de Valledupar.




## 1. Introducción

El desarrollo reciente de los modelos de lenguaje de gran escala (Large Language Models, LLM) ha cambiado la forma en que los sistemas informáticos pueden procesar y generar lenguaje natural. Estos modelos pueden entender preguntas hechas por los usuarios y dar respuestas coherentes. Esto ha permitido que se usen en asistentes virtuales, sistemas de consulta y aplicaciones de interacción entre personas y computadoras. Sin embargo, los modelos de lenguaje tienen límites relacionados con la actualización de su conocimiento, el acceso a información específica de un área y la posibilidad de dar respuestas que no están respaldadas por fuentes verificables [1].

Una de las estrategias propuestas para tratar estas limitaciones es la Generación Aumentada por Recuperación (Retrieval-Augmented Generation, RAG). Este enfoque une un modelo generativo con mecanismos que recuperan información de una fuente externa. Así, cuando el usuario hace una consulta, el sistema puede buscar información relevante en una base de conocimiento y usarla como contexto para crear una respuesta. Lewis et al. presentaron uno de los trabajos más importantes sobre RAG. Mostraron que juntar memoria paramétrica y memoria externa ayuda a que los modelos rindan mejor en tareas que necesitan conocimiento específico [1].

Las investigaciones posteriores han confirmado que RAG es una opción para ampliar las capacidades de los modelos de lenguaje. Las revisiones recientes muestran que estos sistemas permiten agregar información externa y actualizable. Así, ayudan a reducir algunas de las limitaciones del conocimiento fijo de los LLM y ofrecen formas de trabajar con información específica de distintos campos [2], [3]. Por eso, la recuperación aumentada es una opción especialmente útil para crear agentes inteligentes que tengan que responder preguntas a partir de un conjunto de documentos elegido antes.

En este contexto, este proyecto propone crear un agente inteligente que combine recuperación de información y generación de texto usando un modelo de lenguaje. El objetivo es responder preguntas sobre información cultural, histórica y turística. El sistema se enfocará en la ciudad de Valledupar y usará una base de conocimiento formada por fuentes seleccionadas, como documentos, archivos PDF, contenidos informativos y otras fuentes locales. El agente tendrá que buscar la información relevante para cada consulta y usarla como contexto para generar respuestas en lenguaje natural.

Como ejemplo de uso, el sistema estará vinculado con la empresa Klarens y tomará como referencia el avión de helado que está en el Parque de la Provincia de Valledupar. Sin embargo, Klarens y el turismo de la ciudad forman sobre todo el entorno donde se probará la tecnología. El enfoque principal del proyecto está en el diseño y funcionamiento del agente inteligente, especialmente en cómo recupera información y genera respuestas.


## 2. Estado del Arte

### 2.1 Modelos de lenguaje y generación de texto

Los modelos de lenguaje de gran escala (LLM) permiten construir aplicaciones conversacionales capaces de seguir instrucciones y generar respuestas en lenguaje natural. Sin embargo, su conocimiento puede estar desactualizado, no incluir información local específica y producir afirmaciones que no estén respaldadas por fuentes verificables [1], [2]. Estas limitaciones motivan el uso de mecanismos que conecten la generación con información documental.

### 2.2 Generación aumentada por recuperación

Lewis et al. describen RAG como la combinación de memoria paramétrica, representada por el modelo generativo, y memoria no paramétrica, representada por un índice externo [1]. El sistema recibe una consulta, recupera fragmentos relevantes de una colección documental y los entrega al LLM para generar una respuesta. Así, el conocimiento puede actualizarse al modificar la colección, sin volver a entrenar el modelo [1], [3].

Las revisiones posteriores organizan la evolución de RAG en enfoques básicos, avanzados y modulares. Entre las técnicas estudiadas se encuentran la preparación estructurada de documentos, la segmentación, la búsqueda híbrida, la expansión de consultas, el reordenamiento de resultados y la incorporación de contexto [2], [3], [7]. Su utilidad depende del corpus, la consulta y el costo operativo.

### 2.3 Agentes conversacionales en turismo

Los agentes conversacionales pueden informar, orientar y personalizar la interacción con viajeros. La revisión de Prasanna et al. analiza trabajos de IA conversacional en turismo y destaca factores de adopción como confianza, calidad de la interacción, personalización y contexto cultural [4]. Hsu et al. proponen considerar las particularidades del turismo en el diseño de aplicaciones generativas basadas en LLM [5]. La propuesta de Valledupar se relaciona con este campo y añade el énfasis técnico en recuperar información de una base local para fundamentar las respuestas.

### 2.4 Recuperación de información para dominios específicos

Los sistemas de dominio específico deben representar vocabulario, entidades y relaciones propias de su área. RAG permite especializar un agente a partir de una colección documental sin depender únicamente del conocimiento general del LLM. En turismo cultural, los grafos de conocimiento se han explorado para representar figuras históricas, acontecimientos y patrimonio cultural asociados a recursos turísticos [6]. Estos enfoques muestran la importancia de organizar la información cuando se consulta un dominio local.

### 2.5 Problema y oportunidad de investigación

En los materiales revisados para este proyecto, los sistemas RAG relacionados se orientan principalmente a artículos científicos o presentan propuestas generales de arquitectura. Esto deja una oportunidad práctica: implementar y evaluar un agente con un corpus acotado de cultura, historia y turismo de Valledupar, y observar cómo la selección de documentos y la configuración del recuperador influyen en la respuesta.

El proyecto se diferencia por el dominio, el corpus local y la ejecución con modelos locales. Klarens ofrece un escenario de demostración, mientras que el aporte técnico se centra en documentar el pipeline, comprobar la fundamentación de las respuestas y comparar mejoras con una línea base reproducible.

### 2.6 Evolución de RAG y control de respuestas

Los enfoques avanzados amplían el pipeline básico mediante cambios en la preparación de documentos y en la selección del contexto. Algunas propuestas reordenan candidatos, combinan búsqueda semántica y léxica o expanden la consulta para aumentar la cobertura [2], [7]. El manuscrito de comparación RAG compartido para este trabajo describe técnicas similares en una configuración optimizada [10].

Self-RAG propone que el modelo decida cuándo recuperar información y evalúe la relevancia de los pasajes y el respaldo de la respuesta mediante señales de reflexión [8]. Es una línea pertinente para reducir respuestas poco sustentadas, pero requiere entrenamiento y componentes que no forman parte de la implementación actual. Se considera una posible dirección futura, no una característica del agente de Valledupar.

### 2.7 Evaluación de sistemas RAG

La evaluación debe distinguir la calidad del contexto recuperado de la calidad de la respuesta generada. RAGAs propone métricas automáticas para examinar la fidelidad al contexto, la relevancia de la respuesta, la precisión del contexto y su cobertura [9]. En una comparación también conviene registrar latencia, errores y parámetros, porque los resultados dependen del corpus, del modelo evaluador y de la configuración.

El manuscrito de referencia sobre documentos científicos compara una configuración estándar con otra optimizada y aplica RAGAs en entornos locales y remotos [10]. Sus cifras corresponden a su propio corpus y experimento; no se trasladan al agente turístico ni se presentan como resultados de este proyecto.

### 2.8 Trabajos y materiales relacionados

El manuscrito compartido sobre preguntas y respuestas en documentos científicos [10] describe una evaluación comparativa de configuraciones RAG sobre PeerQA. La configuración optimizada combina procesamiento documental estructurado con búsqueda híbrida, reordenamiento y expansión de contexto; el estudio propone medir sus resultados con RAGAs en entornos locales y remotos. La plantilla conserva campos editoriales pendientes, por lo que se trata aquí como un manuscrito de trabajo y no como una publicación revisada por pares. Su aporte para Valledupar es el diseño de una comparación controlada; sus resultados no se transfieren al corpus turístico.

El documento Proyectos RAG [11] presenta opciones de arquitectura para consulta de artículos científicos y para agentes locales: Docling, segmentación por secciones, distintos modelos de embeddings, bases vectoriales y evaluación comparativa. Esas opciones se consideran alternativas de diseño, no componentes implementados ni resultados. Frente a ellas, el agente actual usa un pipeline local más sencillo, descrito en la metodología.

### 2.9 Comparación de los sistemas y trabajos relacionados

La comparación distingue entre el prototipo de Valledupar, los antecedentes de compañeros y ReMindRAG. Los resultados numéricos se conservan como evidencia de cada fuente, pero no como una clasificación directa: cambian los corpus, las preguntas, los modelos generadores, los recuperadores y los evaluadores.

| Sistema o trabajo | Enfoque y alcance | Evidencia reportada | Relación con este proyecto |
|---|---|---|---|
| Agente Valledupar–Klaren's (prototipo actual) | RAG local para historia, cultura, turismo y contenidos de Klaren's; ocho documentos; fragmentos 500/50; embeddings nomic-embed-text con Ollama; ChromaDB, recuperación k=4 y generación con Llama 3.1. | Prototipo funcional; aún no cuenta con evaluación cuantitativa formal sobre un conjunto controlado de preguntas. | Es la línea base que debe medirse antes de adoptar cambios. |
| Sistema RAG sobre documentos científicos [10] (manuscrito de trabajo) | Compara una configuración estándar con otra optimizada sobre PeerQA (579 pares de preguntas y respuestas de 208 artículos). La optimizada incluye Docling, segmentación semántica, BGE-M3, Qdrant, búsqueda híbrida, reordenamiento y expansión de contexto. | Reporta resultados RAGAs en sus propios experimentos. En evaluación remota, informa faithfulness de 0,863 y context recall de 0,611 para Gemini 2.0 Flash; otros máximos dependen de la combinación de generador y métrica. | Aporta un ejemplo de comparación controlada y de recuperación híbrida; sus cifras no son directamente comparables con las del agente turístico. |
| Asistente RAG para manuales de motocicletas [12] (artículo publicado) | Asistente local de dominio específico para manuales de la Boxer CT100 KS, con interfaz web y avatar 2D; compara configuraciones de embeddings y modelos generadores. | Con sentence-transformers + Llama 3.3 70B reporta faithfulness 0,964 y context precision 0,971 en RAGAS-Mistral; con E5-base + Llama 3.3 70B, answer relevancy 0,971 en DeepEval-Llama3. Son combinaciones y evaluadores distintos. | Es el antecedente aplicado más cercano por integrar RAG local, interfaz conversacional y conocimiento especializado; sirve para orientar la evaluación y presentación del prototipo. |
| Proyectos RAG [11] (guía de diseño) | Propone opciones para procesar documentos, segmentarlos por estructura, combinar búsqueda semántica y léxica, almacenar embeddings y evaluar con métricas RAG. | Es un documento de planeación; no presenta una comparación experimental concluida. | Sirve de base para operacionalizar la configuración B; sus opciones son de diseño y no resultados medidos. |
| ReMindRAG [13] (artículo de investigación) | Explora un grafo de conocimiento con navegación guiada por LLM y memoria de recorridos para recuperar evidencia en preguntas multietapa y consultas repetidas. | En sus benchmarks, reporta ganancias promedio de exactitud de 12,08 % en Long Dependency QA, 10,31 % en Multi-Hop QA y 4,66 % en Simple QA frente al mejor baseline. Tras varias rondas de memorización, reduce en promedio 58,8 % el consumo de tokens respecto al primer ensayo. | Sustenta la configuración C para comparar recorrido de grafo y memoria de consultas. El artículo advierte costos de construcción para documentos muy grandes e inicialización con múltiples llamadas al LLM; su repositorio permite integrar modelos mediante adaptadores. Aún no se ha aplicado al corpus de Valledupar. |

En este trabajo se evaluarán tres configuraciones: la línea base actual, una adaptación del flujo de trabajo propuesto en Proyectos RAG [11] y una implementación de ReMindRAG [13] basada en su código de referencia [14]. El manuscrito científico [10] aporta criterios de comparación y el artículo aplicado [12] constituye un antecedente cercano. Las métricas describirán el rendimiento de cada pipeline completo sobre el mismo corpus y preguntas; no se atribuirá una diferencia a un componente individual sin un estudio de ablación.


## 3. Metodología

### 3.1 Enfoque

El proyecto sigue un enfoque aplicado de desarrollo tecnológico y prototipado iterativo. Se construye una línea base funcional y se propone evaluarla con preguntas del dominio. Las características descritas como implementadas se verificaron en los archivos actuales del proyecto; las comparaciones y métricas futuras se presentan como plan de evaluación, no como resultados ya obtenidos.

### 3.2 Descripción de la implementación actual

El corpus local contiene ocho documentos de texto sobre historia, vallenato, turismo, eventos, personajes, geografía y Klarens. El módulo ingest.py también admite archivos PDF, TXT y Markdown. Para PDF se usa PyPDFLoader; para TXT y Markdown, TextLoader. RecursiveCharacterTextSplitter divide el contenido en fragmentos de 500 caracteres con 50 caracteres de solapamiento.

Los embeddings se generan con nomic-embed-text mediante Ollama y se almacenan junto con los fragmentos en ChromaDB, dentro de chroma_db. El código actual no define de forma explícita una métrica de distancia. El recuperador solicita los cuatro fragmentos más cercanos (k=4); la línea base no usa búsqueda BM25, expansión de consultas ni reordenador.

La cadena generativa usa llama3.1 con Ollama y temperatura 0.2. El prompt solicita una respuesta en español basada solo en el contexto recuperado y que reconozca cuando no haya información suficiente. La aplicación Streamlit mantiene el historial de la sesión. Cloudflare Tunnel permite exponer temporalmente la interfaz durante una demostración; el modelo y el índice permanecen en el equipo local. La interfaz actual no muestra una lista estructurada de citas de fuente.

Las dependencias principales fijadas en requirements.txt son Streamlit 1.41.1, LangChain 0.3.7, Chroma 0.5.7 y langchain-ollama 0.2.0. Para repetir las pruebas se registrará también el identificador exacto de los modelos instalados en Ollama.


### 3.3 Fases del trabajo

1. **Delimitación del dominio.** Definir el alcance en consultas culturales, históricas y turísticas sobre Valledupar, con información de Klarens como escenario de demostración.
2. **Selección de documentos.** Reunir el corpus local en data, revisar su pertinencia y conservar el nombre del archivo de origen para rastrear el fragmento utilizado.
3. **Ingesta e indexación.** Cargar los documentos compatibles, segmentarlos con la configuración base 500/50, calcular embeddings con nomic-embed-text e indexarlos en ChromaDB.
4. **Consulta y generación.** Recuperar los cuatro fragmentos más cercanos a la consulta y pasarlos al prompt de llama3.1; generar una respuesta en español con la instrucción de abstenerse cuando falte evidencia.
5. **Interacción y demostración.** Consultar el agente desde Streamlit y, cuando se requiera acceso externo temporal, utilizar el túnel de Cloudflare.
6. **Evaluación comparativa.** Aplicar el protocolo propuesto en la sección 3.4 antes de afirmar que una variante mejora el sistema.

### 3.4 Diseño del experimento comparativo

El experimento comparará tres configuraciones completas del RAG sobre el mismo corpus de Valledupar y Klaren's. El objetivo es medir calidad de respuesta, recuperación de evidencia y costo operativo en condiciones repetibles. Las configuraciones comparan pipelines integrales; por tanto, los resultados no aislarán el efecto causal de cada componente individual.

- **A. Línea base actual.** Se ejecutará el pipeline descrito en la sección 3.2: fragmentación 500/50 caracteres, nomic-embed-text por Ollama, ChromaDB, recuperación semántica k=4 y generación con llama3.1.
- **B. Pipeline adaptado de Proyectos RAG [11].** El corpus actual está en TXT, por lo que el prototipo conserva los encabezados y metadatos de fuente directamente; si se incorporan PDF, podrá usarse Docling [15]. Se aplica fragmentación jerárquica de aproximadamente 400 tokens (1600 caracteres) con solapamiento aproximado de 50 tokens (200 caracteres), y se combina recuperación densa en ChromaDB con BM25 mediante Reciprocal Rank Fusion. Para esta comparación se conserva nomic-embed-text, igual que en A, con el fin de aislar el aporte de la estructura y la búsqueda híbrida. BGE-M3 queda como una ablación posterior. Esta es una operacionalización para el proyecto, no un resultado medido en [11].
- **C. Adaptación local de ReMindRAG [13].** Se construye un grafo de anclas, entidades y fragmentos; se seleccionan nodos semánticamente cercanos, se navega el grafo con decisiones de llama3.1 y se refuerzan con el embedding de la consulta los enlaces recorridos para reutilizarlos en consultas posteriores. La adaptación mantiene nomic-embed-text y llama3.1 locales. Usa cuatro saltos máximos por consulta para acotar el tiempo de ejecución; el artículo utiliza hasta diez. Esta implementación reproduce los mecanismos centrales, no todos los detalles del código oficial [14], y sus diferencias se documentan.

En C, las entidades se detectan mediante reglas sobre nombres propios y se conectan por coocurrencia dentro de cada fragmento, además de enlazarse con su ancla y fragmento. El prototipo no extrae relaciones mediante LLM como el sistema completo de referencia; por ello se reportará como adaptación del mecanismo de recorrido y memoria, no como reproducción exacta.

El conjunto incluye 25 preguntas con respuesta de referencia, cinco por cada tema, y al menos cinco preguntas multietapa. Se agregan cinco preguntas sin evidencia en el corpus y un caso de conflicto entre dos archivos sobre el año de fundación de Klaren's. Diez preguntas del conjunto principal se ejecutan en tres rondas: consulta inicial, repetición literal y reformulación semántica. La misma secuencia se aplica a A, B y C; se reinicia el historial conversacional entre consultas, pero se conserva la memoria de enlaces de C. Las preguntas y respuestas de referencia están en experiments/questions.jsonl.

Se mantendrán constantes el corpus, las preguntas, el prompt de respuesta, el modelo generador llama3.1 y sus parámetros. En cada configuración se guardarán las versiones de modelos, parámetros de segmentación y recuperación, hardware, fragmentos o subgrafo recuperado, respuesta y errores. El costo de construcción del índice o grafo se medirá por separado del costo por consulta. También se registrarán latencia, cantidad de llamadas al LLM y tokens consumidos; si los tokens se estiman en vez de ser reportados por el modelo, se indicará el método.

La ejecución registra Recall@4 de fuentes etiquetadas, latencia, llamadas y tokens reportados o estimados. experiments/compare.py genera además una rúbrica para puntuar faithfulness, answer relevancy, context precision, context recall, exactitud factual y abstención. La puntuación de la rúbrica requiere revisión manual; la integración automática de RAGAs queda pendiente. Los resultados se presentarán por configuración y por tema, incluyendo consultas no respondibles, conflictivas y multietapa. Dado que cambian varios componentes entre A, B y C, una eventual mejora se atribuirá al pipeline completo; para identificar el aporte de cada componente se necesitaría después un estudio de ablación.

### 3.5 Plan de ejecución de la comparación

1. Congelar una copia versionada del corpus y preparar las preguntas, respuestas de referencia y fuentes de evidencia.
2. Ejecutar y registrar la línea base A con el conjunto completo.
3. Ejecutar la configuración B con segmentación estructurada y recuperación híbrida sobre el mismo embedding local.
4. Ejecutar la adaptación local C con grafo, recorrido guiado y memoria de enlaces.
5. Ejecutar las tres configuraciones con las mismas preguntas, incluida la secuencia de repetición y reformulación; separar resultados de calidad, recuperación, latencia y recursos.
6. Revisar manualmente errores, abstenciones y evidencia recuperada antes de redactar conclusiones.

La tabla comparativa reportará resultados obtenidos en este proyecto solo después de ejecutar estas fases. Hasta entonces, las tres configuraciones constituyen el diseño metodológico; los resultados publicados en [10], [12] y [13] se mantienen como antecedentes y no como resultados de Valledupar.

### 3.6 Alcance y limitaciones actuales

El prototipo usa una colección local acotada y no consulta información web en tiempo real. La recuperación actual es semántica y usa un número fijo de fragmentos. Se ejecutó un piloto técnico pequeño, pero todavía no se ha completado la evaluación formal de 25 preguntas, las rondas de repetición ni la revisión manual. No se calcularon métricas RAGAs. Por tanto, las cifras siguientes son preliminares y no permiten concluir qué configuración es mejor.

### 3.7 Resultados preliminares del piloto

Se ejecutó una corrida balanceada de siete preguntas: una por cada uno de los cinco temas, una sin evidencia en el corpus y una con información contradictoria. La cobertura de evidencia se calculó sobre las seis preguntas con evidencia esperada, contando las frases de referencia presentes en los cuatro fragmentos recuperados; la pregunta sin respuesta se excluyó de esta métrica. La latencia corresponde a la consulta completa y la preparación del índice o grafo se midió por separado.

| Configuración | Cobertura media de evidencia en top-4 (n=6) | Mediana de latencia por consulta (s, n=7) | Preparación de índice/grafo (s) | Llamadas LLM medias por consulta |
|---|---:|---:|---:|---:|
| A. Línea base | 1,000 | 20,513 | 26,9 | 1,00 |
| B. Proyectos RAG adaptado | 0,750 | 23,718 | 2,7 | 1,00 |
| C. ReMindRAG adaptado | 0,417 | 29,794 | 14,1 | 2,43 |

El piloto también mostró dos límites que deben considerarse al revisar respuestas: en la pregunta geográfica, B recuperó un fragmento del archivo correcto, pero no el fragmento que contenía las coordenadas; y en la pregunta sobre la fundación de Klaren's, A recuperó evidencia para ambos años, pero la respuesta final eligió solo 1968 sin señalar la contradicción. Por eso la coincidencia del nombre de archivo no basta para medir recuperación y la generación debe revisarse aparte. La adaptación C, basada en grafo de coocurrencias, omitió evidencia en varias preguntas y no debe interpretarse como resultado del ReMindRAG original.

La corrida completa está registrada en `experiments/results/20261128_230355_e78942/`; el archivo `pilot_evidence_audit.csv` conserva el detalle por pregunta. Las respuestas comerciales y la discrepancia de años siguen pendientes de validación con Klaren's. Este piloto sirve para depurar las configuraciones y el protocolo; no sustituye la evaluación completa.


## 4. Referencias

[1] P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” Advances in Neural Information Processing Systems, vol. 33, 2020. https://papers.nips.cc/paper_files/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html

[2] S. Wu et al., “Retrieval-Augmented Generation for Natural Language Processing: A Survey,” arXiv:2407.13193, 2024. https://doi.org/10.48550/arXiv.2407.13193

[3] Y. Huang and J. X. Huang. A Survey on Retrieval-Augmented Text Generation for Large Language Models. ACM Computing Surveys, vol. 58, no. 12, art. 300, 2026. https://doi.org/10.1145/3805774

[4] A. Prasanna, P. Pushparaj, and B. P. Kushwaha, “Conversational AI in Tourism: A Systematic Literature Review Using TCM and ADO Framework,” Journal of Hospitality and Tourism Management, vol. 64, art. 101310, 2025. https://doi.org/10.1016/j.jhtm.2025.101310

[5] C. H. C. Hsu, G. Tan, and B. Stantic. A fine-tuned tourism-specific generative AI concept. Annals of Tourism Research, vol. 104, art. 103723, 2024. https://doi.org/10.1016/j.annals.2023.103723

[6] Z. Fan and C. Chen. CuPe-KG: Cultural perspective-based knowledge graph construction of tourism resources via pretrained language models. Information Processing & Management, vol. 61, no. 3, art. 103646, 2024. https://doi.org/10.1016/j.ipm.2024.103646

[7] Y. Gao et al., “Retrieval-Augmented Generation for Large Language Models: A Survey,” arXiv:2312.10997, 2023. https://arxiv.org/abs/2312.10997

[8] A. Asai, Z. Wu, Y. Wang, A. Sil, and H. Hajishirzi, “Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection,” arXiv:2310.11511, 2023. https://arxiv.org/abs/2310.11511

[9] S. Es, J. James, L. Espinosa-Anke, and S. Schockaert, “RAGAs: Automated Evaluation of Retrieval Augmented Generation,” in Proceedings of the 18th Conference of the European Chapter of the Association for Computational Linguistics: System Demonstrations, pp. 150–158, 2024. https://doi.org/10.18653/v1/2024.eacl-demo.16

[10] D. Blanco and J. P. Hoyos-Sánchez, “Sistema RAG para preguntas y respuestas sobre documentos científicos” [manuscrito de trabajo compartido en plantilla de Revista UIS Ingenierías; metadatos editoriales incompletos], 2026.

[11] J. P. Hoyos-Sánchez, “Proyectos RAG: fases del proyecto para artículos científicos y base de datos local” [documento de trabajo compartido], 2025.

[12] W. A. Velasquez Ruiz, A. A. Martínez Oñate, and J. P. Hoyos Sánchez, “Asistente virtual interactivo para resolver consultas relacionadas con motocicletas mediante RAG,” Prospectiva, vol. 24, no. 1, 2026, doi: 10.15665/rp.v24i1.3828. https://ojs.uac.edu.co/index.php/prospectiva/es/article/view/3828

[13] Y. Hu, J. Zhu, L. Tang, and C. Huang, “ReMindRAG: Low-Cost LLM-Guided Knowledge Graph Traversal for Efficient RAG,” Advances in Neural Information Processing Systems, vol. 38, 2025, doi: 10.52202/085713-1793. https://proceedings.neurips.cc/paper_files/paper/2025/hash/4d880ba08f6b115bb8d685159bb167eb-Abstract-Conference.html

[14] Y. Hu, J. Zhu, L. Tang, and C. Huang, “ReMindRAG: Low-Cost LLM-Guided Knowledge Graph Traversal for Efficient RAG,” código fuente, GitHub, 2025. https://github.com/kilgrims/ReMindRAG

[15] Docling, “Quickstart,” documentación oficial. https://docling-project.github.io/docling/getting_started/quickstart/




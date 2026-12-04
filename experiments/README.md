# Comparación experimental A/B/C de RAG

Este directorio contiene un protocolo ejecutable para comparar tres variantes:

- **A — baseline:** fragmentación 500/50 caracteres, `nomic-embed-text`, Chroma y recuperación `k=4`.
- **B — Proyectos RAG adaptado:** fragmentación por encabezados, metadatos de fuente y recuperación densa más BM25 con Reciprocal Rank Fusion. Mantiene el embedding actual en la primera comparación para aislar el procesamiento y la recuperación.
- **C — ReMindRAG adaptado localmente:** grafo de entidades, anclas y fragmentos, recorrido guiado por `llama3.1` y memoria vectorial de enlaces para consultas posteriores.

La variante C adapta los mecanismos centrales al stack local; no reproduce exactamente todos los componentes ni los benchmarks del artículo. El máximo de saltos se limitará para mantener acotado el tiempo de ejecución.

Los embeddings de nodos de C se calculan en lotes pequeños (8 por defecto). Si Ollama pierde su runner, el ejecutor divide el lote y reintenta; también se puede reducir el tamaño con `--embed-batch-size 4`.

En esta versión, las entidades se detectan con reglas de nombres propios; los enlaces entity-chunk y anchor-chunk se crean desde el texto, y las entidades que coaparecen en un fragmento se conectan entre sí. El LLM guía el recorrido y los embeddings de consulta refuerzan la memoria de los enlaces recorridos. No se extraen tripletas de relaciones mediante LLM, así que C se reportará como adaptación local del mecanismo central, no como reproducción exacta del sistema publicado.

## Requisitos

El ejecutor usa las dependencias existentes del proyecto: LangChain, Chroma y Ollama. Inicia Ollama y confirma que estén disponibles `llama3.1` y `nomic-embed-text`. Desde la raíz del proyecto:

```powershell
.\.venv\Scripts\python.exe experiments\compare.py
```

Para una ejecución parcial:

```powershell
.\.venv\Scripts\python.exe experiments\compare.py --variants baseline proyectos --limit 5 --no-repeats
```

Para una prueba piloto balanceada entre los cinco temas, más una pregunta sin evidencia y el caso conflictivo:

```powershell
.\.venv\Scripts\python.exe experiments\compare.py --pilot
```

El corpus actual está en TXT; la variante B conserva sus encabezados. Si se agregan PDF, Docling se usa cuando está instalado y, en su ausencia, se recurre a PyPDFLoader.

## Salidas

Cada corrida crea un directorio único en `experiments/results/` con `results.jsonl`, `summary.json` y `manual_review.csv`. El índice experimental se guarda aparte y no modifica el índice de la aplicación. Se registra Recall@4 de fuentes y cobertura de frases de evidencia esperada en los fragmentos recuperados, además de latencia, llamadas y tokens reportados o estimados. La calidad de respuesta requiere revisión manual en la rúbrica CSV; las cifras de artículos se mantienen como antecedentes.

Las respuestas esperadas se derivan del corpus local: evalúan fidelidad a esos archivos, no la veracidad externa de cada dato. El año de fundación de Klaren's aparece como 1968 en un archivo y 1976 en otro. Productos, direcciones, puntos de venta, certificaciones y horarios necesitan validación empresarial antes de publicarse.

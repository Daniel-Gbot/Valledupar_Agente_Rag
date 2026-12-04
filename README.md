# Agente Inteligente Valledupar - RAG + Ollama

Demo de agente conversacional para informacion cultural, historica y turistica de Valledupar (Colombia), usando arquitectura RAG con Ollama local.

## Stack
- **LLM**: Ollama (llama3.1, mistral, phi3, etc.)
- **Embeddings**: nomic-embed-text (via Ollama)
- **Vector Store**: ChromaDB (local, persistente)
- **Orquestacion**: LangChain
- **UI**: Streamlit
- **Exposicion publica**: ngrok (temporal)

## Instalacion rapida

```bash
# 1. Ollama
# Windows: https://ollama.com/download/windows
ollama pull llama3.1
ollama pull nomic-embed-text

# 2. Python
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

# 3. Datos
# Copia PDFs/TXTs a la carpeta data/

# 4. Indexar
python ingest.py

# 5. Demo local
streamlit run app.py
# -> http://localhost:8501

# 6. URL publica para demo (ngrok)
ngrok http 8501
```

## Estructura
```
valledupar-rag-agent/
├── app.py              # Streamlit UI
├── ingest.py           # Indexa docs -> ChromaDB
├── rag_chain.py        # Cadena RAG (retriever + LLM)
├── requirements.txt
├── data/               # Tus PDFs/TXTs de Valledupar
└── chroma_db/          # Vector store (auto-creado)
```

## Ejemplos de consulta
- "Que es el avion de helado del Parque de la Provincia?"
- "Historia de Valledupar"
- "Fiestas y festivales importantes"
- "Gastronomia tipica vallenata"
- "Informacion sobre Klarens y su relacion con la ciudad"

## Notas
- Requiere `ollama serve` corriendo en segundo plano
- Cambia `LLM_MODEL` en `rag_chain.py` si usas otro modelo
- Para produccion: usa API cloud (OpenAI, Anthropic) en vez de Ollama local

## Primera demo Klaren's

- Interfaz con azul #002579, verde #009E35, Arial y elementos gráficos de robot/acordeón, según lo acordado para la demostración.
- Recursos visuales locales en assets/demo/: logo, render recortado del personaje y video MP4.
- El interruptor Texto a Voz activa o detiene la lectura automática de las respuestas nuevas. La voz predeterminada es Salomé de Azure Speech (es-CO-SalomeNeural); si Azure no está configurado o no responde, se usa una voz española disponible en el navegador. La app conserva el audio de Azure en el historial mientras el interruptor esté activo. Esta primera versión no transcribe audio del micrófono.
- Los adjuntos incluyen renders y video, pero no el archivo geométrico editable. Para una vista 3D interactiva se necesita recibir el modelo fuente o exportarlo a .glb/.gltf.
- El manual prescribe Glober y Myriad Pro para web, y su página de color azul contiene un valor HTML que no coincide con el RGB declarado. Confirmar estos dos puntos con Klaren's antes de publicar el diseño final.


### Configurar la voz Salomé de Azure

1. Crea un recurso de Speech en Azure y copia su clave y región desde Keys and Endpoint.
2. En la carpeta del proyecto, crea .env a partir de .env.example.
3. Completa AZURE_SPEECH_KEY y AZURE_SPEECH_REGION en .env, guarda y reinicia Streamlit.
4. Activa Texto a Voz. El MP3 se genera por respuesta y queda disponible en el reproductor del chat mientras la opción siga activa.

La clave queda en el archivo local .env, excluido del control de versiones. La integración usa la API REST de Azure y las dependencias ya instaladas en el proyecto.

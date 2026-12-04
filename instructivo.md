# Instructivo para ejecutar el RAG baseline

## Objetivo

Este instructivo ejecuta la configuración **A — baseline** del comparador experimental del proyecto. Usa el corpus en `data/` y no modifica el índice de la aplicación guardado en `chroma_db/`.

> Para ejecutar solo esta variante, el comando debe incluir `--variants baseline`. Si se omite, el comparador ejecuta las tres variantes.

## Configuración del baseline

La implementación actual utiliza:

- Modelo generador: `llama3.1`, temperatura 0,2.
- Embeddings: `nomic-embed-text`.
- Fragmentos de 500 caracteres con solapamiento de 50.
- Chroma como almacén vectorial y recuperación densa de los cuatro fragmentos más cercanos (`k=4`).
- Corpus de archivos TXT de `data/`.

La carpeta de datos incluye los documentos de historia de Valledupar, cultura vallenata, eventos, geografía y clima, personajes, turismo y gastronomía, y la información local de Klaren's.

## 1. Instalar Ollama en Windows

Puedes instalar Ollama con el instalador gráfico o desde PowerShell. Usa solo una de estas opciones:

**Opción A: instalador gráfico**

1. Abre la [página oficial de descarga para Windows](https://ollama.com/download/windows).
2. Descarga y ejecuta `OllamaSetup.exe`; sigue los pasos del instalador. La página oficial indica que se requiere Windows 10 o posterior.
3. Al terminar, abre una nueva terminal de PowerShell y verifica la instalación:

```powershell
ollama --version
```

**Opción B: instalación desde PowerShell**

Abre PowerShell y ejecuta el comando publicado por Ollama:

```powershell
irm https://ollama.com/install.ps1 | iex
```

Cuando termine, verifica que la terminal reconozca `ollama` con `ollama --version`. La instalación del programa es independiente de la descarga de los modelos; instala `llama3.1` y `nomic-embed-text` en el apartado siguiente.

## 2. Verificar Ollama y los modelos

Abre una terminal de PowerShell y confirma que los modelos estén instalados:

```powershell
ollama list
```

Si no aparecen, descárgalos:

```powershell
ollama pull llama3.1
ollama pull nomic-embed-text
```

Ollama debe permanecer activo durante la ejecución. Si no está iniciado como aplicación de Windows, ejecútalo en esta terminal:

```powershell
ollama serve
```

Si Ollama ya está activo, no es necesario iniciar un segundo servidor.

## 3. Abrir el proyecto y verificar dependencias

En otra terminal de PowerShell, cambia a la carpeta donde descargaste o copiaste el repositorio. La ruta depende de dónde lo guardó cada persona. Reemplaza `<ruta_al_proyecto>` por la ubicación de la carpeta raíz; conserva las comillas si la ruta contiene espacios.

```powershell
cd "<ruta_al_proyecto>"
```

Si el entorno virtual `.venv` aún no existe, créalo desde la carpeta raíz del repositorio:

```powershell
py -m venv .venv
```

Luego instala las dependencias del proyecto con el Python de ese entorno virtual:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 4. Ejecutar una prueba piloto

Antes de la corrida completa, puedes verificar la conexión con una muestra equilibrada:

```powershell
.\.venv\Scripts\python.exe experiments\compare.py --variants baseline --pilot
```

El piloto selecciona preguntas de los temas principales, una pregunta sin evidencia y el caso de conflicto documental.

## 5. Ejecutar el baseline completo

Para procesar el conjunto de evaluación con la configuración baseline:

```powershell
.\.venv\Scripts\python.exe experiments\compare.py --variants baseline --llm llama3.1 --embeddings nomic-embed-text
```

La corrida completa incluye las preguntas principales, los casos sin respuesta disponible y el caso de conflicto definidos en `experiments/questions.jsonl`. También ejecuta las repeticiones literales y reformulaciones configuradas para las preguntas correspondientes.

El comparador imprime en la terminal la ubicación de la corrida cuando finaliza. Cada ejecución recibe un identificador diferente.

## 6. Revisar los resultados

Los archivos quedan en una carpeta de este tipo:

```text
experiments/results/<identificador_de_corrida>/
```

Los archivos más útiles para el avance son:

- `summary.json`: promedios agregados por fase.
- `results.jsonl`: respuesta, fuentes recuperadas y métricas de cada consulta.
- `manual_review.csv`: archivo complementario generado por el comparador.

En `summary.json` revisa principalmente:

- `mean_source_recall_at_4`: proporción de fuentes esperadas recuperadas entre las cuatro primeras.
- `mean_evidence_coverage_at_4`: cobertura de los términos de evidencia esperados en los fragmentos recuperados.
- `mean_latency_seconds` y `median_latency_seconds`: tiempo de respuesta.
- `mean_llm_calls`: llamadas medias al modelo.
- `mean_tokens_estimated`: tokens reportados por Ollama o estimados por el ejecutor si no hay dato de uso disponible.

El índice experimental de la corrida se guarda en `index_baseline`, dentro de su carpeta de resultados. No reemplaza el índice persistente de la aplicación en `chroma_db/`.

## Solución rápida de problemas

- **No se puede conectar con Ollama:** confirma que Ollama siga activo y vuelve a comprobar los modelos con `ollama list`.
- **El modelo no existe:** ejecuta `ollama pull llama3.1` o `ollama pull nomic-embed-text`, según el mensaje.
- **Falta un paquete de Python:** instala los requisitos usando el intérprete de `.venv` indicado arriba.
- **No se encuentran documentos:** confirma que los archivos del corpus estén dentro de `data/` y que sean TXT, MD o PDF.

## Diferencia frente a la demo web

La instrucción anterior genera los resultados experimentales del baseline. La aplicación interactiva se inicia aparte con Streamlit; no uses `app.py` para generar los resultados del comparador. La ejecución del baseline no requiere claves de Azure Speech ni un túnel de Cloudflare.

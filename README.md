# Asistente Legal RAG

Asistente de consultas jurídicas basado en **RAG** (Retrieval-Augmented Generation). El sistema convierte contratos de arrendamiento en PDF a fragmentos, crea sus embeddings y utiliza una base vectorial de Chroma para recuperar contexto relevante antes de responder con OpenAI y LangChain.

## Funcionalidades

- Carga de contratos PDF desde `data/contratos`.
- División del texto en fragmentos con superposición.
- Generación de embeddings con OpenAI.
- Almacenamiento y recuperación semántica con Chroma.
- Generación de variantes de consulta mediante MultiQuery Retriever.
- Recuperación MMR para mejorar la diversidad de los fragmentos.
- Respuestas generadas con contexto de los contratos.
- Inclusión de metadatos como documento y página cuando están disponibles.

## Tecnologías

- Python
- LangChain
- LangChain OpenAI
- Chroma
- OpenAI Embeddings
- Streamlit
- PyPDF

## Estructura del proyecto

```text
asistente-legal/
|-- RAG_system.py
|-- config.py
|-- prompts.py
|-- README.md
|-- .gitignore
|-- scripts/
|   `-- ingest_files.py
`-- data/
    |-- contratos/
    `-- chroma_db/
```

- `RAG_system.py`: construye el retriever y la cadena RAG.
- `scripts/ingest_files.py`: procesa los PDF y genera la base vectorial.
- `config.py`: concentra modelos, rutas y parámetros de búsqueda.
- `prompts.py`: contiene las plantillas utilizadas por el sistema.
- `data/contratos`: ubicación de los contratos PDF.
- `data/chroma_db`: base vectorial persistente de Chroma.

## Requisitos

- Python 3.10 o superior recomendado.
- Una API key válida de OpenAI.
- Dependencias principales de Python:

```text
langchain
langchain-community
langchain-openai
langchain-text-splitters
langchain-chroma
streamlit
pypdf
chromadb
```

## Instalación

1. Accede al directorio del proyecto:

```powershell
cd C:\portafolio\langChain\First-class\asistente-legal
```

2. Crea y activa un entorno virtual:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Instala las dependencias:

```powershell
python -m pip install --upgrade pip
python -m pip install langchain langchain-community langchain-openai langchain-text-splitters langchain-chroma streamlit pypdf chromadb
```

4. Configura la API key de OpenAI:

```powershell
$env:OPENAI_API_KEY="tu_api_key"
```

Para conservar la variable en el entorno actual de Windows, puedes usar:

```powershell
setx OPENAI_API_KEY "tu_api_key"
```

Después de usar `setx`, abre una nueva terminal.

## Preparación de los documentos

Coloca los contratos en formato PDF dentro de:

```text
data/contratos
```

Ejecuta el proceso de ingesta desde la raíz del proyecto:

```powershell
python scripts\ingest_files.py
```

El script:

1. Busca todos los PDF disponibles.
2. Extrae su texto.
3. Elimina documentos sin contenido.
4. Divide los contratos en fragmentos de 5000 caracteres con 1000 caracteres de superposición.
5. Genera embeddings.
6. Guarda los fragmentos en `data/chroma_db`.

## Ejecución del sistema RAG

Desde la raíz del proyecto:

```powershell
python RAG_system.py
```

La aplicación construye el sistema RAG, ejecuta la consulta de ejemplo incluida en `RAG_system.py` y muestra la respuesta junto con los fragmentos recuperados.

Para integrarlo en una interfaz Streamlit, ejecuta el módulo donde se encuentre la aplicación configurada:

```powershell
streamlit run RAG_system.py
```

## Configuración

Las opciones principales se encuentran en `config.py`:

| Variable | Descripción | Valor actual |
|---|---|---|
| `DB_PATH` | Ruta persistente de Chroma | `./data/chroma_db` |
| `EMBEDDING_MODEL` | Modelo usado para embeddings | `text-embedding-3-large` |
| `QUERY_MODEL` | Modelo usado para reformular consultas | `gpt-4o-mini` |
| `GENERATION_MODEL` | Modelo usado para generar respuestas | `gpt-4o` |
| `SEARCH_TYPE` | Estrategia de recuperación | `mmr` |
| `MMR_DIVERSITY_LAMBDA` | Diversidad de resultados MMR | `0.7` |
| `MMR_FETCH_K` | Número de candidatos consultados | `20` |
| `SEARCH_K` | Fragmentos finales entregados | `2` |

Los prompts se administran en `prompts.py`. Puedes modificarlos para adaptar el tono, el nivel de detalle o las instrucciones legales del asistente.

## Flujo RAG

```text
PDF
  -> Extracción de texto
  -> División en chunks
  -> Embeddings de OpenAI
  -> Base vectorial Chroma
  -> Generación de variantes de la consulta
  -> Recuperación MMR
  -> Contexto enviado al modelo
  -> Respuesta basada en contratos
```

## Solución de problemas

### No se encuentra la API key

Comprueba que la variable esté configurada:

```powershell
echo $env:OPENAI_API_KEY
```

### No se encontraron PDF

Verifica que existan archivos `.pdf` directamente dentro de `data/contratos`.

### La base vectorial no contiene documentos

Ejecuta nuevamente el proceso de ingesta:

```powershell
python scripts\ingest_files.py
```

### Chroma no acepta el argumento de embeddings

Utiliza una versión compatible de LangChain y asegúrate de importar Chroma desde la integración recomendada:

```python
from langchain_chroma import Chroma
```

Cuando se usa `langchain-chroma`, el argumento de embeddings normalmente se define como `embedding=...`.
# Asistente Legal RAG

Asistente que responde preguntas sobre contratos de arrendamiento en PDF. Usa **RAG** (Retrieval-Augmented Generation): busca en los contratos los fragmentos relacionados con la pregunta y se los entrega a un modelo de OpenAI, que redacta la respuesta basándose en ellos.

Incluye una interfaz de chat en Streamlit y un conjunto de casos de prueba para evaluar las respuestas.

## Funcionalidades

- Ingesta de contratos PDF y almacenamiento en una base vectorial Chroma.
- Búsqueda híbrida que combina MultiQuery (variantes de la pregunta) y MMR (diversidad de resultados).
- Respuestas basadas en los contratos, con instrucciones de avisar cuando falta información.
- Chat web con un panel de fragmentos relacionados, con su documento y página.
- Ejecución automática de casos de prueba desde un Excel.

## Cómo funciona

```text
Ingesta:   PDF -> texto por página -> fragmentos -> embeddings -> Chroma

Consulta:  Pregunta
             |-> MultiQuery: variantes + búsqueda por similitud (peso 0,7)
             |-> MMR: resultados relevantes y diversos (peso 0,3)
           -> combinación de resultados -> prompt con contexto -> GPT-4o -> respuesta
```

## Estructura del proyecto

```text
asistente-legal/
|-- app.py                  # Interfaz de chat en Streamlit
|-- RAG_system.py           # Buscador híbrido y cadena RAG
|-- config.py               # Modelos, rutas y parámetros de búsqueda
|-- prompts.py              # Plantillas de prompts
|-- requirements.txt        # Dependencias
|-- .env.example            # Variables de entorno necesarias
|-- scripts/
|   |-- ingest_files.py     # Procesa los PDF y crea la base vectorial
|   `-- tests.py            # Ejecuta los casos de prueba
`-- data/
    |-- contratos/          # Contratos en PDF
    |-- chroma_db/          # Base vectorial persistente
    `-- test/casos.xlsx     # Casos de prueba y resultados
```

## Instalación

Necesitas Python 3.11 (la versión usada en el desarrollo) y una API key de OpenAI. Los comandos son para PowerShell y se ejecutan desde la raíz del proyecto.

1. Clona el repositorio:

```powershell
git clone https://github.com/santiago2948/Asistente_legal.git
cd Asistente_legal
```

2. Crea y activa un entorno virtual:

```powershell
py -3.11 -m venv venv
venv\Scripts\Activate.ps1
```

3. Instala las dependencias:

```powershell
python -m pip install -r requirements.txt
```

4. Configura la API key en la terminal actual:

```powershell
$env:OPENAI_API_KEY="tu_api_key"
```

El código lee la clave de las variables de entorno y **no carga el archivo `.env` por sí mismo**. Si usas VS Code, puedes copiar `.env.example` como `.env` y activar la opción `python.terminal.useEnvFile` para que sus terminales la carguen. No subas `.env` al repositorio.

## Uso

### Abrir el chat

El repositorio ya incluye la base vectorial de los contratos de ejemplo, así que puedes empezar directamente:

```powershell
streamlit run app.py
```

### Usar otros contratos

1. Coloca los PDF en `data/contratos`. Deben contener texto seleccionable: los escaneados sin OCR no se pueden leer.
2. Cierra la aplicación y borra la base anterior. La ingesta **añade** fragmentos sin comprobar si ya existen, así que repetirla sin borrar genera duplicados:

```powershell
Remove-Item -Recurse -Force data\chroma_db
```

3. Ejecuta la ingesta como módulo, con `-m`:

```powershell
python -m scripts.ingest_files
```

Cada página se procesa por separado y se divide en fragmentos de hasta 5000 caracteres, con 1000 de superposición.

## Pruebas

`data/test/casos.xlsx` contiene 25 preguntas con su respuesta esperada:

| Tipo | Qué evalúa |
|---|---|
| Directa | Encontrar un dato concreto |
| Comparación | Combinar información de varios contratos |
| Ambigua | Detectar que hay más de una respuesta posible |
| Premisa falsa | Corregir un dato erróneo incluido en la pregunta |
| Sin respuesta | Reconocer que la información no está en los contratos |

Con el Excel cerrado, ejecuta:

```powershell
python scripts\tests.py              # todos los casos
python scripts\tests.py --limite 3   # solo los 3 primeros
```

El script guarda cada respuesta en la columna `Resultado`, para compararla a mano con la columna `esperado`. Si una llamada falla, escribe `ERROR DE EJECUCIÓN`.

> Cada ejecución borra los resultados anteriores, también con `--limite`, y consume saldo de OpenAI. Copia el Excel antes si quieres comparar versiones.

## Configuración

Los parámetros están en `config.py`:

| Variable | Descripción | Valor |
|---|---|---|
| `DB_PATH` | Ruta de la base vectorial | `./data/chroma_db` |
| `EMBEDDING_MODEL` | Modelo de embeddings | `text-embedding-3-large` |
| `QUERY_MODEL` | Modelo que genera variantes de la pregunta | `gpt-4o-mini` |
| `GENERATION_MODEL` | Modelo que redacta la respuesta | `gpt-4o` |
| `SEARCH_TYPE` | Tipo de búsqueda del segundo buscador | `mmr` |
| `SEARCH_K` | Fragmentos que devuelve cada búsqueda | `2` |
| `MMR_FETCH_K` | Candidatos que evalúa MMR | `20` |
| `MMR_DIVERSITY_LAMBDA` | Equilibrio de MMR: 1 prioriza relevancia, 0 diversidad | `0.7` |
| `ENABLE_HIBRID_SEARCH` | Combina ambos buscadores; si es `False`, solo usa MultiQuery | `True` |
| `SIMILARITY_THRESHOLD` | Umbral de similitud, todavía sin efecto en la búsqueda | `0.75` |

Si cambias `EMBEDDING_MODEL`, borra la base vectorial y repite la ingesta.

## Limitaciones conocidas

- Cada búsqueda recupera pocos fragmentos, por lo que las preguntas que exigen comparar varios contratos pueden recibir respuestas incompletas.
- La base vectorial incluida contiene cada fragmento duplicado. Se corrige borrándola y repitiendo la ingesta.
- El panel de documentos del chat muestra los resultados de MultiQuery, que pueden no coincidir con todos los fragmentos usados en la respuesta.
- Las respuestas pueden contener errores y no sustituyen el asesoramiento de un profesional.

## Solución de problemas

| Problema | Solución |
|---|---|
| Error por falta de API key | Comprueba que `$env:OPENAI_API_KEY` tenga valor en la misma terminal |
| `No module named 'config'` en la ingesta | Ejecútala desde la raíz con `python -m scripts.ingest_files` |
| `No se encontraron archivos PDF` | Comprueba que los PDF estén directamente en `data/contratos` |
| `No se puede escribir en casos.xlsx` | Cierra el archivo en Excel y repite el comando |
| Aviso de que `Chroma` está obsoleto | Es solo una advertencia; no impide el funcionamiento con las versiones de `requirements.txt` |

## Tecnologías

Python, LangChain, OpenAI, Chroma, Streamlit, pypdf y openpyxl.

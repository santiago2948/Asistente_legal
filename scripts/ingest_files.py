
import logging
from pathlib import Path
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import EMBEDDING_MODEL, DB_PATH

DATA_PATH = Path("./data/contratos")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_documents():
    try:
        # 1. Validar directorio
        if not DATA_PATH.exists() or not DATA_PATH.is_dir():
            raise FileNotFoundError(
                f"No existe el directorio: {DATA_PATH}"
            )

        pdf_files = list(DATA_PATH.glob("*.pdf"))

        if not pdf_files:
            raise ValueError("No se encontraron archivos PDF.")

        # 2. Cargar documentos
        loader = PyPDFDirectoryLoader(str(DATA_PATH))
        documents = loader.load()

        if not documents:
            raise ValueError("No se pudo extraer contenido de los PDFs.")

        # 3. Filtrar documentos vacíos
        documents = [
            doc for doc in documents
            if doc.page_content.strip()
        ]

        # 4. Dividir documentos
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=5000,
            chunk_overlap=1000,
            add_start_index=True
        )

        chunks = splitter.split_documents(documents)

        if not chunks:
            raise ValueError("No se generaron fragmentos.")

        # embbedings

        embedding_model = OpenAIEmbeddings(
            model=EMBEDDING_MODEL
        )


        # 6. Crear vectorstore y almacenar documentos
        vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embedding_model,
            collection_name="contratos",
            persist_directory=DB_PATH
        )

        logger.info(
            "Proceso terminado. PDFs: %s | Chunks: %s",
            len(pdf_files),
            len(chunks)
        )

        return {
            "success": True,
            "documents": len(pdf_files),
            "chunks": len(chunks)
        }

    except Exception as e:
        logger.exception("Error procesando documentos")

        return {
            "success": False,
            "error": str(e)
        }


load_documents()
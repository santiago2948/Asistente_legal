from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain.retrievers.multi_query import MultiQueryRetriever
from langchain.retrievers import EnsembleRetriever
import streamlit as st

from config import *
from prompts import *


# @st.cache_resource
def format_docs(docs):
    """Agrega metadata y contexto a los chunks para facilitar la contextualizacion del llm"""
    formatted = []

    for i, doc in enumerate(docs,1):
        header = f"[Fragmmento {i}]"
        if doc.metadata:
            if 'source' in doc.metadata:
                source = doc.metadata['source'].split("\\")[-1] if doc.metadata["source"] else doc.metadata['source']
                header+=f"Fuente: {source}"
            if "page" in doc.metadata:
                header+=f"pagina: {doc.metadata['page']}"

        content = doc.page_content.strip()
        formatted.append(f"header: {header} \n {content}")

    return "\n\n".join(formatted)

# @st.cache_resource
def inicialize_RAG_system():
    """Inicializa todas las funciones y parametros necesarios para que funcione le sistema RAG"""
    # vector store
    vector_store = Chroma(
        embedding_function=OpenAIEmbeddings(model=EMBEDDING_MODEL),
        collection_name="contratos",
        persist_directory=DB_PATH
    )

    # Modelos
    llm_query = ChatOpenAI(model=QUERY_MODEL, temperature=0)
    llm_generation = ChatOpenAI(model=GENERATION_MODEL, temperature=0)

    # retriver MMR
    base_retriver = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": SEARCH_K,}
    )

    # Retriver con similitud del coseno

    similarity_retriver = vector_store.as_retriever(
        search_type=SEARCH_TYPE,
                search_kwargs={
                    "k": SEARCH_K,
                    "lambda_mult":MMR_DIVERSITY_LAMBDA,
                    "fetch_k":MMR_FETCH_K
                }
    )

    multi_query_prompt = PromptTemplate.from_template(MULTI_QUERY_PROMPT)


    # multiquery retriver

    mmr_miltitriver = MultiQueryRetriever.from_llm(
        retriever=base_retriver,
        llm=llm_query,
        prompt=multi_query_prompt
    )

    # Ensemble retriver que commbina similarity y mmr

    if ENABLE_HIBRID_SEARCH: 
        final_retriver = EnsembleRetriever(
            retrievers=[mmr_miltitriver, similarity_retriver],
            weights=[0.7, 0.3],
            #similarity_threshold=SIMILARITY_THRESHOLD
        )
    else:
        final_retriver= mmr_miltitriver

    prompt = PromptTemplate.from_template(RAG_TEMPLATE)

    

    rag_chain = (
        {
            "context": final_retriver | format_docs,
            "question": RunnablePassthrough()
        }
        | prompt 
        | llm_generation 
        | StrOutputParser()
    )

    return rag_chain, mmr_miltitriver


def query_rag(question):
    try: 
        rag_chain, retriver = inicialize_RAG_system()

        #obtenr respuesta

        respuesta = rag_chain.invoke(question)

        #obtener los documentos para mostrarlos

        docs = retriver.invoke(question)

        docs_info = []

        for i, doc in enumerate(docs[:SEARCH_K], 1):
            doc_info = {
                "fragmento": i,
                "contenido": doc.page_content[:1000] + "..." if len(doc.page_content)>1000 else doc.page_content,
                "fuente": doc.metadata.get("source", "not found").split("\\")[-1],
                "pagina": doc.metadata.get("page_label", "not found")
            }

            docs_info.append(doc_info)

        return respuesta, docs_info
    except Exception as e:
        error_m = f"Ha ocurrido un error {e}"
        return error_m, []

def get_retriever_info():
    """ obtiene informacion sobre la configuracion del retriver"""
    return {
            "tipo": f"{SEARCH_TYPE.upper()} + Multiretriver" + ("+ Hybrid" if ENABLE_HIBRID_SEARCH else ""),
            "documentos": SEARCH_K,
            "diversidad": MMR_DIVERSITY_LAMBDA,
            "candidatos": MMR_FETCH_K,
            "umbral": SIMILARITY_THRESHOLD if ENABLE_HIBRID_SEARCH else "N/A"
    }
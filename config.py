
DB_PATH = "./data/chroma_db"

EMBEDDING_MODEL = "text-embedding-3-large"

QUERY_MODEL = "gpt-4o-mini"
GENERATION_MODEL = "gpt-4o"

# configuracion del retriver
SEARCH_TYPE = "mmr"
MMR_DIVERSITY_LAMBDA = 0.7 
MMR_FETCH_K = 20
SEARCH_K = 2

# configuracion alternativa para retriver hibrido
ENABLE_HIBRID_SEARCH = True
SIMILARITY_THRESHOLD = 0.75
MAX_PROMPT_LENGTH = 5000
MAX_CONTEXT_TOKENS = 4096
MAX_PREDICT_TOKENS = 256

OLLAMA_TIMEOUT = 30
RAG_TOP_K = 3
RAG_MIN_SCORE = 0.3
EMBEDDINGS_BATCH_SIZE = 100

DATABASE_PATH = "data/localscript.db"
CHROMA_PERSIST_DIR = "data/chromadb"

SYSTEM_PROMPTS_DIR = "config/system_prompts"

PIPELINES = ["plan", "build", "quick"]

STATUS_TYPES = ["thinking", "generating", "validating", "complete"]
WS_EVENT_TYPES = ["text", "code", "question", "status", "error"]
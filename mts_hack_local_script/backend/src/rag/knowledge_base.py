from pydantic import BaseModel
from typing import List, Optional
import logging
from pathlib import Path
import json

logger = logging.getLogger(__name__)


class KBInitRequest(BaseModel):
    force_reload: bool = False
    include_public: bool = True
    include_local_md: bool = True


class KBStatus(BaseModel):
    collections: List[str]
    total_documents: int
    ready: bool
    error: Optional[str] = None


COLLECTIONS = {
    "lua_examples": {
        "source": "public_examples",
        "description": "Public LuaScript examples"
    },
    "lua_patterns": {
        "source": "system_patterns",
        "description": "Common Lua patterns"
    },
    "domain_knowledge": {
        "source": "project_local_md",
        "description": "Project-specific knowledge"
    }
}


class KnowledgeBase:
    """RAG Knowledge Base management - sources, initialization"""

    def __init__(self, config, embeddings_manager, vector_store):
        self.config = config
        self.embeddings = embeddings_manager
        self.vector_store = vector_store
        self._initialized = False

    def initialize(self, request: KBInitRequest) -> KBStatus:
        """Initialize knowledge base with sources"""
        try:
            collections_created: List[str] = []
            total_docs = 0

            # 1. Load public examples
            if request.include_public:
                docs, embeddings = self._load_public_examples()
                if docs:
                    from .vector_store import VectorStoreRequest
                    add_request = VectorStoreRequest(
                        collection_name="lua_examples",
                        documents=docs,
                        embeddings=embeddings,
                        metadatas=[{"source": "public_examples"}] * len(docs)
                    )
                    response = self.vector_store.add_documents(add_request)
                    total_docs += len(docs)
                    collections_created.append("lua_examples")

            # 2. Load system patterns
            patterns = self._load_system_patterns()
            if patterns:
                pattern_texts = [p["text"] for p in patterns]
                pattern_embeds = self._embed_texts(pattern_texts)

                if pattern_embeds:
                    from .vector_store import VectorStoreRequest
                    add_request = VectorStoreRequest(
                        collection_name="lua_patterns",
                        documents=pattern_texts,
                        embeddings=pattern_embeds,
                        metadatas=[{"source": "system_patterns"}] * len(pattern_texts)
                    )
                    response = self.vector_store.add_documents(add_request)
                    total_docs += len(pattern_texts)
                    collections_created.append("lua_patterns")

            # 3. Load local.md if exists
            if request.include_local_md:
                local_md_docs = self._load_local_md()
                if local_md_docs:
                    from .vector_store import VectorStoreRequest
                    add_request = VectorStoreRequest(
                        collection_name="domain_knowledge",
                        documents=local_md_docs,
                        embeddings=None,
                        metadatas=[{"source": "project_local_md"}] * len(local_md_docs)
                    )
                    response = self.vector_store.add_documents(add_request)
                    total_docs += len(local_md_docs)
                    collections_created.append("domain_knowledge")

            self._initialized = True

            return KBStatus(
                collections=collections_created,
                total_documents=total_docs,
                ready=True
            )

        except Exception as e:
            logger.error(f"Knowledge base init error: {e}")
            return KBStatus(
                collections=[],
                total_documents=0,
                ready=False,
                error=str(e)
            )

    def _load_public_examples(self) -> tuple[List[str], List[List[float]]]:
        """Load public examples from data folder"""
        examples_path = Path("data/rag/public_examples.json")

        if not examples_path.exists():
            logger.warning(f"Public examples not found: {examples_path}")
            return [], []

        try:
            with open(examples_path, 'r', encoding='utf-8') as f:
                examples = json.load(f)

            documents = [ex["code"] for ex in examples]
            embeddings = self._embed_texts(documents)

            return documents, embeddings
        except Exception as e:
            logger.error(f"Failed to load public examples: {e}")
            return [], []

    def _load_system_patterns(self) -> List[dict]:
        """Load system patterns - common Lua patterns"""
        patterns = [
            {
                "text": "return wf.vars.array[#wf.vars.array]",
                "pattern": "last_element",
                "description": "Get last element of array"
            },
            {
                "text": "for i = 1, #wf.vars.array do end",
                "pattern": "array_iteration",
                "description": "Iterate over array"
            },
            {
                "text": "if wf.vars.x ~= nil then end",
                "pattern": "nil_check",
                "description": "Check for nil value"
            },
            {
                "text": "table.insert(wf.vars.array, value)",
                "pattern": "table_insert",
                "description": "Insert into array"
            },
            {
                "text": "local result = {} for k, v in pairs(wf.vars.obj) do result[k] = v end",
                "pattern": "pair_iteration",
                "description": "Iterate over key-value pairs"
            },
        ]
        return patterns

    def _load_local_md(self) -> List[str]:
        """Load from project local.md"""
        local_md_path = Path(self.config.PROJECT_PATH) / "local.md"

        if not local_md_path.exists():
            return []

        try:
            with open(local_md_path, 'r', encoding='utf-8') as f:
                content = f.read()

            chunks: List[str] = []
            for section in content.split("## "):
                if section.strip():
                    chunks.append(section.strip())

            return chunks
        except Exception as e:
            logger.error(f"Failed to load local.md: {e}")
            return []

    def _embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for texts"""
        if not texts:
            return []

        from .embeddings_manager import EmbeddingsRequest
        request = EmbeddingsRequest(texts=texts)
        response = self.embeddings.encode(request)
        return response.embeddings

    def add_project_examples(self, documents: List[str], source: str = "user_feedback") -> KBStatus:
        """Add user project examples to knowledge base"""
        try:
            if not documents:
                return KBStatus(collections=[], total_documents=0, ready=True)

            embeddings = self._embed_texts(documents)
            if not embeddings:
                return KBStatus(collections=[], total_documents=0, ready=False, error="Failed to generate embeddings")

            from .vector_store import VectorStoreRequest
            add_request = VectorStoreRequest(
                collection_name="domain_knowledge",
                documents=documents,
                embeddings=embeddings,
                metadatas=[{"source": source}] * len(documents)
            )
            response = self.vector_store.add_documents(add_request)

            return KBStatus(
                collections=["domain_knowledge"],
                total_documents=len(documents),
                ready=True
            )
        except Exception as e:
            logger.error(f"Failed to add project examples: {e}")
            return KBStatus(
                collections=[],
                total_documents=0,
                ready=False,
                error=str(e)
            )

    def is_ready(self) -> bool:
        """Check if knowledge base is initialized"""
        return self._initialized

    def get_status(self) -> KBStatus:
        """Get current status"""
        try:
            collections = self.vector_store.list_collections()
            total = sum(self.vector_store.get_collection_count(c) for c in collections)
            return KBStatus(
                collections=collections,
                total_documents=total,
                ready=self._initialized
            )
        except Exception as e:
            return KBStatus(
                collections=[],
                total_documents=0,
                ready=False,
                error=str(e)
            )
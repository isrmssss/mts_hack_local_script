from pydantic import BaseModel
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class RetrievalRequest(BaseModel):
    query: str
    collection_name: str = "lua_examples"
    top_k: int = 3
    min_score: float = 0.3
    filters: Optional[dict] = None


class RetrievalResult(BaseModel):
    documents: List[str]
    scores: List[float]
    sources: List[str]
    metadata: List[dict]


class RetrievalResponse(BaseModel):
    results: List[RetrievalResult]
    total_found: int
    query: str
    error: Optional[str] = None


class Retriever:
    """Retrieval logic combining embeddings + vector store"""

    def __init__(self, config, embeddings_manager, vector_store):
        self.config = config
        self.embeddings = embeddings_manager
        self.vector_store = vector_store
        self.default_top_k = config.RAG_TOP_K
        self.min_score = config.RAG_MIN_SCORE

    def retrieve(self, query: str, top_k: int = 0, min_score: float = 0.0, collection_name: str = "") -> dict:
        """Retrieve documents by query - simple dict-based interface for pipelines"""
        request = RetrievalRequest(
            query=query,
            collection_name=collection_name if collection_name else "lua_examples",
            top_k=top_k if top_k > 0 else self.default_top_k,
            min_score=min_score if min_score > 0 else self.min_score
        )
        response = self._retrieve_impl(request)
        
        return {
            'documents': [r.documents[0] if r.documents else "" for r in response.results],
            'scores': [r.scores[0] if r.scores else 0.0 for r in response.results],
            'sources': [r.sources[0] if r.sources else "unknown" for r in response.results],
            'total_found': response.total_found,
            'error': response.error
        }

    def retrieve_with_pydantic(self, request: RetrievalRequest) -> RetrievalResponse:
        """Pydantic-based retrieve for detailed control"""
        return self._retrieve_impl(request)

    def _retrieve_impl(self, request: RetrievalRequest) -> RetrievalResponse:
        """Retrieve relevant documents by similarity"""
        try:
            # 1. Generate embedding for query
            from .embeddings_manager import EmbeddingsRequest
            embed_request = EmbeddingsRequest(texts=[request.query])
            embed_response = self.embeddings.encode(embed_request)

            if embed_response.error:
                return RetrievalResponse(
                    results=[],
                    total_found=0,
                    query=request.query,
                    error=embed_response.error
                )

            query_embedding = embed_response.embeddings[0]

            # 2. Search in vector store
            from .vector_store import SearchRequest
            search_request = SearchRequest(
                collection_name=request.collection_name,
                query_embedding=query_embedding,
                n_results=request.top_k,
                where=request.filters
            )
            search_response = self.vector_store.search(search_request)

            # 3. Filter by min_score and convert to results
            results: List[RetrievalResult] = []
            documents = search_response.documents[0] if search_response.documents else []
            distances = search_response.distances[0] if search_response.distances else []
            metadatas = search_response.metadatas[0] if search_response.metadatas else []

            for doc, dist, meta in zip(documents, distances, metadatas):
                similarity = 1.0 - dist  # Convert distance to similarity
                if similarity >= request.min_score:
                    results.append(RetrievalResult(
                        documents=[doc],
                        scores=[similarity],
                        sources=[meta.get("source", "unknown")],
                        metadata=[meta]
                    ))

            if not results:
                logger.info(f"No results found for query: {request.query}")

            return RetrievalResponse(
                results=results,
                total_found=len(results),
                query=request.query
            )

        except Exception as e:
            logger.error(f"Retrieval error: {e}")
            return RetrievalResponse(
                results=[],
                total_found=0,
                query=request.query,
                error=str(e)
            )

    def retrieve_simple(self, query: str, collection: str = "lua_examples") -> dict:
        """Convenience method with default params"""
        return self.retrieve(query, collection_name=collection)

    def retrieve_with_project_context(
        self,
        query: str,
        local_md: str
    ) -> dict:
        """Retrieve with project local.md as additional context"""
        result = self.retrieve(query)
        if result['total_found'] == 0:
            result = self.retrieve(query, collection_name="domain_knowledge")
        return result
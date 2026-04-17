from pydantic import BaseModel
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class VectorStoreRequest(BaseModel):
    collection_name: str
    documents: Optional[List[str]] = None
    embeddings: Optional[List[List[float]]] = None
    metadatas: Optional[List[dict]] = None
    ids: Optional[List[str]] = None


class VectorStoreResponse(BaseModel):
    success: bool
    ids: Optional[List[str]]
    count: int
    error: Optional[str] = None


class SearchRequest(BaseModel):
    collection_name: str
    query_embedding: List[float]
    n_results: int = 3
    where: Optional[dict] = None


class SearchResponse(BaseModel):
    ids: List[List[str]]
    documents: List[List[str]]
    distances: List[List[float]]
    metadatas: List[List[dict]]


class VectorStore:
    """ChromaDB wrapper for vector storage"""

    def __init__(self, config):
        self.config = config
        self.persist_dir = config.CHROMA_PERSIST_DIR
        self._client = None

    def _get_client(self):
        """Get or create ChromaDB client"""
        if self._client is None:
            try:
                import chromadb
                from chromadb.config import Settings
                self._client = chromadb.Client(Settings(
                    persist_directory=self.persist_dir,
                    anonymized_telemetry=False
                ))
            except ImportError as e:
                logger.error(f"Failed to import chromadb: {e}")
                raise
        return self._client

    def create_collection(self, name: str, metadata: Optional[dict] = None):
        """Create or get collection"""
        try:
            client = self._get_client()
            collection = client.get_or_create_collection(
                name=name,
                metadata=metadata or {"description": name}
            )
            return collection
        except Exception as e:
            logger.error(f"Create collection error: {e}")
            raise

    def add_documents(self, request: VectorStoreRequest) -> VectorStoreResponse:
        """Add documents to collection"""
        try:
            client = self._get_client()
            collection = client.get_or_create_collection(
                name=request.collection_name
            )

            documents = request.documents or []
            embeddings = request.embeddings or []
            metadatas = request.metadatas or [{}] * len(documents)
            ids = request.ids or [f"doc_{i}" for i in range(len(documents))]

            if documents and embeddings:
                collection.add(
                    documents=documents,
                    embeddings=embeddings,
                    metadatas=metadatas,
                    ids=ids
                )

            count = collection.count()

            return VectorStoreResponse(
                success=True,
                ids=ids,
                count=count
            )

        except Exception as e:
            logger.error(f"Add documents error: {e}")
            return VectorStoreResponse(
                success=False,
                ids=None,
                count=0,
                error=str(e)
            )

    def add_documents_without_embeddings(
        self,
        collection_name: str,
        documents: List[str],
        metadatas: Optional[List[dict]] = None,
        ids: Optional[List[str]] = None
    ) -> VectorStoreResponse:
        """Add text documents without pre-computed embeddings"""
        try:
            client = self._get_client()
            collection = client.get_or_create_collection(
                name=collection_name
            )

            metadatas = metadatas or [{}] * len(documents)
            ids = ids or [f"doc_{i}" for i in range(len(documents))]

            if documents:
                collection.add(
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )

            count = collection.count()

            return VectorStoreResponse(
                success=True,
                ids=ids,
                count=count
            )

        except Exception as e:
            logger.error(f"Add documents error: {e}")
            return VectorStoreResponse(
                success=False,
                ids=None,
                count=0,
                error=str(e)
            )

    def search(self, request: SearchRequest) -> SearchResponse:
        """Search by similarity"""
        try:
            client = self._get_client()
            collection = client.get_or_create_collection(
                name=request.collection_name
            )

            results = collection.query(
                query_embeddings=[request.query_embedding],
                n_results=request.n_results,
                where=request.where
            )

            return SearchResponse(
                ids=results.get("ids", [[]]),
                documents=results.get("documents", [[]]),
                distances=results.get("distances", [[1.0]]),
                metadatas=results.get("metadatas", [[]])
            )

        except Exception as e:
            logger.error(f"Search error: {e}")
            return SearchResponse(
                ids=[[]],
                documents=[[]],
                distances=[[1.0]],
                metadatas=[[]]
            )

    def delete_collection(self, name: str):
        """Delete collection"""
        try:
            client = self._get_client()
            client.delete_collection(name)
            logger.info(f"Deleted collection: {name}")
        except Exception as e:
            logger.error(f"Delete error: {e}")

    def get_collection_count(self, name: str) -> int:
        """Get document count in collection"""
        try:
            client = self._get_client()
            collection = client.get_or_create_collection(name=name)
            return collection.count()
        except Exception as e:
            logger.error(f"Get count error: {e}")
            return 0

    def list_collections(self) -> List[str]:
        """List all collections"""
        try:
            client = self._get_client()
            return [c.name for c in client.list_collections()]
        except Exception as e:
            logger.error(f"List collections error: {e}")
            return []
from pydantic import BaseModel
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class DocProcessRequest(BaseModel):
    document: str
    source: str
    chunk_size: int = 500
    overlap: int = 50


class DocProcessResponse(BaseModel):
    chunks: List[str]
    metadatas: List[dict]
    total_chunks: int
    error: Optional[str] = None


class SimpleTokenizer:
    """Simple tokenizer (~1 token per 4 chars)"""

    def tokenize(self, text: str) -> List[str]:
        if not text:
            return []
        return text.split()

    def count_tokens(self, text: str) -> int:
        if not text:
            return 0
        return len(text) // 4 + 1


class DocumentProcessor:
    """Process documents for RAG indexing - chunking, metadata"""

    def __init__(self, config):
        self.config = config
        self.tokenizer = SimpleTokenizer()

    def process(self, request: DocProcessRequest) -> DocProcessResponse:
        """Process document into chunks"""
        try:
            document = request.document
            token_count = self.tokenizer.count_tokens(document)

            if token_count <= request.chunk_size:
                return DocProcessResponse(
                    chunks=[document],
                    metadatas=[{
                        "source": request.source,
                        "chunk_index": 0,
                        "total_chunks": 1
                    }],
                    total_chunks=1
                )

            chunks: List[str] = []
            metadatas: List[dict] = []

            chars_per_chunk = request.chunk_size * 4

            i = 0
            chunk_index = 0
            while i < len(document):
                chunk = document[i:i + chars_per_chunk]
                if chunk.strip():
                    chunks.append(chunk)
                    metadatas.append({
                        "source": request.source,
                        "chunk_index": chunk_index,
                        "total_chunks": -1
                    })
                    chunk_index += 1

                if len(chunk) < chars_per_chunk:
                    break

                i += chars_per_chunk - request.overlap

            total = len(chunks)
            for meta in metadatas:
                meta["total_chunks"] = total

            return DocProcessResponse(
                chunks=chunks,
                metadatas=metadatas,
                total_chunks=total
            )

        except Exception as e:
            logger.error(f"Document processing error: {e}")
            return DocProcessResponse(
                chunks=[],
                metadatas=[],
                total_chunks=0,
                error=str(e)
            )

    def process_batch(self, documents: List[str], source: str) -> DocProcessResponse:
        """Process multiple documents"""
        all_chunks: List[str] = []
        all_metadatas: List[dict] = []

        for doc in documents:
            result = self.process(DocProcessRequest(
                document=doc,
                source=source
            ))
            all_chunks.extend(result.chunks)
            all_metadatas.extend(result.metadatas)

        return DocProcessResponse(
            chunks=all_chunks,
            metadatas=all_metadatas,
            total_chunks=len(all_chunks)
        )
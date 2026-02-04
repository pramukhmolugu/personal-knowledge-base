"""
Vector store module using ChromaDB for document storage and retrieval.
"""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import uuid
from datetime import datetime


class VectorStore:
    """ChromaDB-based vector store for document chunks."""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        Initialize the vector store.
        
        Args:
            persist_directory: Directory to persist the database
        """
        self.client = chromadb.Client(Settings(
            persist_directory=persist_directory,
            anonymized_telemetry=False
        ))
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="knowledge_base",
            metadata={"description": "Personal knowledge base documents"}
        )
    
    def add_document(
        self,
        doc_id: str,
        filename: str,
        chunks: List[Dict],
        embeddings: List[List[float]]
    ):
        """
        Add a document's chunks to the vector store.
        
        Args:
            doc_id: Unique document ID
            filename: Original filename
            chunks: List of chunk dictionaries
            embeddings: List of embedding vectors
        """
        ids = []
        texts = []
        metadatas = []
        embed_list = []
        
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            chunk_id = f"{doc_id}_chunk_{i}"
            ids.append(chunk_id)
            texts.append(chunk['text'])
            metadatas.append({
                'doc_id': doc_id,
                'filename': filename,
                'chunk_id': chunk['chunk_id'],
                'start_pos': chunk['start_pos'],
                'end_pos': chunk['end_pos'],
                'upload_time': datetime.now().isoformat()
            })
            embed_list.append(embedding)
        
        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embed_list,
            metadatas=metadatas
        )
    
    def query(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        doc_id: Optional[str] = None
    ) -> Dict:
        """
        Query the vector store for similar chunks.
        
        Args:
            query_embedding: Query embedding vector
            n_results: Number of results to return
            doc_id: Optional document ID to filter results
            
        Returns:
            Dictionary with results
        """
        where_filter = {"doc_id": doc_id} if doc_id else None
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter
        )
        
        return results
    
    def delete_document(self, doc_id: str):
        """
        Delete all chunks for a document.
        
        Args:
            doc_id: Document ID to delete
        """
        # Get all chunk IDs for this document
        results = self.collection.get(
            where={"doc_id": doc_id}
        )
        
        if results['ids']:
            self.collection.delete(ids=results['ids'])
    
    def list_documents(self) -> List[Dict]:
        """
        List all unique documents in the store.
        
        Returns:
            List of document metadata
        """
        # Get all items
        all_items = self.collection.get()
        
        # Extract unique documents
        docs = {}
        for metadata in all_items['metadatas']:
            doc_id = metadata['doc_id']
            if doc_id not in docs:
                docs[doc_id] = {
                    'doc_id': doc_id,
                    'filename': metadata['filename'],
                    'upload_time': metadata['upload_time']
                }
        
        return list(docs.values())
    
    def get_document_count(self) -> int:
        """Get total number of unique documents."""
        return len(self.list_documents())
    
    def get_chunk_count(self) -> int:
        """Get total number of chunks."""
        return self.collection.count()


# Global instance
_vector_store = None


def get_vector_store() -> VectorStore:
    """Get or create the global vector store instance."""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store

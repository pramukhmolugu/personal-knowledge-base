"""
RAG (Retrieval-Augmented Generation) engine for question answering.
"""
import os
from typing import Dict, List
from openai import OpenAI
from dotenv import load_dotenv
from embeddings import get_embedding_generator
from vector_store import get_vector_store

# Load environment variables
load_dotenv()


class RAGEngine:
    """RAG engine for answering questions using retrieved context."""
    
    def __init__(self):
        """Initialize the RAG engine."""
        self.embedding_generator = get_embedding_generator()
        self.vector_store = get_vector_store()
        
        # Initialize OpenRouter client
        api_key = os.getenv('OPENROUTER_API_KEY')
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment variables")
        
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )
        
        self.model = os.getenv('OPENROUTER_MODEL', 'meta-llama/llama-3.3-70b-instruct')
    
    def retrieve_context(self, query: str, n_results: int = 5) -> Dict:
        """
        Retrieve relevant context chunks for a query.
        
        Args:
            query: User's question
            n_results: Number of chunks to retrieve
            
        Returns:
            Dictionary with chunks and metadata
        """
        # Generate query embedding
        query_embedding = self.embedding_generator.generate_embedding(query)
        
        # Search vector store
        results = self.vector_store.query(
            query_embedding=query_embedding,
            n_results=n_results
        )
        
        return results
    
    def format_context(self, results: Dict) -> tuple[str, List[Dict]]:
        """
        Format retrieved chunks into context string.
        
        Args:
            results: Results from vector store query
            
        Returns:
            Tuple of (formatted context string, source citations)
        """
        if not results['documents'] or not results['documents'][0]:
            return "", []
        
        context_parts = []
        sources = []
        
        for i, (doc, metadata) in enumerate(zip(results['documents'][0], results['metadatas'][0])):
            context_parts.append(f"[Source {i+1}: {metadata['filename']}]\n{doc}\n")
            sources.append({
                'filename': metadata['filename'],
                'chunk_id': metadata['chunk_id'],
                'text_preview': doc[:200] + '...' if len(doc) > 200 else doc
            })
        
        context = "\n---\n".join(context_parts)
        return context, sources
    
    def generate_answer(self, query: str, context: str) -> str:
        """
        Generate answer using LLM with retrieved context.
        
        Args:
            query: User's question
            context: Retrieved context
            
        Returns:
            Generated answer
        """
        system_prompt = """You are a helpful assistant that answers questions based on the provided context from the user's personal knowledge base.

Instructions:
- Answer the question using ONLY the information from the provided context
- If the context doesn't contain enough information to answer the question, say so clearly
- Cite which source you're using when possible (e.g., "According to Source 1...")
- Be concise but thorough
- If you're not certain about something, express that uncertainty"""

        user_prompt = f"""Context from knowledge base:

{context}

---

Question: {query}

Please answer the question based on the context above."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Error generating answer: {str(e)}")
    
    def answer_question(self, query: str, n_results: int = 5) -> Dict:
        """
        Answer a question using RAG.
        
        Args:
            query: User's question
            n_results: Number of context chunks to retrieve
            
        Returns:
            Dictionary with answer and sources
        """
        # Retrieve context
        results = self.retrieve_context(query, n_results)
        
        # Format context and get sources
        context, sources = self.format_context(results)
        
        if not context:
            return {
                'answer': "I couldn't find any relevant information in your knowledge base to answer this question. Please make sure you've uploaded relevant documents.",
                'sources': []
            }
        
        # Generate answer
        answer = self.generate_answer(query, context)
        
        return {
            'answer': answer,
            'sources': sources
        }


# Global instance
_rag_engine = None


def get_rag_engine() -> RAGEngine:
    """Get or create the global RAG engine instance."""
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine()
    return _rag_engine

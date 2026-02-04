"""
FastAPI backend server for Personal Knowledge Base.
"""
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import os
import uuid
import shutil
from typing import Optional

from document_processor import process_document, chunk_text
from embeddings import get_embedding_generator
from vector_store import get_vector_store
from rag_engine import get_rag_engine

app = FastAPI(title="Personal Knowledge Base API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend files
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

# Directories
UPLOAD_DIR = "../uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.txt'}


class QueryRequest(BaseModel):
    """Request model for querying the knowledge base."""
    query: str
    n_results: Optional[int] = 5


@app.get("/")
async def root():
    """Serve the main page."""
    return FileResponse("../frontend/index.html")


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a document to the knowledge base.
    
    Args:
        file: Uploaded file
        
    Returns:
        Success message with document ID
    """
    try:
        # Validate file extension
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # Generate unique document ID
        doc_id = str(uuid.uuid4())
        
        # Save uploaded file
        file_path = os.path.join(UPLOAD_DIR, f"{doc_id}_{file.filename}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process document
        print(f"Processing document: {file.filename}")
        text = process_document(file_path)
        
        # Chunk text
        chunks = chunk_text(text)
        print(f"Created {len(chunks)} chunks")
        
        # Generate embeddings
        embedding_gen = get_embedding_generator()
        chunk_texts = [chunk['text'] for chunk in chunks]
        embeddings = embedding_gen.generate_embeddings(chunk_texts)
        
        # Store in vector database
        vector_store = get_vector_store()
        vector_store.add_document(
            doc_id=doc_id,
            filename=file.filename,
            chunks=chunks,
            embeddings=embeddings
        )
        
        print(f"Document {file.filename} successfully added to knowledge base")
        
        return {
            "success": True,
            "message": f"Document '{file.filename}' uploaded successfully",
            "doc_id": doc_id,
            "chunks_created": len(chunks)
        }
    
    except Exception as e:
        print(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query")
async def query_knowledge_base(request: QueryRequest):
    """
    Query the knowledge base with a question.
    
    Args:
        request: Query request with question
        
    Returns:
        Answer and source citations
    """
    try:
        # Check if API key is configured
        if not os.getenv('OPENROUTER_API_KEY'):
            raise HTTPException(
                status_code=400,
                detail="OpenRouter API key not configured. Please set OPENROUTER_API_KEY in .env file."
            )
        
        # Get RAG engine and answer question
        rag_engine = get_rag_engine()
        result = rag_engine.answer_question(
            query=request.query,
            n_results=request.n_results
        )
        
        return {
            "success": True,
            "answer": result['answer'],
            "sources": result['sources']
        }
    
    except Exception as e:
        print(f"Error querying knowledge base: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents")
async def list_documents():
    """
    List all documents in the knowledge base.
    
    Returns:
        List of documents with metadata
    """
    try:
        vector_store = get_vector_store()
        documents = vector_store.list_documents()
        
        return {
            "success": True,
            "documents": documents,
            "total_count": len(documents)
        }
    
    except Exception as e:
        print(f"Error listing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """
    Delete a document from the knowledge base.
    
    Args:
        doc_id: Document ID to delete
        
    Returns:
        Success message
    """
    try:
        vector_store = get_vector_store()
        vector_store.delete_document(doc_id)
        
        # Also delete the uploaded file if it exists
        for file in os.listdir(UPLOAD_DIR):
            if file.startswith(doc_id):
                os.remove(os.path.join(UPLOAD_DIR, file))
                break
        
        return {
            "success": True,
            "message": "Document deleted successfully"
        }
    
    except Exception as e:
        print(f"Error deleting document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats")
async def get_stats():
    """
    Get knowledge base statistics.
    
    Returns:
        Statistics about the knowledge base
    """
    try:
        vector_store = get_vector_store()
        
        return {
            "success": True,
            "stats": {
                "total_documents": vector_store.get_document_count(),
                "total_chunks": vector_store.get_chunk_count()
            }
        }
    
    except Exception as e:
        print(f"Error getting stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    print("Starting Personal Knowledge Base server...")
    print("Open http://localhost:8000 in your browser")
    uvicorn.run(app, host="0.0.0.0", port=8000)

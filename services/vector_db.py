import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
import uuid
from config import get_settings

settings = get_settings()


class VectorDBService:
    """Service for managing vector embeddings in ChromaDB"""
    
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.vector_db_dir,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name="resumes",
            metadata={"hnsw:space": "cosine"}
        )
        self.embedding_model = SentenceTransformer(settings.embedding_model)
    
    def add_resume(self, text: str, metadata: Dict) -> str:
        """
        Add resume text to vector database
        
        Args:
            text: Extracted text from resume
            metadata: Metadata dict containing filename, timestamp, etc.
        
        Returns:
            Document ID in vector database
        """
        doc_id = str(uuid.uuid4())
        
        # Create embedding
        embedding = self.embedding_model.encode(text).tolist()
        
        # Add to ChromaDB
        self.collection.add(
            embeddings=[embedding],
            documents=[text],
            metadatas=[metadata],
            ids=[doc_id]
        )
        
        return doc_id
    
    def search_similar(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search for similar resumes based on query text
        
        Args:
            query: Search query text
            n_results: Number of results to return
        
        Returns:
            List of similar documents with metadata
        """
        query_embedding = self.embedding_model.encode(query).tolist()
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Format results
        formatted_results = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                formatted_results.append({
                    'id': results['ids'][0][i],
                    'document': results['documents'][0][i] if results['documents'] else None,
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else None,
                    'distance': results['distances'][0][i] if results['distances'] else None
                })
        
        return formatted_results
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get a specific document by ID"""
        try:
            result = self.collection.get(ids=[doc_id])
            if result['ids']:
                return {
                    'id': result['ids'][0],
                    'document': result['documents'][0] if result['documents'] else None,
                    'metadata': result['metadatas'][0] if result['metadatas'] else None
                }
            return None
        except Exception as e:
            print(f"Error retrieving document: {e}")
            return None
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document from vector database"""
        try:
            self.collection.delete(ids=[doc_id])
            return True
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False

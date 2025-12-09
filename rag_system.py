"""
RAG System Module
Handles vector embeddings, storage, and retrieval of relevant context
"""

import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import pickle
import os
from typing import List, Dict, Tuple


class RAGSystem:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize RAG system with embedding model
        Using a lightweight model for faster processing
        """
        print(f"Loading embedding model: {model_name}")
        self.embedding_model = SentenceTransformer(model_name)
        self.vector_store = None
        self.text_chunks = []
        self.index_file = "faiss_index.pkl"
        self.chunks_file = "text_chunks.pkl"
    
    def create_embeddings(self, text_chunks: List[Dict[str, str]]) -> np.ndarray:
        """Create embeddings for all text chunks"""
        texts = [chunk["text"] for chunk in text_chunks]
        print(f"Creating embeddings for {len(texts)} chunks...")
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        return embeddings
    
    def build_index(self, text_chunks: List[Dict[str, str]]):
        """Build FAISS index from text chunks"""
        self.text_chunks = text_chunks
        embeddings = self.create_embeddings(text_chunks)
        
        # Create FAISS index
        dimension = embeddings.shape[1]
        self.vector_store = faiss.IndexFlatL2(dimension)
        self.vector_store.add(embeddings.astype('float32'))
        
        print(f"Built FAISS index with {self.vector_store.ntotal} vectors")
    
    def save_index(self):
        """Save FAISS index and text chunks to disk"""
        if self.vector_store is not None:
            faiss.write_index(self.vector_store, "faiss_index.bin")
            with open(self.chunks_file, 'wb') as f:
                pickle.dump(self.text_chunks, f)
            print("Index saved to disk")
    
    def load_index(self) -> bool:
        """Load FAISS index and text chunks from disk"""
        if os.path.exists("faiss_index.bin") and os.path.exists(self.chunks_file):
            self.vector_store = faiss.read_index("faiss_index.bin")
            with open(self.chunks_file, 'rb') as f:
                self.text_chunks = pickle.load(f)
            print(f"Loaded index with {self.vector_store.ntotal} vectors")
            return True
        return False
    
    def retrieve_relevant_context(self, query: str, top_k: int = 3) -> List[Dict[str, str]]:
        """Retrieve most relevant text chunks for a query"""
        if self.vector_store is None or len(self.text_chunks) == 0:
            return []
        
        # Create query embedding
        query_embedding = self.embedding_model.encode([query])
        query_embedding = query_embedding.astype('float32')
        
        # Search in FAISS index
        k = min(top_k, self.vector_store.ntotal)
        distances, indices = self.vector_store.search(query_embedding, k)
        
        # Retrieve relevant chunks
        relevant_chunks = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.text_chunks):
                chunk = self.text_chunks[idx].copy()
                chunk["similarity_score"] = float(1 / (1 + distance))  # Convert distance to similarity
                relevant_chunks.append(chunk)
        
        return relevant_chunks
    
    def get_context_for_query(self, query: str, top_k: int = 3) -> str:
        """Get formatted context string for a query"""
        relevant_chunks = self.retrieve_relevant_context(query, top_k)
        
        if not relevant_chunks:
            return "No relevant information found in the admission booklet."
        
        context_parts = []
        for i, chunk in enumerate(relevant_chunks, 1):
            context_parts.append(f"[Context {i}]: {chunk['text']}")
        
        return "\n\n".join(context_parts)


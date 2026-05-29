"""
RAG Engine - Retrieval Augmented Generation
Handles document chunking, embeddings, and semantic search using FAISS
"""

import os
import pickle
import numpy as np
from typing import List, Dict, Tuple
import faiss
from sentence_transformers import SentenceTransformer


class RAGEngine:
    """
    RAG Engine for document processing and retrieval
    Uses FAISS for vector storage and SentenceTransformers for embeddings
    """
    
    def __init__(self, persist_directory="data/vectorstore"):
        """
        Initialize RAG engine
        
        Args:
            persist_directory: Directory to store FAISS indices and metadata
        """
        # Ensure directory exists
        os.makedirs(persist_directory, exist_ok=True)
        self.persist_directory = persist_directory
        
        # Initialize embedding model (sentence-transformers)
        # This model converts text to 384-dimensional vectors
        print("🔄 Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.embedding_dim = 384  # Dimension of all-MiniLM-L6-v2 embeddings
        
        # Storage for document data
        # Structure: {document_id: {'chunks': [...], 'index': faiss_index, 'embeddings': [...]}}
        self.documents = {}
        
        # Load existing indices if any
        self._load_indices()
        
        print("✅ RAG Engine initialized with FAISS")
    
    def process_document(self, document_id: str, text: str, chunk_size: int = 500, overlap: int = 50) -> int:
        """
        Process document: chunk text, create embeddings, build FAISS index
        
        Args:
            document_id: Unique document identifier
            text: Full document text
            chunk_size: Characters per chunk
            overlap: Overlap between chunks
            
        Returns:
            Number of chunks created
        """
        try:
            # Split text into chunks with overlap
            chunks = self._chunk_text(text, chunk_size, overlap)
            print(f"📄 Split document into {len(chunks)} chunks")
            
            if len(chunks) == 0:
                print("⚠️ No chunks created from document")
                return 0
            
            # Generate embeddings for each chunk
            print(f"🔢 Generating embeddings for {len(chunks)} chunks...")
            embeddings = self.embedding_model.encode(chunks, show_progress_bar=False)
            embeddings = np.array(embeddings).astype('float32')
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)
            
            # Create FAISS index (using Inner Product for normalized vectors = cosine similarity)
            index = faiss.IndexFlatIP(self.embedding_dim)
            index.add(embeddings)
            
            # Store document data
            self.documents[document_id] = {
                'chunks': chunks,
                'index': index,
                'embeddings': embeddings,
                'chunk_count': len(chunks)
            }
            
            # Persist to disk
            self._save_index(document_id)
            
            print(f"✅ Stored {len(chunks)} chunks in FAISS index")
            return len(chunks)
            
        except Exception as e:
            print(f"❌ Error processing document for RAG: {str(e)}")
            raise
    
    def retrieve_context(self, document_id: str, query: str = "", top_k: int = 5) -> str:
        """
        Retrieve relevant context from document using semantic search
        
        Args:
            document_id: Document to search in
            query: Search query (if empty, returns diverse chunks)
            top_k: Number of relevant chunks to retrieve
            
        Returns:
            Combined text from most relevant chunks
        """
        try:
            # Check if document exists
            if document_id not in self.documents:
                # Try loading from disk
                if not self._load_index(document_id):
                    print(f"⚠️ Document not found: {document_id}")
                    return ""
            
            doc_data = self.documents[document_id]
            chunks = doc_data['chunks']
            index = doc_data['index']
            
            # If no query, use diverse sampling strategy
            if not query or query.strip() == "":
                # Return evenly distributed chunks
                indices = self._get_diverse_chunks(len(chunks), top_k)
                retrieved_chunks = [chunks[i] for i in indices]
            else:
                # Generate query embedding
                query_embedding = self.embedding_model.encode([query], show_progress_bar=False)
                query_embedding = np.array(query_embedding).astype('float32')
                faiss.normalize_L2(query_embedding)
                
                # Search FAISS index for similar chunks
                top_k = min(top_k, len(chunks))  # Don't request more than available
                distances, indices = index.search(query_embedding, top_k)
                
                # Get retrieved chunks
                retrieved_chunks = [chunks[i] for i in indices[0]]
            
            # Combine retrieved chunks
            combined_context = "\n\n".join(retrieved_chunks)
            
            print(f"✅ Retrieved {len(retrieved_chunks)} relevant chunks")
            return combined_context
            
        except Exception as e:
            print(f"❌ Error retrieving context: {str(e)}")
            return ""
    
    def get_document_stats(self, document_id: str) -> Dict:
        """
        Get statistics about stored document chunks
        
        Args:
            document_id: Document identifier
            
        Returns:
            Dictionary with chunk count and other stats
        """
        try:
            if document_id not in self.documents:
                self._load_index(document_id)
            
            if document_id in self.documents:
                chunk_count = self.documents[document_id]['chunk_count']
                return {
                    'document_id': document_id,
                    'chunk_count': chunk_count,
                    'has_embeddings': True
                }
            else:
                return {
                    'document_id': document_id,
                    'chunk_count': 0,
                    'has_embeddings': False
                }
                
        except Exception as e:
            print(f"❌ Error getting document stats: {str(e)}")
            return {
                'document_id': document_id,
                'chunk_count': 0,
                'has_embeddings': False
            }
    
    def _chunk_text(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk in characters
            overlap: Overlap between chunks
            
        Returns:
            List of text chunks
        """
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]
            
            if chunk.strip():  # Only add non-empty chunks
                chunks.append(chunk)
            
            start += chunk_size - overlap
        
        return chunks
    
    def _get_diverse_chunks(self, total_chunks: int, num_chunks: int) -> List[int]:
        """
        Get evenly distributed chunk indices for diverse sampling
        
        Args:
            total_chunks: Total number of chunks available
            num_chunks: Number of chunks to select
            
        Returns:
            List of chunk indices
        """
        if num_chunks >= total_chunks:
            return list(range(total_chunks))
        
        # Evenly distribute indices
        step = total_chunks / num_chunks
        indices = [int(i * step) for i in range(num_chunks)]
        return indices
    
    def _save_index(self, document_id: str):
        """Save FAISS index and metadata to disk"""
        try:
            doc_data = self.documents[document_id]
            
            # Save FAISS index
            index_path = os.path.join(self.persist_directory, f"{document_id}.index")
            faiss.write_index(doc_data['index'], index_path)
            
            # Save metadata (chunks and embeddings)
            metadata_path = os.path.join(self.persist_directory, f"{document_id}.pkl")
            metadata = {
                'chunks': doc_data['chunks'],
                'chunk_count': doc_data['chunk_count']
            }
            with open(metadata_path, 'wb') as f:
                pickle.dump(metadata, f)
            
            print(f"💾 Saved index for document: {document_id}")
            
        except Exception as e:
            print(f"❌ Error saving index: {str(e)}")
    
    def _load_index(self, document_id: str) -> bool:
        """Load FAISS index and metadata from disk"""
        try:
            index_path = os.path.join(self.persist_directory, f"{document_id}.index")
            metadata_path = os.path.join(self.persist_directory, f"{document_id}.pkl")
            
            if not os.path.exists(index_path) or not os.path.exists(metadata_path):
                return False
            
            # Load FAISS index
            index = faiss.read_index(index_path)
            
            # Load metadata
            with open(metadata_path, 'rb') as f:
                metadata = pickle.load(f)
            
            # Reconstruct document data
            self.documents[document_id] = {
                'chunks': metadata['chunks'],
                'index': index,
                'embeddings': None,  # Not needed after index is built
                'chunk_count': metadata['chunk_count']
            }
            
            print(f"📂 Loaded index for document: {document_id}")
            return True
            
        except Exception as e:
            print(f"❌ Error loading index: {str(e)}")
            return False
    
    def _load_indices(self):
        """Load all existing indices on startup"""
        try:
            if not os.path.exists(self.persist_directory):
                return
            
            # Find all .index files
            for filename in os.listdir(self.persist_directory):
                if filename.endswith('.index'):
                    document_id = filename[:-6]  # Remove .index extension
                    self._load_index(document_id)
            
            if len(self.documents) > 0:
                print(f"📂 Loaded {len(self.documents)} existing indices")
                
        except Exception as e:
            print(f"❌ Error loading indices: {str(e)}")

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# Load the model once to keep it in memory
model = SentenceTransformer('all-MiniLM-L6-v2')

# FAISS Vector Store parameters
dimension = 384 # all-MiniLM-L6-v2 output dimension
index = faiss.IndexFlatL2(dimension)
stored_chunks = []

def generate_embeddings(texts: list[str]) -> np.ndarray:
    """Generates embeddings for a list of strings."""
    if not texts:
        return np.array([])
    embeddings = model.encode(texts)
    return np.array(embeddings).astype('float32')

def get_query_embedding(query: str) -> np.ndarray:
    """Generates an embedding for a single query string."""
    return generate_embeddings([query])

def store_chunks_in_faiss(chunks: list[str]):
    """Embeds and stores document chunks in the global FAISS index."""
    global stored_chunks, index
    
    # We might want to clear the index if we only support single document at a time
    # For now, let's reset it on new upload to keep it strictly 1 document context
    # as per standard simple RAG implementations, but the prompt says "handle multiple documents" optionally.
    # We will reset for simplicity of this initial MVP, or we can just append. 
    # Let's reset the index to ensure it answers ONLY from the newly uploaded document context if they re-upload,
    # or append if we want a cumulative context. We'll reset for clean state per document.
    
    index = faiss.IndexFlatL2(dimension)
    stored_chunks = chunks
    
    if not chunks:
        return
        
    embeddings = generate_embeddings(chunks)
    index.add(embeddings)

def search_similar_chunks(query: str, top_k: int = 3) -> list[str]:
    """Retrieves the top_k most similar chunks to the query."""
    if index.ntotal == 0:
        return []
        
    query_embedding = get_query_embedding(query)
    distances, indices = index.search(query_embedding, top_k)
    
    results = []
    # indices is a 2D array: [[idx1, idx2, idx3]]
    for idx in indices[0]:
        if idx != -1 and idx < len(stored_chunks):
            results.append(stored_chunks[idx])
            
    return results

def get_all_chunks() -> list[str]:
    return stored_chunks

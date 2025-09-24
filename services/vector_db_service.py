# services/vector_db_service.py

import chromadb
import uuid
# --- IMPORT THE EMBEDDING SERVICE ---
from services.embedding_service import embedding_service

class VectorDBService:
    def __init__(self, path="./chroma_db"):
        self.client = chromadb.PersistentClient(path=path)
        self.collection = self.client.get_or_create_collection(name="documents")
        print("VectorDB service initialized. Collection 'documents' is ready.")

    def add_documents(self, chunks: list, embeddings: list, filename: str):
        ids = [str(uuid.uuid4()) for _ in chunks]
        self.collection.add(
            embeddings=embeddings,
            documents=[chunk['content'] for chunk in chunks],
            metadatas=[{'source': filename, 'type': chunk['type']} for chunk in chunks],
            ids=ids
        )
        print(f"Added {len(chunks)} documents to the vector store from {filename}.")

    # --- NEW METHOD ---
    def query_documents(self, query_text: str, n_results: int = 5):
        """
        Queries the vector database for the most relevant document chunks.
        """
        # 1. Create an embedding for the user's query.
        # Note: embed_chunks expects a list of dicts.
        query_embedding = embedding_service.embed_chunks([{'content': query_text}])
        
        # 2. Query the collection.
        # Note: The query method expects the embeddings as a list of lists.
        results = self.collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=n_results
        )
        
        return results

# Create a single, shared instance of the service
vector_db_service = VectorDBService()
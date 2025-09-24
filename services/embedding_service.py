# services/embedding_service.py

from sentence_transformers import SentenceTransformer

class EmbeddingService:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        """
        Initializes the EmbeddingService by loading the Sentence Transformer model.
        The model is downloaded from the Hugging Face model hub automatically.
        """
        print("Loading embedding model...")
        self.model = SentenceTransformer(model_name)
        print("Embedding model loaded.")

    def embed_chunks(self, chunks: list) -> list:
        """
        Converts a list of chunk dictionaries into a list of vector embeddings.
        """
        # Extract the 'content' from each chunk dictionary
        texts_to_embed = [chunk['content'] for chunk in chunks]
        
        # Generate embeddings
        embeddings = self.model.encode(texts_to_embed, show_progress_bar=True)
        
        return embeddings

# Create a single, shared instance of the service
# This ensures the model is loaded only once.
embedding_service = EmbeddingService()
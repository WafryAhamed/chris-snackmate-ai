"""Embedding service for generating product embeddings using sentence-transformers."""

from sentence_transformers import SentenceTransformer
from typing import List


class EmbeddingService:
    """Generate and manage text embeddings using sentence-transformers."""
    
    def __init__(self):
        """Initialize embedding service with pre-trained model."""
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        print("✓ Embedding model loaded: all-MiniLM-L6-v2 (384-dimensional vectors)")
    
    def embed_text(self, text: str) -> List[float]:
        """
        Encode a single text string into an embedding.
        
        Args:
            text: Input text to embed
            
        Returns:
            List of floats representing the embedding (384-dimensional)
        """
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding.tolist()
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Encode multiple text strings into embeddings.
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            List of embedding vectors, each as a list of floats
        """
        embeddings = self.model.encode(texts, normalize_embeddings=True, show_progress_bar=True)
        return embeddings.tolist()
    
    def build_product_text(self, product: dict) -> str:
        """
        Build a searchable text representation of a product.
        
        Args:
            product: Product dictionary with name, description, and tags
            
        Returns:
            Formatted text combining all product attributes
        """
        tags_str = ", ".join(product.get("tags", []))
        product_text = f"{product['name']}. {product['description']}. Tags: {tags_str}"
        return product_text

#!/usr/bin/env python3
"""
Seed script for product embeddings.
Generates embeddings for all products without embeddings and stores them in PostgreSQL.
Uses sentence-transformers (local, no API key required).
"""

import os
import sys
from pathlib import Path
import psycopg2
from psycopg2.extras import register_adapter
from pgvector.psycopg2 import register_vector
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.embedding_service import EmbeddingService

# Load environment variables from root .env
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

# Database connection parameters
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "snackmate")
DB_USER = os.getenv("DB_USER", "snackmate_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "snackmate_pass")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")


def seed_embeddings():
    """Generate and store embeddings for all products without embeddings."""
    try:
        # Initialize embedding service (downloads model on first run, ~90MB)
        print("🤖 Initializing embedding service...")
        embedding_service = EmbeddingService()
        print()
        
        # Connect to PostgreSQL
        print(f"🔗 Connecting to PostgreSQL at {DB_HOST}:{DB_PORT}...")
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        register_vector(conn)  # Register pgvector type
        print("✓ Connected successfully\n")
        
        # Fetch products without embeddings
        print("📊 Fetching products without embeddings...")
        query = """
            SELECT p.id, p.name, p.description, p.tags
            FROM products p
            LEFT JOIN product_embeddings pe ON p.id = pe.product_id
            WHERE pe.id IS NULL AND p.available = true
            ORDER BY p.id;
        """
        cursor.execute(query)
        products = cursor.fetchall()
        
        if not products:
            print("✓ All products already have embeddings!\n")
            cursor.close()
            conn.close()
            return
        
        print(f"Found {len(products)} products to embed\n")
        
        # Generate embeddings and insert
        embedded_count = 0
        
        for product_id, name, description, tags in products:
            try:
                # Build product text
                product = {
                    "name": name,
                    "description": description,
                    "tags": tags or []
                }
                product_text = embedding_service.build_product_text(product)
                
                # Generate embedding
                embedding = embedding_service.embed_text(product_text)
                
                # Insert into database
                insert_query = """
                    INSERT INTO product_embeddings (product_id, embedding, model_name)
                    VALUES (%s, %s, %s);
                """
                cursor.execute(
                    insert_query,
                    (product_id, embedding, EMBEDDING_MODEL)
                )
                
                embedded_count += 1
                print(f"✅ Embedded: {name}")
                
            except Exception as e:
                print(f"❌ Error embedding {name}: {e}")
                continue
        
        # Commit transaction
        conn.commit()
        
        print(f"\n{'='*50}")
        print(f"✓ Done. {embedded_count} products embedded.")
        print(f"{'='*50}\n")
        
        cursor.close()
        conn.close()
        
    except psycopg2.Error as e:
        print(f"\n❌ Database error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    seed_embeddings()

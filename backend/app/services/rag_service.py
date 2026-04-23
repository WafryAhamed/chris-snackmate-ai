"""RAG (Retrieval-Augmented Generation) service for semantic product search."""

import asyncio
import re
from typing import List, Dict, Tuple, Optional
from app.services.embedding_service import EmbeddingService


class RAGService:
    """Complete RAG pipeline: extract filters → vector search → keyword search → RRF fusion → rerank → context."""
    
    def __init__(self, db_pool, embedding_service: EmbeddingService):
        """
        Initialize RAG service.
        
        Args:
            db_pool: asyncpg connection pool
            embedding_service: EmbeddingService instance for generating embeddings
        """
        self.pool = db_pool
        self.embedder = embedding_service
    
    # ===== STEP 1: Extract Filters from User Message =====
    def extract_filters(self, message: str) -> Dict:
        """
        Rule-based extraction of filter intents from user message.
        No LLM needed - purely regex/keyword based.
        
        Args:
            message: User query string
            
        Returns:
            Dict with maxPrice, spice_level, tags, exclude_tags
        """
        message_lower = message.lower()
        filters = {
            "max_price": None,
            "spice_level": None,
            "tags": [],
            "exclude_tags": []
        }
        
        # Budget extraction
        if any(word in message_lower for word in ["cheap", "budget", "affordable", "inexpensive"]):
            filters["max_price"] = 4.0
        
        # Check for "under $X" pattern
        price_match = re.search(r"under\s+\$(\d+(?:\.\d{2})?)", message_lower)
        if price_match:
            filters["max_price"] = float(price_match.group(1))
        
        price_match = re.search(r"\$(\d+(?:\.\d{2})?)\s+or\s+less", message_lower)
        if price_match:
            filters["max_price"] = float(price_match.group(1))
        
        # Spice level extraction
        if any(word in message_lower for word in ["not spicy", "mild", "no spice"]):
            filters["spice_level"] = 0
        elif any(word in message_lower for word in ["medium spicy", "somewhat spicy", "moderately spicy"]):
            filters["spice_level"] = 2
        elif any(word in message_lower for word in ["very spicy", "extremely spicy", "hot", "fiery"]):
            filters["spice_level"] = 3
        elif any(word in message_lower for word in ["spicy"]):
            filters["spice_level"] = 2  # Default to medium if just "spicy"
        
        # Dietary preferences
        if "vegan" in message_lower:
            filters["tags"].append("vegan")
        if "vegetarian" in message_lower:
            filters["tags"].append("vegetarian")
        if any(word in message_lower for word in ["protein", "gym", "fitness", "gains"]):
            filters["tags"].append("protein")
        if "healthy" in message_lower:
            filters["tags"].append("healthy")
        
        # Allergy/exclusion extraction
        if any(word in message_lower for word in ["nut", "peanut", "nut-free"]):
            filters["exclude_tags"].append("peanuts")
        if "gluten" in message_lower:
            filters["exclude_tags"].append("gluten")
        
        return filters
    
    # ===== STEP 2: Vector Similarity Search =====
    async def vector_search(self, query_embedding: List[float], filters: Dict, top_k: int = 10) -> List[Dict]:
        """
        Search using vector similarity (cosine distance via pgvector).
        
        Args:
            query_embedding: 384-dimensional embedding vector
            filters: Filter dict with max_price, spice_level, tags, exclude_tags
            top_k: Number of results to return
            
        Returns:
            List of product dicts with vector_score and rank
        """
        conn = await self.pool.acquire()
        try:
            # Build dynamic query
            query = """
                SELECT 
                    p.id, p.name, p.description, p.price, p.spice_level, 
                    p.tags, p.image_emoji, p.available, p.created_at,
                    1 - (pe.embedding <=> $1::vector) as vector_score,
                    ROW_NUMBER() OVER (ORDER BY 1 - (pe.embedding <=> $1::vector) DESC) as rank
                FROM products p
                JOIN product_embeddings pe ON p.id = pe.product_id
                WHERE p.available = true
            """
            
            params = [query_embedding]
            param_count = 2
            
            # Add price filter
            if filters.get("max_price"):
                query += f" AND p.price <= ${param_count}"
                params.append(filters["max_price"])
                param_count += 1
            
            # Add spice level filter
            if filters.get("spice_level") is not None:
                query += f" AND p.spice_level <= ${param_count}"
                params.append(filters["spice_level"])
                param_count += 1
            
            # Add tags filter (intersection)
            if filters.get("tags"):
                query += f" AND p.tags @> ${param_count}::text[]"
                params.append(filters["tags"])
                param_count += 1
            
            # Add exclusion filter
            if filters.get("exclude_tags"):
                query += f" AND NOT p.tags && ${param_count}::text[]"
                params.append(filters["exclude_tags"])
                param_count += 1
            
            query += f" ORDER BY vector_score DESC LIMIT ${param_count}"
            params.append(top_k)
            
            rows = await conn.fetch(query, *params)
            
            return [dict(row) for row in rows]
        
        finally:
            await self.pool.release(conn)
    
    # ===== STEP 3: Keyword (Full-Text) Search =====
    async def keyword_search(self, query: str, filters: Dict, top_k: int = 10) -> List[Dict]:
        """
        Search using PostgreSQL full-text search (BM25-like).
        
        Args:
            query: User query string
            filters: Filter dict
            top_k: Number of results to return
            
        Returns:
            List of product dicts with text_score and rank
        """
        conn = await self.pool.acquire()
        try:
            # Build full-text search tsvector from multiple columns
            query_sql = """
                SELECT 
                    p.id, p.name, p.description, p.price, p.spice_level, 
                    p.tags, p.image_emoji, p.available, p.created_at,
                    ts_rank(
                        to_tsvector('english', p.name || ' ' || p.description || ' ' || array_to_string(p.tags, ' ')),
                        plainto_tsquery('english', $1)
                    ) as text_score,
                    ROW_NUMBER() OVER (ORDER BY ts_rank(to_tsvector('english', p.name || ' ' || p.description || ' ' || array_to_string(p.tags, ' ')), plainto_tsquery('english', $1)) DESC) as rank
                FROM products p
                WHERE p.available = true
                    AND to_tsvector('english', p.name || ' ' || p.description || ' ' || array_to_string(p.tags, ' ')) @@ plainto_tsquery('english', $1)
            """
            
            params = [query]
            param_count = 2
            
            # Add same filters as vector search
            if filters.get("max_price"):
                query_sql += f" AND p.price <= ${param_count}"
                params.append(filters["max_price"])
                param_count += 1
            
            if filters.get("spice_level") is not None:
                query_sql += f" AND p.spice_level <= ${param_count}"
                params.append(filters["spice_level"])
                param_count += 1
            
            if filters.get("tags"):
                query_sql += f" AND p.tags @> ${param_count}::text[]"
                params.append(filters["tags"])
                param_count += 1
            
            if filters.get("exclude_tags"):
                query_sql += f" AND NOT p.tags && ${param_count}::text[]"
                params.append(filters["exclude_tags"])
                param_count += 1
            
            query_sql += f" ORDER BY text_score DESC LIMIT ${param_count}"
            params.append(top_k)
            
            rows = await conn.fetch(query_sql, *params)
            
            return [dict(row) for row in rows]
        
        finally:
            await self.pool.release(conn)
    
    # ===== STEP 4: Reciprocal Rank Fusion (RRF) =====
    def rrf_fusion(self, vector_results: List[Dict], keyword_results: List[Dict], k: int = 60) -> List[Dict]:
        """
        Combine vector and keyword search results using Reciprocal Rank Fusion.
        
        RRF formula: score = Σ 1/(k + rank_i) for each result set
        
        Args:
            vector_results: Results from vector search with rank
            keyword_results: Results from keyword search with rank
            k: RRF constant (default 60)
            
        Returns:
            Top results merged by RRF score
        """
        # Create score dictionary: product_id -> combined_score
        scores = {}
        
        # Add vector search scores
        for result in vector_results:
            product_id = result["id"]
            rank = result["rank"]
            rrf_score = 1.0 / (k + rank)
            scores[product_id] = {
                "rrf_score": rrf_score,
                "vector_score": result.get("vector_score", 0),
                "text_score": 0,
                "product": result
            }
        
        # Add/merge keyword search scores
        for result in keyword_results:
            product_id = result["id"]
            rank = result["rank"]
            rrf_score = 1.0 / (k + rank)
            
            if product_id in scores:
                scores[product_id]["rrf_score"] += rrf_score
                scores[product_id]["text_score"] = result.get("text_score", 0)
            else:
                scores[product_id] = {
                    "rrf_score": rrf_score,
                    "vector_score": 0,
                    "text_score": result.get("text_score", 0),
                    "product": result
                }
        
        # Sort by combined RRF score
        sorted_results = sorted(
            scores.items(),
            key=lambda x: x[1]["rrf_score"],
            reverse=True
        )
        
        # Return top results with scores
        return [
            {
                **score_info["product"],
                "rrf_score": score_info["rrf_score"],
                "vector_score": score_info["vector_score"],
                "text_score": score_info["text_score"]
            }
            for _, score_info in sorted_results[:10]
        ]
    
    # ===== STEP 5: Re-ranking =====
    def rerank(self, products: List[Dict], filters: Dict) -> List[Dict]:
        """
        Re-rank products using multi-factor scoring.
        
        Final score = rrf_score * 0.6 + price_score * 0.2 + tag_match_score * 0.2
        
        Args:
            products: Products from RRF fusion
            filters: Filter dict with tags
            
        Returns:
            Top 3 re-ranked products with explanations
        """
        if not products:
            return []
        
        # Calculate max price for normalization
        max_price = max(p.get("price", 0) for p in products) or 1.0
        
        scored_products = []
        
        for product in products:
            # RRF score (already normalized)
            rrf_score = product.get("rrf_score", 0)
            
            # Price score (lower is better)
            price = float(product.get("price", 0))
            price_score = 1.0 - (price / max_price) if max_price > 0 else 0
            
            # Tag match score
            filter_tags = filters.get("tags", [])
            product_tags = product.get("tags", [])
            matches = len(set(product_tags) & set(filter_tags))
            tag_match_score = matches / max(len(filter_tags), 1) if filter_tags else 0.5
            
            # Combined final score
            final_score = (
                rrf_score * 0.6 +
                price_score * 0.2 +
                tag_match_score * 0.2
            )
            
            # Build recommendation reason
            reasons = []
            if product.get("vector_score", 0) > 0.7:
                reasons.append("highly relevant to your preferences")
            if product.get("text_score", 0) > 0:
                reasons.append("matches your search keywords")
            if price_score > 0.7:
                reasons.append("great value for price")
            if tag_match_score > 0.5:
                reasons.append("matches your dietary preferences")
            
            explanation = "Recommended because: " + ", ".join(reasons) if reasons else "Recommended for you"
            
            scored_products.append({
                **product,
                "final_score": final_score,
                "explanation": explanation
            })
        
        # Sort by final score and return top 3
        sorted_products = sorted(scored_products, key=lambda p: p["final_score"], reverse=True)
        return sorted_products[:3]
    
    # ===== STEP 6: Build Context for LLM =====
    def build_context(self, products: List[Dict]) -> str:
        """
        Format products into a context string for LLM.
        
        Args:
            products: List of products to include in context
            
        Returns:
            Formatted context string
        """
        context_lines = ["## Recommended Products\n"]
        
        for i, product in enumerate(products, 1):
            context_lines.append(f"[PRODUCT {i}]")
            context_lines.append(f"Name: {product['name']}")
            context_lines.append(f"Price: ${product['price']:.2f}")
            context_lines.append(f"Spice Level: {product['spice_level']}/3")
            context_lines.append(f"Tags: {', '.join(product.get('tags', []))}")
            context_lines.append(f"Description: {product['description']}")
            if product.get("explanation"):
                context_lines.append(f"Note: {product['explanation']}")
            context_lines.append("---\n")
        
        return "\n".join(context_lines)
    
    # ===== STEP 7: Main Retrieve Method =====
    async def retrieve(self, query: str, filters: Optional[Dict] = None) -> Tuple[List[Dict], str]:
        """
        Complete RAG retrieval pipeline: extract filters → vector + keyword search → RRF → rerank → context.
        
        Args:
            query: User query string
            filters: Optional pre-extracted filters (otherwise extracted from query)
            
        Returns:
            Tuple of (top_3_products, context_string_for_llm)
        """
        # Step 1: Extract filters from query if not provided
        if filters is None:
            filters = self.extract_filters(query)
        
        # Step 2: Generate embedding for the query
        query_embedding = self.embedder.embed_text(query)
        
        # Step 3: Run vector and keyword search in parallel
        vector_results, keyword_results = await asyncio.gather(
            self.vector_search(query_embedding, filters, top_k=10),
            self.keyword_search(query, filters, top_k=10)
        )
        
        # Step 4: Fuse results using RRF
        fused_results = self.rrf_fusion(vector_results, keyword_results)
        
        # Step 5: Re-rank with multi-factor scoring
        reranked_products = self.rerank(fused_results, filters)
        
        # Step 6: Build context string for LLM
        context = self.build_context(reranked_products)
        
        # Step 7: Return products and context
        return reranked_products, context

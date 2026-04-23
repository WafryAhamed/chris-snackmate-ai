#!/usr/bin/env python3
"""
Seed script for SnackMate products.
Connects to PostgreSQL and inserts 10 sample products if they don't exist.
"""

import os
import sys
from pathlib import Path
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

# Load environment variables from root .env
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

# Database connection parameters
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "snackmate")
DB_USER = os.getenv("DB_USER", "snackmate_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "snackmate_pass")

# Sample products data
PRODUCTS = [
    {
        "name": "Spicy Chicken Rice",
        "description": "Fragrant jasmine rice topped with crispy fried chicken glazed in a fiery sriracha sauce, garnished with spring onions and sesame seeds",
        "price": 3.50,
        "spice_level": 3,
        "tags": ["spicy", "chicken", "rice", "hot", "budget"],
        "image_emoji": "🍗"
    },
    {
        "name": "Chili Garlic Noodles",
        "description": "Silky wheat noodles tossed in a bold chili garlic oil with crunchy peanuts, fresh cilantro, and a splash of soy sauce",
        "price": 2.80,
        "spice_level": 3,
        "tags": ["spicy", "noodles", "vegan", "budget", "garlic"],
        "image_emoji": "🍜"
    },
    {
        "name": "Hot & Spicy Fried Rice",
        "description": "Wok-fried jasmine rice with mixed vegetables, scrambled egg, chili paste, and crispy shallots for extra crunch",
        "price": 3.00,
        "spice_level": 3,
        "tags": ["spicy", "rice", "vegetarian", "budget", "hot"],
        "image_emoji": "🍚"
    },
    {
        "name": "Veggie Wrap",
        "description": "Soft flour tortilla packed with grilled seasonal vegetables, hummus, shredded lettuce, and a drizzle of tahini dressing",
        "price": 4.00,
        "spice_level": 0,
        "tags": ["vegan", "vegetarian", "healthy", "wrap", "mild"],
        "image_emoji": "🌯"
    },
    {
        "name": "Spicy Tofu Stir Fry",
        "description": "Crispy golden tofu cubes stir-fried with bell peppers, broccoli, and snap peas in a spicy black bean sauce",
        "price": 3.50,
        "spice_level": 2,
        "tags": ["vegan", "vegetarian", "spicy", "tofu", "protein"],
        "image_emoji": "🥡"
    },
    {
        "name": "Grilled Chicken Bowl",
        "description": "Tender marinated grilled chicken breast over brown rice with steamed broccoli, cucumber slices, and a light sesame dressing",
        "price": 5.50,
        "spice_level": 0,
        "tags": ["healthy", "chicken", "protein", "bowl", "mild"],
        "image_emoji": "🥗"
    },
    {
        "name": "Cheese Burger Combo",
        "description": "Classic double beef patty burger with American cheese, lettuce, tomato, pickles, and special sauce in a brioche bun",
        "price": 6.00,
        "spice_level": 0,
        "tags": ["burger", "beef", "cheese", "classic", "filling"],
        "image_emoji": "🍔"
    },
    {
        "name": "Double Protein Bowl",
        "description": "Power bowl loaded with grilled chicken, boiled eggs, edamame, quinoa, and avocado slices with a lemon tahini dressing",
        "price": 7.00,
        "spice_level": 0,
        "tags": ["protein", "healthy", "bowl", "high-protein", "gym"],
        "image_emoji": "🥩"
    },
    {
        "name": "Classic Margherita Pizza",
        "description": "Hand-stretched thin crust pizza with San Marzano tomato sauce, fresh mozzarella, and fragrant basil leaves",
        "price": 5.00,
        "spice_level": 0,
        "tags": ["pizza", "vegetarian", "cheese", "classic", "italian"],
        "image_emoji": "🍕"
    },
    {
        "name": "Crispy Chicken Tacos",
        "description": "Three soft corn tortillas filled with buttermilk-fried chicken strips, pickled red cabbage slaw, jalapeño slices, and chipotle mayo",
        "price": 4.50,
        "spice_level": 1,
        "tags": ["tacos", "chicken", "crispy", "mexican", "mild-spicy"],
        "image_emoji": "🌮"
    }
]


def seed_products():
    """Connect to database and seed products."""
    try:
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
        print("✓ Connected successfully\n")
        
        # Seed products
        seeded_count = 0
        
        for product in PRODUCTS:
            query = """
                INSERT INTO products (name, description, price, spice_level, tags, image_emoji, available)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (name) DO NOTHING
                RETURNING id;
            """
            
            cursor.execute(
                query,
                (
                    product["name"],
                    product["description"],
                    product["price"],
                    product["spice_level"],
                    product["tags"],
                    product["image_emoji"],
                    True
                )
            )
            
            result = cursor.fetchone()
            if result:
                seeded_count += 1
                product_id = result[0]
                print(f"✅ Inserted: {product['name']} (ID: {product_id})")
            else:
                print(f"⏭️  Skipped: {product['name']} (already exists)")
        
        # Commit transaction
        conn.commit()
        
        # Get final count
        cursor.execute("SELECT COUNT(*) FROM products;")
        total_count = cursor.fetchone()[0]
        
        print(f"\n{'='*50}")
        print(f"✓ Seeded {seeded_count} products successfully")
        print(f"📊 Total products in database: {total_count}")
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
    seed_products()

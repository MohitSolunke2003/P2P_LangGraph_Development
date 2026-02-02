import asyncio
import sys
import json
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import asyncpg
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
from app.setting import Settings

# 1. Load embedding model (same dimension as Elastic mapping)
model = SentenceTransformer("all-MiniLM-L6-v2")

# 2. Elastic client
es = Elasticsearch(Settings.ELASTIC_URL)

def build_embedding_text(row: dict) -> str:
    """
    Convert one DB row into text for embeddings.
    """
    return " ".join([
        str(row.get("item_name") or ""),
        str(row.get("category") or ""),
        str(row.get("subcategory") or ""),
        str(row.get("description") or ""),
        str(row.get("industry") or ""),
        str(row.get("specifications") or "")
    ])

async def main():
    print("🔹 Connecting to Postgres...")
    conn = await asyncpg.connect(Settings.pg_dsn())

    print("🔹 Fetching items from Postgres view...")
    rows = await conn.fetch(f"""
        SELECT
            item_id,
            item_code,
            item_name,
            category,
            subcategory,
            description,
            specifications,
            media,
            industry
        FROM {Settings.PG_SCHEMA}.{Settings.PG_ITEMS_VIEW}
    """)

    print(f"🔹 Total rows fetched: {len(rows)}")

    for idx, row in enumerate(rows, 1):
        row = dict(row)
        
        # Parse JSONB fields properly
        # asyncpg usually returns JSONB as Python objects, but handle edge cases
        for json_field in ["specifications", "media"]:
            if json_field in row:
                value = row[json_field]
                if value is None:
                    # Set to empty list/array for Elasticsearch (or None if mapping allows null)
                    row[json_field] = [] if json_field == "specifications" else []
                elif isinstance(value, str):
                    # If it's a string, try to parse as JSON
                    try:
                        parsed = json.loads(value)
                        # Ensure it's a list or dict (not a primitive)
                        if isinstance(parsed, (dict, list)):
                            row[json_field] = parsed
                        else:
                            # If it's a primitive, wrap it or set to empty
                            row[json_field] = []
                    except (json.JSONDecodeError, TypeError):
                        # Invalid JSON string, set to empty
                        row[json_field] = []
                elif isinstance(value, (dict, list)):
                    # Already parsed correctly, keep as is
                    pass
                else:
                    # Unexpected type (int, float, bool, etc.), set to empty
                    row[json_field] = []

        # Build text → embedding
        text = build_embedding_text(row)
        embedding = model.encode(text).tolist()

        # Add embedding
        row["embedding"] = embedding

        # Index into Elastic
        try:
            es.index(
                index=Settings.ELASTIC_INDEX,
                id=row["item_id"],
                document=row
            )
            if idx % 100 == 0:
                print(f"🔹 Indexed {idx}/{len(rows)} items...")
        except Exception as e:
            print(f"❌ Error indexing item {row.get('item_id')}: {e}")
            print(f"   Row data: {row}")
            raise

    await conn.close()
    print("✅ Indexing completed successfully")

if __name__ == "__main__":
    asyncio.run(main())

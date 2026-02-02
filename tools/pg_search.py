import asyncpg
from app.setting import Settings

async def pg_search_items(query: str, limit: int = 10) -> list[dict]:
    conn = await asyncpg.connect(Settings.pg_dsn())
    try:
        schema = Settings.PG_SCHEMA
        view = Settings.PG_ITEMS_VIEW

        sql = f"""
            SELECT
                uuid, item_id, item_code, item_name,
                category, subcategory, description,
                specifications, media, uom_name, industry
            FROM {schema}.{view}
            WHERE
                item_name ILIKE $1 OR
                COALESCE(item_code, '') ILIKE $1 OR
                COALESCE(category, '') ILIKE $1 OR
                COALESCE(subcategory, '') ILIKE $1 OR
                COALESCE(description, '') ILIKE $1 OR
                COALESCE(industry, '') ILIKE $1 OR

                -- ✅ jsonb search (array/object) by casting to text
                COALESCE(specifications::text, '') ILIKE $1 OR
                COALESCE(media::text, '') ILIKE $1
            LIMIT $2
        """

        rows = await conn.fetch(sql, f"%{query}%", limit)
        return [dict(r) for r in rows]
    finally:
        await conn.close()

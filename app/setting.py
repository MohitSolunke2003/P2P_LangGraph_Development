import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PG_HOST = os.getenv("PG_HOST", "localhost")
    PG_PORT = int(os.getenv("PG_PORT", "5432"))
    PG_DB = os.getenv("PG_DB", "")
    PG_USER = os.getenv("PG_USER", "")
    PG_PASSWORD = os.getenv("PG_PASSWORD", "")
    PG_SCHEMA = os.getenv("PG_SCHEMA", "procbay_schema")
    PG_ITEMS_VIEW = os.getenv("PG_ITEMS_VIEW", "items_with_specification")
    
    # Elasticsearch settings
    ELASTIC_URL = os.getenv("ELASTIC_URL", "http://localhost:9200")
    ELASTIC_INDEX = os.getenv("ELASTIC_INDEX", "items_index")

    @classmethod
    def pg_dsn(cls) -> str:
        # asyncpg DSN format
        return f"postgresql://{cls.PG_USER}:{cls.PG_PASSWORD}@{cls.PG_HOST}:{cls.PG_PORT}/{cls.PG_DB}"

settings = Settings()

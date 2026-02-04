from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
from app.setting import settings

# elastic client
es = Elasticsearch(settings.ELASTIC_URL)

# embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# perform hybrid search with filters
def elastic_hybrid_search(query: str, filters: dict | None = None, size: int = 10):

    vector = model.encode(query).tolist()
    must_clauses = [
        {
            "multi_match": {
                "query": query,
                "fields": [
                    "item_name^3",
                    "category^2",
                    "subcategory",
                    "description",
                    "industry",
                    "specifications.name",
                    "specifications.value"
                ]
            }
        }
    ]

    filter_clauses = []
    FILTER_FIELD_MAP = {
        "category": "category.keyword",
        "industry": "industry.keyword",
        "subcategory": "subcategory.keyword",
    }

    if filters:
        for key, value in filters.items():
            key = (key or "").strip().lower()
            value = (value or "").strip()

            if not key or not value:
                continue

            es_field = FILTER_FIELD_MAP.get(key)

            if not es_field:
                continue

            # Exact match filter
            filter_clauses.append({"term": {es_field: value}})

    body = {
        "size": size,
        "knn": {
            "field": "embedding",
            "query_vector": vector,
            "k": size,
            "num_candidates": 100
        },
        "query": {
            "bool": {
                "must": must_clauses,
                "filter": filter_clauses
            }
        },
        "aggs": {
            "by_category": {
                "terms": {
                    "field": "category.keyword",
                    "size": 10
                }
            },
            "by_industry": {
                "terms": {
                    "field": "industry.keyword",
                    "size": 10
                }
            }
        }
    }

    res = es.search(index=settings.ELASTIC_INDEX, body=body)
    hits = [hit["_source"] for hit in res["hits"]["hits"]]

    facets = {
        "category": [
            {"value": b["key"], "count": b["doc_count"]}
            for b in res["aggregations"]["by_category"]["buckets"]
        ],
        "industry": [
            {"value": b["key"], "count": b["doc_count"]}
            for b in res["aggregations"]["by_industry"]["buckets"]
        ]
    }

    total_hits = res["hits"]["total"]["value"]
    return hits, facets, total_hits




############################################################################
#OLD VERSION
#############################################################################

# from elasticsearch import Elasticsearch
# from sentence_transformers import SentenceTransformer
# from app.setting import Settings

# # Elastic client
# es = Elasticsearch(Settings.ELASTIC_URL)

# # Same model used during indexing
# model = SentenceTransformer("all-MiniLM-L6-v2")

# def elastic_hybrid_search(query: str, size: int = 10) -> list[dict]:
#     """
#     Hybrid search:
#     - BM25 (text)
#     - KNN (semantic)
#     """
#     vector = model.encode(query).tolist()

#     body = {
#         "size": size,
#         "knn": {
#             "field": "embedding",
#             "query_vector": vector,
#             "k": size,
#             "num_candidates": 100
#         },
#         "query": {
#             "multi_match": {
#                 "query": query,
#                 "fields": [
#                     "item_name^3",
#                     "category^2",
#                     "subcategory",
#                     "description",
#                     "industry",
#                     "specifications.name",
#                     "specifications.value"
#                 ]
#             }
#         }
#     }

#     res = es.search(index=Settings.ELASTIC_INDEX, body=body)

#     return [hit["_source"] for hit in res["hits"]["hits"]]

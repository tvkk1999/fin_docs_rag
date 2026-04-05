import logging
from typing import List, Dict, Optional

from pymilvus import (
    connections,
    Collection,
    FieldSchema,
    CollectionSchema,
    DataType,
    utility
)


# --------------------------------
# Logger
# --------------------------------

logger = logging.getLogger(__name__)


class VectorStore:

    def __init__(self, uri: str, token: str, collection_name: str, dim: int = 768):

        self.uri = uri
        self.token = token
        self.collection_name = collection_name
        self.dim = dim
        self.collection = None

    # --------------------------------
    # Connect
    # --------------------------------

    def connect(self):

        logger.info("Connecting to Zilliz...")

        connections.connect(
            alias="default",
            uri=self.uri,
            token=self.token
        )

        if not utility.has_collection(self.collection_name):

            logger.info("Collection not found. Creating schema.")
            self._create_collection()

        self.collection = Collection(self.collection_name)

        self.collection.load()

        logger.info("Vector store ready.")

    # --------------------------------
    # Create Collection Schema
    # --------------------------------

    def _create_collection(self):

        fields = [

            FieldSchema(
                name="id",
                dtype=DataType.INT64,
                is_primary=True,
                auto_id=True
            ),

            FieldSchema(
                name="embedding",
                dtype=DataType.FLOAT_VECTOR,
                dim=self.dim
            ),

            FieldSchema(
                name="text",
                dtype=DataType.VARCHAR,
                max_length=65535
            ),

            FieldSchema(
                name="page",
                dtype=DataType.INT64
            ),

            FieldSchema(
                name="section",
                dtype=DataType.VARCHAR,
                max_length=512
            ),

            FieldSchema(
                name="company",
                dtype=DataType.VARCHAR,
                max_length=256
            ),

            FieldSchema(
                name="year",
                dtype=DataType.INT64
            ),

            FieldSchema(
                name="doc_type",
                dtype=DataType.VARCHAR,
                max_length=50
            ),

            FieldSchema(
                name="source",
                dtype=DataType.VARCHAR,
                max_length=512
            )
        ]

        schema = CollectionSchema(
            fields=fields,
            description="Financial documents RAG collection"
        )

        collection = Collection(
            name=self.collection_name,
            schema=schema
        )

        index_params = {
            "metric_type": "COSINE",
            "index_type": "HNSW",
            "params": {"M": 8, "efConstruction": 64}
        }

        collection.create_index(
            field_name="embedding",
            index_params=index_params
        )

        logger.info("Collection created successfully.")

    # --------------------------------
    # Batch Insert
    # --------------------------------

    def save(self, data: List[Dict], batch_size: int = 100):

        logger.info(f"Inserting {len(data)} vectors")

        for i in range(0, len(data), batch_size):

            batch = data[i:i + batch_size]

            embeddings = []
            texts = []
            pages = []
            sections = []
            companies = []
            years = []
            doc_types = []
            sources = []

            for item in batch:

                embeddings.append(item["embedding"])
                texts.append(item["text"])
                pages.append(item.get("page"))
                sections.append(item.get("section"))
                companies.append(item.get("company"))
                years.append(item.get("year"))
                doc_types.append(item.get("doc_type"))
                sources.append(item.get("source"))

            insert_data = [
                embeddings,
                texts,
                pages,
                sections,
                companies,
                years,
                doc_types,
                sources
            ]

            self.collection.insert(insert_data)

            logger.info(f"Inserted batch {i // batch_size + 1}")

        self.collection.flush()

        logger.info("All vectors inserted successfully.")

    # --------------------------------
    # Retrieval with Optional Filter
    # --------------------------------

    def retrieve(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        expr: Optional[str] = None
    ):

        logger.info(f"Retrieving top {top_k} vectors")

        search_params = {
            "metric_type": "COSINE",
            "params": {"ef": 64}
        }

        results = self.collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            expr=expr,  # optional metadata filter
            output_fields=[
                "text",
                "page",
                "section",
                "company",
                "year",
                "doc_type",
                "source"
            ]
        )

        output = []

        for hit in results[0]:

            output.append({
                "text": hit.entity.get("text"),
                "page": hit.entity.get("page"),
                "section": hit.entity.get("section"),
                "company": hit.entity.get("company"),
                "year": hit.entity.get("year"),
                "doc_type": hit.entity.get("doc_type"),
                "source": hit.entity.get("source"),
                "score": hit.distance
            })

        logger.info(f"Retrieved {len(output)} chunks")

        return output
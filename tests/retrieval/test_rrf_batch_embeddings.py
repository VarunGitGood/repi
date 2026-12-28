from unittest.mock import Mock

import numpy as np
import pytest

from repi.retrieval.pg_fts_retriever import PgFTSRetriever
from repi.retrieval.pgvector_store import PgVectorStore
from repi.retrieval.rrf import RRFRetrievalService


@pytest.mark.asyncio
@pytest.mark.parametrize("row_type", [list, np.array])
async def test_search_encodes_all_query_variants_once_in_query_order(row_type):
    batches = []
    vectors = {"deadline": [0.0, 1.0], "timeout": [1.0, 0.0]}

    def encode(queries):
        batches.append(queries.copy())
        return [row_type(vectors[query]) for query in queries]

    vector_store = Mock(spec=PgVectorStore)
    fts = Mock(spec=PgFTSRetriever)
    vector_store.search.return_value = []
    fts.search.return_value = []
    service = RRFRetrievalService(vector_store, fts, encode)

    await service.search("deadline", expanded_queries=["timeout", "deadline", "timeout"])

    assert batches == [["deadline", "timeout"]]
    rows = [call.kwargs["embedding"] for call in vector_store.search.await_args_list]
    assert all(isinstance(row, list) for row in rows)
    assert rows == [[0.0, 1.0], [1.0, 0.0]]
    assert [call.kwargs["query"] for call in fts.search.await_args_list] == ["deadline", "timeout"]

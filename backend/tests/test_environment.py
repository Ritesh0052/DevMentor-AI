import chromadb
import numpy as np
import openai
from chromadb.config import Settings


def test_vector_round_trip(tmp_path):
    client = chromadb.PersistentClient(
        path=str(tmp_path), settings=Settings(anonymized_telemetry=False)
    )
    c = client.create_collection("demo", embedding_function=None)
    c.add(ids=["one"], embeddings=np.array([[0.0, 1.0]], dtype=np.float32))
    assert c.query(query_embeddings=[[0.0, 1.0]], n_results=1)["ids"] == [["one"]]
    assert openai.AsyncOpenAI

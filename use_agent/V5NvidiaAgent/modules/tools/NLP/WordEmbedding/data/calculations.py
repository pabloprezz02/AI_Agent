import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")


def embedUnique(text: str):
    return model.encode(text)


def embed(texts: list[str]) -> list[np.ndarray]:
    embeddings = model.encode(texts)
    return embeddings


def getSimilarityFromEmbedding(refEmbedding: np.ndarray, otherEmbeddings: list[np.ndarray]):
    similarities = model.similarity(refEmbedding, otherEmbeddings)
    return [float(sim) for sim in similarities[0]]


def getSimilarity(refText: str, texts: list[str]) -> list[float]:
    [refTextEmbedding, *restOfEmbeddings] = embed([refText, *texts])
    return getSimilarityFromEmbedding(refTextEmbedding, restOfEmbeddings)
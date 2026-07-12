from chromadb.utils import embedding_functions


class Embedder:

    @staticmethod
    def get_embedding_function():
        """
        Returns the default local embedding function (MiniLM-L6-v2, 384 dimensions).
        """
        return embedding_functions.DefaultEmbeddingFunction()

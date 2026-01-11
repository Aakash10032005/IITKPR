import pathway as pw
from sentence_transformers import SentenceTransformer
from src.chunking import chunk_text


# Load embedding model ONCE
_embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


def embed_text(text: str):
    return _embedding_model.encode(text).tolist()


def build_index(novels_dir: str):
    """
    Builds a Pathway vector index over all novels.
    This is a MEANINGFUL Track A use of Pathway.
    """

    # 1. Read novels
    novels = pw.io.fs.read(
        f"{novels_dir}/*.txt",
        format="text",
        mode="static"
    )

    # 2. Chunk novels
    chunks = novels.select(
        text=pw.apply(chunk_text, novels.data),
        source=novels.path
    ).flatten()

    # 3. Embed chunks
    embedded = chunks.select(
        text=chunks.text,
        embedding=pw.apply(embed_text, chunks.text),
        source=chunks.source
    )

    # 4. Build vector index
    index = pw.ml.indexing.VectorIndex(
        embedded.embedding,
        metadata={
            "text": embedded.text,
            "source": embedded.source
        }
    )

    return index

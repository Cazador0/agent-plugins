#!/usr/bin/env python3.12
"""
Shared Qwen3-Embedding-0.6B backend for Apple Notes semantic search.

[INPUT]:  the local Qwen/Qwen3-Embedding-0.6B weights (HF cache; already
          downloaded — nothing here touches the network)
[OUTPUT]: 1024-dim normalized embeddings for documents and queries
[POS]:    single source of truth for model loading, encoding guards, and
          the collection name. Imported by scripts/indexer.py (build),
          scripts/server.py (MCP server), and the skill helpers at
          skills/searching-apple-notes/scripts/ (search + sync). Heavy
          imports (torch, sentence_transformers) stay inside load_model()
          so tests/test_embedding_backend.py runs with fakes in seconds.

Migrated from BGE-M3 on 2026-07-26 after kyb's benchmark-gated swap:
Qwen3-0.6B won hit@5 0.50 vs 0.30 and MRR 0.325 vs 0.200 on a bilingual
golden set, at lower peak memory (2816 vs 3339 MB). The old BGE
collection ("apple_notes") stays on disk untouched — BGE and Qwen vector
spaces are not comparable, so the swap builds a NEW collection.

Asymmetric encoding, per Qwen3-Embedding's training recipe: a query gets
a one-line instruction prefix ("Instruct: {task}\nQuery: {text}"), a
document is embedded raw. Chroma's embedding_function is document-only;
query paths must call encode_query() and pass query_embeddings=.
"""

from typing import List

# ── model identity ───────────────────────────────────────────────────────
MODEL_NAME = "Qwen/Qwen3-Embedding-0.6B"

# One chroma collection PER MODEL — vector spaces never mix. The legacy
# BGE-M3 collection keeps its data; nothing writes to it anymore.
COLLECTION_NAME = "apple_notes_qwen3_0_6b"
LEGACY_BGE_COLLECTION = "apple_notes"

# Qwen3-0.6B supports Matryoshka truncation from 32 to its native 1024
# dims; we hardcode the native dimension so config drift can never
# silently produce mismatched vectors.
QWEN_DIMENSION = 1024

# ── memory guards (regressions: kyb migration, 2026-07-25) ───────────────
# Attention-mask memory = batch x 16 heads x seq^2 x 4 bytes.
# Crash 1: SentenceTransformer's default max_seq_length for this model is
#          32768 -> one long document asked MPS for a 64 GiB buffer.
# Crash 2: seq capped at 2048 but batch 64 still meant exactly 16 GiB,
#          which Metal aborted. Batch 4 -> ~1 GiB worst case.
# Both caps are asserted by tests/test_embedding_backend.py.
QWEN_MAX_SEQ_TOKENS = 2048
QWEN_BATCH_SIZE = 4
DOC_MAX_CHARS = 8000

# Query-side task instruction (documents never get this prefix).
QUERY_TASK = (
    "Given a search query, retrieve Apple Notes entries that discuss "
    "the same topic or answer it"
)


# ── model loading (heavy imports live here only) ─────────────────────────

def load_model():
    """Load Qwen3-Embedding-0.6B on MPS (fp16) with the sequence cap."""
    import torch
    from sentence_transformers import SentenceTransformer

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    model = SentenceTransformer(
        MODEL_NAME,
        device=device,
        model_kwargs={"torch_dtype": torch.float16},
    )
    model.max_seq_length = QWEN_MAX_SEQ_TOKENS
    return model


# ── encoding ─────────────────────────────────────────────────────────────

def apply_query_prefix(text: str) -> str:
    return f"Instruct: {QUERY_TASK}\nQuery: {text}"


def encode_documents(model, texts: List[str]) -> List[List[float]]:
    """Embed raw document text: char-truncated, small batches, no prefix."""
    texts = [t[:DOC_MAX_CHARS] for t in texts]
    vectors = model.encode(
        texts, normalize_embeddings=True, batch_size=QWEN_BATCH_SIZE
    ).tolist()
    _assert_dimension(vectors)
    return vectors


def encode_query(model, text: str) -> List[float]:
    """Embed one query with the instruction prefix applied."""
    prefixed = apply_query_prefix(text)
    vector = model.encode([prefixed], normalize_embeddings=True)[0].tolist()
    _assert_dimension([vector])
    return vector


def _assert_dimension(vectors) -> None:
    for v in vectors:
        if len(v) != QWEN_DIMENSION:
            raise ValueError(
                f"qwen3-0.6b produced a {len(v)}-dim vector, expected "
                f"{QWEN_DIMENSION} — model or pooling config changed "
                "underneath us, refusing to write mismatched vectors"
            )


# ── chroma glue ──────────────────────────────────────────────────────────

def make_embedding_function(model):
    """Document-only chroma EmbeddingFunction (queries use encode_query)."""
    from chromadb.api.types import Documents, EmbeddingFunction

    class _QwenDocumentEmbeddingFunction(EmbeddingFunction):
        def __call__(self, input: Documents) -> List[List[float]]:
            return encode_documents(model, list(input))

    return _QwenDocumentEmbeddingFunction()

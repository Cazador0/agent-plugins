#!/usr/bin/env python3.12
"""
Tests for scripts/embedding_backend.py — the Qwen3-Embedding-0.6B layer.

[INPUT]:  scripts/embedding_backend.py (imported with a fake model — no
          torch/sentence_transformers load, so this suite runs in seconds)
[OUTPUT]: unittest results
[POS]:    the only test module in this repo so far; guards the two
          memory-crash regressions from the kyb migration (2026-07-25)
          plus the vector-space-separation invariant.

Run: /opt/homebrew/bin/python3.12 -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import embedding_backend as eb


# ── memory-crash regressions (kyb, 2026-07-25, two crashes same day) ─────

class SequenceLimitTests(unittest.TestCase):
    """Attention-mask memory = batch x 16 heads x seq^2 x 4 bytes.
    Crash 1: default max_seq_length 32768 asked MPS for a 64 GiB buffer.
    Crash 2: seq capped at 2048 but batch 64 still asked for exactly
    16 GiB. batch 4 -> ~1 GiB, passed. All three caps asserted here."""

    def test_constants_are_bounded(self):
        self.assertLessEqual(eb.QWEN_MAX_SEQ_TOKENS, 4096)
        self.assertLessEqual(eb.DOC_MAX_CHARS, 16000)
        self.assertLessEqual(eb.QWEN_BATCH_SIZE, 8)

    def test_load_model_caps_max_seq_length(self):
        fake_model = mock.MagicMock()
        fake_st = mock.MagicMock()
        fake_st.SentenceTransformer.return_value = fake_model
        fake_torch = mock.MagicMock()
        fake_torch.backends.mps.is_available.return_value = False
        with mock.patch.dict(
            sys.modules,
            {"sentence_transformers": fake_st, "torch": fake_torch},
        ):
            model = eb.load_model()
        self.assertEqual(model.max_seq_length, eb.QWEN_MAX_SEQ_TOKENS)

    def test_encode_documents_uses_small_batch(self):
        fake_model = _fake_model()
        eb.encode_documents(fake_model, ["text"])
        self.assertEqual(
            fake_model.encode.call_args.kwargs["batch_size"],
            eb.QWEN_BATCH_SIZE,
        )

    def test_encode_documents_truncates_long_text(self):
        long_text = "x" * (eb.DOC_MAX_CHARS + 5000)
        fake_model = _fake_model()
        eb.encode_documents(fake_model, [long_text])
        sent = fake_model.encode.call_args[0][0]
        self.assertEqual(len(sent[0]), eb.DOC_MAX_CHARS)

    def test_short_text_is_passed_through_unchanged(self):
        fake_model = _fake_model()
        eb.encode_documents(fake_model, ["short"])
        self.assertEqual(fake_model.encode.call_args[0][0], ["short"])


# ── vector-space separation ──────────────────────────────────────────────

class CollectionSeparationTests(unittest.TestCase):
    """BGE-M3 and Qwen3 vectors are not comparable; cosine distance
    between them is meaningless. A model swap means a NEW collection,
    with the old one left on disk untouched."""

    def test_qwen_collection_is_not_the_bge_collection(self):
        self.assertNotEqual(eb.COLLECTION_NAME, eb.LEGACY_BGE_COLLECTION)

    def test_collection_name_encodes_the_model(self):
        self.assertIn("qwen3", eb.COLLECTION_NAME)

    def test_legacy_name_is_the_shipped_bge_collection(self):
        self.assertEqual(eb.LEGACY_BGE_COLLECTION, "apple_notes")


# ── asymmetric encoding (query prefix, document raw) ─────────────────────

class QueryPrefixTests(unittest.TestCase):
    """Qwen3-Embedding's training recipe: queries get an instruction
    prefix, documents never do."""

    def test_query_gets_instruction_prefix(self):
        fake_model = _fake_model()
        eb.encode_query(fake_model, "设计反思")
        sent = fake_model.encode.call_args[0][0]
        self.assertTrue(sent[0].startswith("Instruct: "))
        self.assertIn("\nQuery: 设计反思", sent[0])

    def test_documents_are_never_prefixed(self):
        fake_model = _fake_model()
        eb.encode_documents(fake_model, ["a note body"])
        sent = fake_model.encode.call_args[0][0]
        self.assertEqual(sent, ["a note body"])


# ── dimension lock ───────────────────────────────────────────────────────

class DimensionTests(unittest.TestCase):
    """Qwen3-0.6B is Matryoshka-capable (32..1024 dims). We hardcode the
    native 1024 so a config drift can never silently write mismatched
    vectors into the collection."""

    def test_dimension_is_native_1024(self):
        self.assertEqual(eb.QWEN_DIMENSION, 1024)

    def test_wrong_dimension_raises(self):
        fake_model = _fake_model(dim=768)
        with self.assertRaises(ValueError):
            eb.encode_documents(fake_model, ["text"])

    def test_wrong_query_dimension_raises(self):
        fake_model = _fake_model(dim=768)
        with self.assertRaises(ValueError):
            eb.encode_query(fake_model, "text")


# ── helpers ──────────────────────────────────────────────────────────────

def _fake_model(dim: int = None):
    dim = dim or eb.QWEN_DIMENSION
    fake = mock.MagicMock()

    def _encode(texts, **kwargs):
        return mock.MagicMock(
            tolist=lambda: [[0.0] * dim for _ in texts],
            __getitem__=lambda self, i: mock.MagicMock(
                tolist=lambda: [0.0] * dim
            ),
        )

    fake.encode.side_effect = _encode
    return fake


if __name__ == "__main__":
    unittest.main()

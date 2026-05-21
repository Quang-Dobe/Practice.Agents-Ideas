import json
import pytest

from embedding_dedup import cosine, is_duplicate, embed_text, load_store


def test_cosine_orthogonal_is_zero():
    a = [1.0, 0.0, 0.0]
    b = [0.0, 1.0, 0.0]
    assert cosine(a, b) == pytest.approx(0.0)


def test_cosine_identical_is_one():
    a = [0.6, 0.8, 0.0]
    assert cosine(a, a) == pytest.approx(1.0)


def test_is_duplicate_above_threshold():
    new_vec = [1.0, 0.0, 0.0]
    store = [
        {"id": "existing-1", "title": "old idea", "vector": [0.95, 0.05, 0.0]},
    ]
    hit = is_duplicate(new_vec, store, threshold=0.9)
    assert hit == {"id": "existing-1", "title": "old idea", "similarity": pytest.approx(0.998, abs=0.01)}


def test_is_duplicate_below_threshold_returns_none():
    new_vec = [1.0, 0.0, 0.0]
    store = [{"id": "old", "title": "old", "vector": [0.0, 1.0, 0.0]}]
    assert is_duplicate(new_vec, store, threshold=0.5) is None


def test_load_store_reads_jsonl(tmp_path):
    p = tmp_path / "embeddings.jsonl"
    p.write_text(
        json.dumps({"id": "a", "title": "Alpha", "vector": [0.1, 0.2]}) + "\n"
        + json.dumps({"id": "b", "title": "Beta", "vector": [0.3, 0.4]}) + "\n",
        encoding="utf-8",
    )
    store = load_store(p)
    assert len(store) == 2
    assert store[0]["id"] == "a"


def test_embed_text_calls_hf_inference(monkeypatch):
    captured = {}

    def fake_feature_extraction(self, text, *, model=None, **kwargs):
        captured["text"] = text
        captured["model"] = model
        return [0.1, 0.2, 0.3]

    from huggingface_hub import InferenceClient
    monkeypatch.setattr(InferenceClient, "feature_extraction", fake_feature_extraction)
    monkeypatch.setenv("HF_INFERENCE_TOKEN", "test-token")

    vec = embed_text("sample idea")

    assert vec == [0.1, 0.2, 0.3]
    assert captured["text"] == "sample idea"
    assert "BAAI/bge-small-en-v1.5" in captured["model"]

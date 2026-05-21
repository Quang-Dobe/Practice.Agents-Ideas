import json
import math
import os
from pathlib import Path

from huggingface_hub import InferenceClient

EMBED_MODEL = "BAAI/bge-small-en-v1.5"


def cosine(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def load_store(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def embed_text(text: str) -> list[float]:
    token = os.environ.get("HF_INFERENCE_TOKEN")
    if not token:
        raise RuntimeError("HF_INFERENCE_TOKEN not set")
    client = InferenceClient(token=token)
    result = client.feature_extraction(text, model=EMBED_MODEL)
    return list(result)


def is_duplicate(
    new_vec: list[float], store: list[dict], threshold: float = 0.85
) -> dict | None:
    best = None
    for entry in store:
        sim = cosine(new_vec, entry["vector"])
        if sim >= threshold and (best is None or sim > best["similarity"]):
            best = {"id": entry["id"], "title": entry["title"], "similarity": sim}
    return best


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        sys.stderr.write(
            "usage: embedding_dedup.py <text> <store_path> [threshold]\n"
        )
        sys.exit(2)

    text = sys.argv[1]
    store_path = Path(sys.argv[2])
    threshold = float(sys.argv[3]) if len(sys.argv) > 3 else 0.85
    vec = embed_text(text)
    hit = is_duplicate(vec, load_store(store_path), threshold=threshold)
    print(json.dumps({"vector": vec, "duplicate_of": hit}))

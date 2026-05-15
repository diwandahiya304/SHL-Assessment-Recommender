"""
Pre-build FAISS embedding index from SHL catalog.
Run this ONCE before starting the server.
Usage: python build_index.py
"""

import json
import os
import logging
import numpy as np
import faiss
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
CATALOG_PATH = Path("shl_catalog.json")
EMBEDDINGS_PATH = Path("shl_embeddings.npy")
INDEX_PATH = Path("shl_faiss.index")
EMBED_MODEL = "models/gemini-embedding-2"
EMBED_DIM = 3072


def load_catalog() -> list[dict]:
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    # Filter valid entries
    valid = [
        a for a in data
        if a.get("name") and a.get("url") and "shl.com" in a.get("url", "")
    ]
    logger.info(f"Loaded {len(valid)} valid assessments from catalog")
    return valid


def assessment_to_text(a: dict) -> str:
    parts = [
        a.get("name", ""),
        a.get("test_type_names", ""),
        a.get("description", "")[:600],
    ]
    return " | ".join(p for p in parts if p)


def build_embeddings(assessments: list[dict]) -> np.ndarray:
    import google.generativeai as genai
    genai.configure(api_key=GEMINI_API_KEY)
    
    texts = [assessment_to_text(a) for a in assessments]
    n = len(texts)
    logger.info(f"Building embeddings for {n} assessments...")

    embeddings = []
    BATCH = 20

    import time
    for i in range(0, n, BATCH):
        batch = texts[i : i + BATCH]
        success = False
        retries = 4
        while retries > 0 and not success:
            try:
                result = genai.embed_content(
                    model=EMBED_MODEL,
                    content=batch,
                    task_type="retrieval_document",
                )
                embeddings.extend(result["embedding"])
                logger.info(f"  Embedded {min(i + BATCH, n)}/{n}")
                success = True
            except Exception as e:
                err_str = str(e)
                if "429" in err_str or "quota" in err_str.lower():
                    logger.warning(f"  Rate limit hit. Sleeping 20s... ({retries} retries left)")
                    time.sleep(20)
                    retries -= 1
                else:
                    logger.error(f"  Batch {i} failed: {e} — using zero vectors")
                    for _ in batch:
                        embeddings.append([0.0] * EMBED_DIM)
                    success = True # move on
        if not success:
            logger.error(f"  Batch {i} completely failed — using zero vectors")
            for _ in batch:
                embeddings.append([0.0] * EMBED_DIM)
        time.sleep(2)

    arr = np.array(embeddings, dtype=np.float32)
    
    # L2-normalize for cosine similarity via inner product
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1.0, norms)
    arr = arr / norms
    
    return arr


def build_index(embeddings: np.ndarray) -> faiss.IndexFlatIP:
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)
    logger.info(f"FAISS index built with {index.ntotal} vectors (dim={dim})")
    return index


def main():
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not set! Add it to your .env file.")

    if EMBEDDINGS_PATH.exists() and INDEX_PATH.exists():
        logger.info("Index already exists. Delete shl_embeddings.npy and shl_faiss.index to rebuild.")
        return

    assessments = load_catalog()
    embeddings = build_embeddings(assessments)

    # Save embeddings
    np.save(str(EMBEDDINGS_PATH), embeddings)
    logger.info(f"Saved embeddings to {EMBEDDINGS_PATH}")

    # Build and save FAISS index
    index = build_index(embeddings)
    faiss.write_index(index, str(INDEX_PATH))
    logger.info(f"Saved FAISS index to {INDEX_PATH}")

    logger.info("Done! You can now start the server with: python main.py")


if __name__ == "__main__":
    main()

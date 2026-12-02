import os
import requests
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent.parent / "models_cache" / "all-MiniLM-L6-v2"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/main"

FILES = [
    "config.json",
    "config_sentence_transformers.json",
    "modules.json",
    "sentence_bert_config.json",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.txt",
    "1_Pooling/config.json",
    "model.safetensors"
]

def download_model():
    print(f"Downloading all-MiniLM-L6-v2 directly to {MODEL_DIR}...")
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    for fname in FILES:
        dest = MODEL_DIR / fname
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and dest.stat().st_size > 0:
            print(f"  [Cached] {fname} ({dest.stat().st_size} bytes)")
            continue

        url = f"{BASE_URL}/{fname}"
        print(f"  Downloading {fname} from {url}...")
        resp = requests.get(url, headers=headers, stream=True, allow_redirects=True, timeout=60)
        resp.raise_for_status()

        total = 0
        with open(dest, "wb") as f:
            for chunk in resp.iter_content(chunk_size=1024 * 64):
                if chunk:
                    f.write(chunk)
                    total += len(chunk)

        print(f"  ✓ Saved {fname} ({total} bytes)")

    print("All model files downloaded successfully!")

if __name__ == "__main__":
    download_model()

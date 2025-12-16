"""Data collection helpers: Open Library metadata and Project Gutenberg downloader."""
import json
import logging
from pathlib import Path
import requests

logger = logging.getLogger(__name__)


def fetch_openlibrary_metadata(olid: str):
    """Fetch metadata from Open Library by OLID or ISBN (placeholder).

    Returns parsed JSON or None.
    """
    url = f"https://openlibrary.org/works/{olid}.json"
    r = requests.get(url, timeout=10)
    if r.status_code == 200:
        return r.json()
    logger.warning("OpenLibrary fetch failed: %s %s", olid, r.status_code)
    return None


def download_gutenberg_text(gutenberg_id: int) -> str:
    """Attempt to download a plain text file from Project Gutenberg.

    This is a simple approach and may need adjustments for specific books.
    """
    base = f"https://www.gutenberg.org/cache/epub/{gutenberg_id}/pg{gutenberg_id}.txt"
    r = requests.get(base, timeout=15)
    if r.status_code == 200:
        return r.text
    # try alternative path
    alt = f"https://www.gutenberg.org/files/{gutenberg_id}/{gutenberg_id}-0.txt"
    r = requests.get(alt, timeout=15)
    if r.status_code == 200:
        return r.text
    raise RuntimeError(f"Could not download Gutenberg text for id={gutenberg_id}")


def save_raw_book(text: str, metadata: dict, out_dir: str):
    p = Path(out_dir)
    p.mkdir(parents=True, exist_ok=True)
    title = metadata.get('title', 'unknown').replace('/', '_')
    meta_path = p / f"{title}.json"
    text_path = p / f"{title}.txt"
    meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
    text_path.write_text(text, encoding='utf-8')
    return str(text_path), str(meta_path)

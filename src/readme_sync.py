"""Synchronize content-hash cache-buster query params (?v=...) in README.md with dist/ assets."""

from __future__ import annotations

import hashlib
from pathlib import Path
import re
from urllib.parse import parse_qsl, urlencode


ROOT = Path(__file__).resolve().parents[1]
DIST_URL_PATTERN = re.compile(
    r"(https://raw\.githubusercontent\.com/[^\s\"')>]+/dist/([A-Za-z0-9._-]+))(\?[^\s\"')>]*)?"
)


def _asset_hash(dist_dir: Path, filename: str) -> str | None:
    asset_path = dist_dir / filename
    if not asset_path.is_file():
        return None
    return hashlib.sha256(asset_path.read_bytes()).hexdigest()[:8]


def sync_readme_cache_busters(
    readme_path: str | Path = ROOT / "README.md",
    dist_dir: str | Path = ROOT / "dist",
) -> bool:
    """Update every raw.githubusercontent.com/.../dist/<file> URL in README.md with its 8-char SHA-256 ?v= param."""
    readme_file = Path(readme_path)
    dist_path = Path(dist_dir)
    if not readme_file.is_file():
        return False

    original = readme_file.read_text(encoding="utf-8")

    def _replace(match: re.Match[str]) -> str:
        base_url, filename, query_raw = match.group(1), match.group(2), match.group(3) or ""
        digest = _asset_hash(dist_path, filename)
        if not digest:
            return match.group(0)
        raw_qs = query_raw[1:].replace("&amp;", "&") if query_raw.startswith("?") else ""
        params = [(k, v) for k, v in parse_qsl(raw_qs, keep_blank_values=True) if k != "v"]
        params.append(("v", digest))
        return f"{base_url}?{urlencode(params)}"

    updated = DIST_URL_PATTERN.sub(_replace, original)
    if updated != original:
        readme_file.write_text(updated, encoding="utf-8")
        return True
    return False


if __name__ == "__main__":
    changed = sync_readme_cache_busters()
    print(f"README cache-busters {'updated' if changed else 'already up to date'}.")

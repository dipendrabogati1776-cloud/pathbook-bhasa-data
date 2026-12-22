#!/usr/bin/env python3
"""Validate notices.json and optional downloadable packs before deploying."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTICES_PATH = ROOT / "notices.json"
MAX_NOTICES_BYTES = 200 * 1024
ALLOWED_LANGUAGES = {"ko", "ja", "en", "all"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
REQUIRED_NOTICE_KEYS = {"id", "title", "summary", "date", "url", "language"}
REQUIRED_PACK_KEYS = {"id", "examType", "version", "path", "sha256", "sizeBytes"}


def fail(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    if not NOTICES_PATH.exists():
        fail("notices.json is missing at repository root")

    raw_bytes = NOTICES_PATH.read_bytes()
    if len(raw_bytes) > MAX_NOTICES_BYTES:
        fail(
            f"notices.json is {len(raw_bytes)} bytes (limit: {MAX_NOTICES_BYTES} bytes)"
        )

    try:
        data = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        fail(f"notices.json is not valid UTF-8 JSON: {exc}")

    if not isinstance(data, dict):
        fail("notices.json root must be a JSON object")

    notices = data.get("notices")
    if not isinstance(notices, list):
        fail("notices.json must contain a 'notices' array")

    seen_ids: set[str] = set()
    for i, item in enumerate(notices):
        if not isinstance(item, dict):
            fail(f"notices[{i}] must be an object")

        missing = REQUIRED_NOTICE_KEYS - item.keys()
        if missing:
            fail(f"notices[{i}] missing keys: {sorted(missing)}")

        for key in REQUIRED_NOTICE_KEYS:
            val = item[key]
            if not isinstance(val, str) or not val.strip():
                fail(f"notices[{i}].{key} must be a non-empty string")

        nid = item["id"].strip()
        if nid in seen_ids:
            fail(f"duplicate notice id: {nid!r}")
        seen_ids.add(nid)

        lang = item["language"]
        if lang not in ALLOWED_LANGUAGES:
            fail(
                f"notices[{i}].language must be one of {sorted(ALLOWED_LANGUAGES)}, got {lang!r}"
            )

        if not DATE_RE.match(item["date"]):
            fail(f"notices[{i}].date must be YYYY-MM-DD, got {item['date']!r}")

        if not item["url"].startswith("https://"):
            fail(f"notices[{i}].url must start with https://, got {item['url']!r}")

    packs = data.get("packs", [])
    if not isinstance(packs, list):
        fail("notices.json 'packs' field must be an array")

    seen_pack_ids: set[str] = set()
    for i, pack in enumerate(packs):
        if not isinstance(pack, dict):
            fail(f"packs[{i}] must be an object")

        missing = REQUIRED_PACK_KEYS - pack.keys()
        if missing:
            fail(f"packs[{i}] missing keys: {sorted(missing)}")

        pid = str(pack["id"]).strip()
        if not pid or pid in seen_pack_ids:
            fail(f"invalid or duplicate pack id: {pid!r}")
        seen_pack_ids.add(pid)

        rel_path = pack["path"]
        if not isinstance(rel_path, str) or rel_path.startswith("/") or ".." in rel_path:
            fail(f"packs[{i}].path must be a safe relative path, got {rel_path!r}")

        file_path = ROOT / rel_path
        if not file_path.is_file():
            fail(f"packs[{i}].path does not exist: {rel_path}")

        content = file_path.read_bytes()
        expected_size = pack["sizeBytes"]
        if not isinstance(expected_size, int) or expected_size != len(content):
            fail(
                f"packs[{i}].sizeBytes mismatch: declared {expected_size}, actual {len(content)}"
            )

        actual_sha = hashlib.sha256(content).hexdigest()
        if str(pack["sha256"]).lower() != actual_sha:
            fail(
                f"packs[{i}].sha256 mismatch: declared {pack['sha256']}, actual {actual_sha}"
            )

        if file_path.suffix == ".json":
            try:
                json.loads(content.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                fail(f"packs[{i}] ({rel_path}) is not valid JSON: {exc}")

    print(
        f"OK: {len(notices)} notice(s), {len(packs)} pack(s), {len(raw_bytes)} bytes validated."
    )


if __name__ == "__main__":
    main()

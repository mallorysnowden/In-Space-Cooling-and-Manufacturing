"""The vendored framework must stay byte-identical to thermosyphon-moonshot (see VENDORED.md)."""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _expected() -> dict[str, str]:
    rows = re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", (ROOT / "VENDORED.md").read_text(), re.M)
    return dict(rows)


def test_vendored_files_unchanged():
    expected = _expected()
    assert len(expected) == 10
    for rel, digest in expected.items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest, f"{rel} differs from moonshot b7a3baa"

"""Verify byte identity against SHA256SUMS.txt before running the article analyses."""
from pathlib import Path
from hashlib import sha256
import re

def check(root):
    manifest = root / 'SHA256SUMS.txt'
    if manifest.is_symlink():
        raise ValueError("Unexpected symbolic link in release manifest")
    expected = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, path = line.split("  ", 1)
        if (not re.fullmatch("[0-9a-f]{64}", digest) or path in expected or
              any(part in (".", "..", ".git", "") for part in path.split("/")) or
              "\\" in path or ":" in path or path == manifest.name):
            raise ValueError("Invalid entry in release manifest")
        expected[path] = digest
    if not expected:
        raise ValueError("Empty release manifest")
    actual = {}
    for f in root.rglob("*"):
        rel = f.relative_to(root)
        if rel.parts[0] == ".git" or f == manifest:
            continue
        if f.is_symlink():
            raise ValueError("Unexpected symbolic link in research release")
        if f.is_file():
            actual[rel.as_posix()] = sha256(f.read_bytes()).hexdigest()
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    changed = sorted(p for p in actual.keys() & expected.keys() if actual[p] != expected[p])
    if missing or extra or changed:
        for label, items in (("Missing", missing), ("Extra", extra), ("Changed", changed)):
            for item in items:
                print(label, repr(item))
        raise SystemExit("Use a fresh, unmodified checkout or extracted release for byte verification.")
    print("Verified", len(expected), "file digests plus the manifest.")
    print("Total files in this release:", len(expected)+1)

if __name__ == "__main__":
    check(Path(__file__).resolve().parent)

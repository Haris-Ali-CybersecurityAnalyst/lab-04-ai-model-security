"""Detect changed training labels by comparing them with a trusted manifest."""

import hashlib
from collections.abc import Sequence


def record_digest(index: int, image: bytes, label: int) -> str:
    """Bind the position, the pixels and the label of one training record."""
    digest = hashlib.sha256()
    digest.update(index.to_bytes(8, "big"))
    digest.update(image)
    digest.update(label.to_bytes(1, "big"))
    return digest.hexdigest()


def build_manifest(images: Sequence[bytes], labels: Sequence[int]) -> list[str]:
    return [record_digest(i, img, lab)
            for i, (img, lab) in enumerate(zip(images, labels, strict=True))]


def find_tampered(
    images: Sequence[bytes], labels: Sequence[int], manifest: Sequence[str]
) -> list[int]:
    """Return the index of every record that no longer matches the manifest."""
    current = build_manifest(images, labels)
    if len(current) != len(manifest):
        raise ValueError("Dataset size differs from the trusted manifest")
    return [i for i, (now, trusted) in enumerate(zip(current, manifest, strict=True))
            if now != trusted]

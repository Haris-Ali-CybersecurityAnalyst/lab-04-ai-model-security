"""Model integrity gateway: verify first, deserialize second."""

import hashlib
import io
import json
from pathlib import Path

import torch
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)


class IntegrityError(RuntimeError):
    """The artifact must not be loaded."""


def _manifest_path(model: Path) -> Path:
    return model.with_suffix(model.suffix + ".manifest.json")


def _signature_path(model: Path) -> Path:
    return model.with_suffix(model.suffix + ".sig")


def sign_model(model: Path, key: Ed25519PrivateKey, version: str) -> None:
    """Write a manifest and a detached Ed25519 signature beside the model."""
    manifest = json.dumps(
        {
            "file": model.name,
            "sha256": hashlib.sha256(model.read_bytes()).hexdigest(),
            "version": version,
        },
        sort_keys=True,
    ).encode()
    _manifest_path(model).write_bytes(manifest)
    _signature_path(model).write_bytes(key.sign(manifest))


def load_verified(model: Path, public_key: Ed25519PublicKey) -> dict[str, torch.Tensor]:
    """Return model weights only if the signature, name and digest all match."""
    try:
        blob = model.read_bytes()
        manifest = _manifest_path(model).read_bytes()
        signature = _signature_path(model).read_bytes()
    except FileNotFoundError as exc:
        raise IntegrityError(f"Missing artifact: {exc.filename}") from exc

    try:
        public_key.verify(signature, manifest)
    except InvalidSignature as exc:
        raise IntegrityError("Manifest signature is not trusted") from exc

    claims = json.loads(manifest)
    if claims["file"] != model.name:
        raise IntegrityError("Manifest belongs to a different model")
    if claims["sha256"] != hashlib.sha256(blob).hexdigest():
        raise IntegrityError("Model digest does not match the signed manifest")

    # Load the bytes that were hashed, not the path, so the file cannot be
    # swapped between the check and the use. weights_only blocks pickle code.
    return torch.load(io.BytesIO(blob), map_location="cpu", weights_only=True)

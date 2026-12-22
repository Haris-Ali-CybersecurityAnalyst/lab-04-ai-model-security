"""Read the original MNIST IDX files without a torchvision dependency."""

import gzip
from pathlib import Path

import numpy as np
import torch


def _read(path: Path, header: int) -> np.ndarray:
    with gzip.open(path, "rb") as handle:
        return np.frombuffer(handle.read(), dtype=np.uint8, offset=header)


def load_mnist(root: str | Path, train: bool) -> tuple[torch.Tensor, torch.Tensor]:
    """Return images scaled to [0, 1] with shape (N, 1, 28, 28), and labels."""
    root, prefix = Path(root), "train" if train else "t10k"
    images = _read(root / f"{prefix}-images-idx3-ubyte.gz", 16)
    labels = _read(root / f"{prefix}-labels-idx1-ubyte.gz", 8)
    x = torch.from_numpy(images.copy()).reshape(-1, 1, 28, 28).float() / 255
    return x, torch.from_numpy(labels.copy()).long()

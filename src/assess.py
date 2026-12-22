"""Train a baseline and a hardened model, then measure both under attack.

Usage: python src/assess.py --data data --out evidence/reference-run.json
"""

import argparse
import json
import platform
from pathlib import Path

import torch
from torch.nn import functional as F

from modelsec.attacks import fgsm, pgd
from modelsec.data import load_mnist
from modelsec.model import SmallCNN, count_parameters

EPSILONS = (0.05, 0.10, 0.20, 0.30)


def train(x, y, epochs: int, adversarial_eps: float | None = None) -> SmallCNN:
    model = SmallCNN()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    for _ in range(epochs):
        for batch in torch.randperm(len(x)).split(128):
            xb, yb = x[batch], y[batch]
            if adversarial_eps is not None:
                # Half clean, half adversarial, so clean accuracy is preserved.
                half = len(xb) // 2
                xb = torch.cat([xb[:half], fgsm(model, xb[half:], yb[half:], adversarial_eps)])
            optimizer.zero_grad()
            F.cross_entropy(model(xb), yb).backward()
            optimizer.step()
    return model.eval()


def accuracy(model, x, y, attack=None) -> float:
    correct = 0
    for xb, yb in zip(x.split(1000), y.split(1000), strict=True):
        xb = attack(model, xb, yb) if attack else xb
        with torch.no_grad():
            correct += (model(xb).argmax(1) == yb).sum().item()
    return round(100 * correct / len(x), 2)


def assess(model, x, y) -> dict:
    return {
        "clean": accuracy(model, x, y),
        "fgsm": {f"{e:.2f}": accuracy(model, x, y, lambda m, a, b, e=e: fgsm(m, a, b, e))
                 for e in EPSILONS},
        "pgd10": {f"{e:.2f}": accuracy(model, x, y, lambda m, a, b, e=e: pgd(m, a, b, e))
                  for e in EPSILONS},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data")
    parser.add_argument("--out", default="evidence/reference-run.json")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    torch.manual_seed(args.seed)
    x, y = load_mnist(args.data, train=True)
    xt, yt = load_mnist(args.data, train=False)
    baseline = train(x, y, args.epochs)
    hardened = train(x, y, args.epochs, adversarial_eps=0.20)
    report = {
        "settings": {
            "seed": args.seed, "epochs": args.epochs, "test_images": len(xt),
            "parameters": count_parameters(baseline), "torch": torch.__version__,
            "python": platform.python_version(),
        },
        "accuracy_percent": {"baseline": assess(baseline, xt, yt),
                             "hardened": assess(hardened, xt, yt)},
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

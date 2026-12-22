![Neural Network and AI Model Security](assets/banner.png)

# Neural Network and AI Model Security

![Status](https://img.shields.io/badge/status-completed-2ea44f)
[![Checks](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-04-ai-model-security/actions/workflows/checks.yml/badge.svg)](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-04-ai-model-security/actions/workflows/checks.yml)

A security assessment of a small PyTorch image classifier: how easily it can be fooled, whether changed training labels can be found, and how to refuse a tampered model file.

> [!NOTE]
> **How to read this repository.** The results are the ones recorded in the original lab. The code is a clean reference version of the design, prepared for publication with example names and addresses. It is not an export of the original environment. Lab evidence is listed in [`evidence/`](evidence/) and is added only after it has been sanitised.

## Architecture

![Assessment overview](assets/architecture.png)

## Recorded results

![Recorded accuracy under attack, before and after adversarial training](assets/results.png)

| Test | Before | After adversarial training |
|---|---:|---:|
| Accuracy under FGSM, epsilon 0.20 | 13.60% | 64.10% |
| Accuracy under PGD-10 | 0.20% | 16.58% |

| Other recorded results | |
|---|---:|
| Clean accuracy on 10,000 held-out images | 98.27% |
| Highest evasion rate | 98.64% |
| Changed labels found with a trusted manifest | 2,400 of 2,400 |
| Model integrity tests | 8/8 |

### What the numbers say

- **High accuracy is not robustness.** A model that was right 98.27% of the time was almost always wrong under PGD.
- **The defence helped, and it is still weak.** After adversarial training, PGD-10 still fooled the model more than 80% of the time. Reporting only the FGSM gain would give a false sense of safety.
- **Label detection depends on the manifest.** It finds every change made *after* the manifest was created. It cannot find data that was already bad.

## Reference run

![Reference run of the published code](assets/reference-run.png)

The published code was run once with a fixed seed. The full report is in [`evidence/reference-run.json`](evidence/reference-run.json). It uses its own training settings, so its numbers are separate from the recorded lab results. The pattern is the same: robustness falls as the attack gets stronger, and beyond the training strength the hardened model fails too.

## The integrity gateway

`load_verified()` refuses a model unless every step succeeds, in this order:

1. The Ed25519 signature on the manifest is valid for a trusted key.
2. The manifest names this file.
3. The SHA-256 digest matches the bytes in memory.
4. PyTorch loads those same bytes with `weights_only=True`.

The order matters. A PyTorch file can contain pickle code that runs on load, so the check has to come first. Loading the bytes that were hashed, and not reading the path again, stops an attacker from swapping the file in between.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q

mkdir -p data && for f in train-images-idx3 train-labels-idx1 t10k-images-idx3 t10k-labels-idx1; do
  curl -fsSL -o "data/$f-ubyte.gz" "https://ossci-datasets.s3.amazonaws.com/mnist/$f-ubyte.gz"
done
python src/assess.py --data data --out evidence/my-run.json   # a few minutes on a laptop CPU
```

## Repository map

| Path | Purpose |
|---|---|
| [`src/modelsec/model.py`](src/modelsec/model.py) | CNN with 26,698 parameters |
| [`src/modelsec/attacks.py`](src/modelsec/attacks.py) | FGSM and PGD |
| [`src/modelsec/poisoning.py`](src/modelsec/poisoning.py) | Manifest and changed-record search |
| [`src/modelsec/integrity.py`](src/modelsec/integrity.py) | Signing and verified loading |
| [`src/assess.py`](src/assess.py) | Full before-and-after assessment |
| [`docs/methodology.md`](docs/methodology.md) | Threat model, metrics and pitfalls |

## Limits

- MNIST is a simple dataset. These numbers do not carry over to production models.
- PGD-10 is a moderate attack. A stronger one, such as AutoAttack, would lower the robust accuracy.

## Related labs

- [Lab 03: AI Runtime Security](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-03-ai-runtime-security) protects how a model is used at runtime.
- [Lab 07: High-Availability Linux](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-07-high-availability-linux) uses the same SHA-256 approach to seal evidence.

---

**Haris Ali** · [GitHub](https://github.com/Haris-Ali-CybersecurityAnalyst) · [LinkedIn](https://www.linkedin.com/in/harisali-infosec) · [All labs](https://github.com/Haris-Ali-CybersecurityAnalyst/cybersecurity-labs-portfolio)

# Methodology

## Threat model

| Attack | Attacker can | Attacker cannot |
|---|---|---|
| FGSM and PGD | Read the weights and gradients, and change each pixel by up to epsilon | Change the model |
| Label poisoning | Change labels after the trusted manifest was created | Change the manifest |
| Model tampering | Replace the model, the manifest and the signature | Use the private signing key |

## Metrics

- **Robust accuracy:** share of all test images still classified correctly after the attack.
- **Evasion rate:** share of attacked images that are misclassified. Always state whether images that were wrong before the attack are included, because the two versions give different numbers.
- **Epsilon:** largest change to any pixel, on a scale from 0 to 1. At 0.20, the change is visible to a person.

## Pitfalls that make a model look safer than it is

| Pitfall | Safeguard |
|---|---|
| Testing only the attack used in training | PGD is measured as well as FGSM |
| Attack leaves the valid pixel range | Results are clipped to 0 to 1, and a test checks it |
| PGD starts on a flat spot | It starts at a random point inside the budget |
| Clean accuracy falls unnoticed | Clean accuracy is reported beside robust accuracy |
| Gradients vanish and the attack fails | Compare with a transfer attack or AutoAttack before making a strong claim |

## References

- Goodfellow, Shlens and Szegedy, [Explaining and Harnessing Adversarial Examples](https://arxiv.org/abs/1412.6572)
- Madry et al., [Towards Deep Learning Models Resistant to Adversarial Attacks](https://arxiv.org/abs/1706.06083)
- [MITRE ATLAS](https://atlas.mitre.org/)

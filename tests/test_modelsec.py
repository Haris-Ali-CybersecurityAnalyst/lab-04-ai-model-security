import pickle

import pytest
import torch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from modelsec.attacks import fgsm, pgd
from modelsec.integrity import IntegrityError, load_verified, sign_model
from modelsec.model import SmallCNN, count_parameters
from modelsec.poisoning import build_manifest, find_tampered


@pytest.fixture
def signed(tmp_path):
    key = Ed25519PrivateKey.generate()
    path = tmp_path / "model.pt"
    torch.save(SmallCNN().state_dict(), path)
    sign_model(path, key, "1.0.0")
    return path, key


def test_parameter_count():
    assert count_parameters(SmallCNN()) == 26_698


@pytest.mark.parametrize("attack", [fgsm, pgd])
def test_attack_respects_budget_and_pixel_range(attack):
    torch.manual_seed(0)
    x, y = torch.rand(4, 1, 28, 28), torch.tensor([0, 1, 2, 3])
    adv = attack(SmallCNN(), x, y, 0.1)
    assert (adv - x).abs().max() <= 0.1 + 1e-6
    assert adv.min() >= 0 and adv.max() <= 1
    assert not torch.equal(adv, x)


def test_label_flips_are_located_exactly():
    images, labels = [bytes([i]) * 4 for i in range(50)], [i % 10 for i in range(50)]
    manifest = build_manifest(images, labels)
    for i in (3, 17, 42):
        labels[i] = (labels[i] + 1) % 10
    assert find_tampered(images, labels, manifest) == [3, 17, 42]


def test_dataset_size_change_is_rejected():
    with pytest.raises(ValueError):
        find_tampered([b"a"], [1], [])


def test_valid_model_loads(signed):
    path, key = signed
    SmallCNN().load_state_dict(load_verified(path, key.public_key()))


def test_modified_weights_are_rejected(signed):
    path, key = signed
    path.write_bytes(path.read_bytes() + b"x")
    with pytest.raises(IntegrityError, match="digest"):
        load_verified(path, key.public_key())


def test_modified_manifest_is_rejected(signed):
    path, key = signed
    manifest = path.with_suffix(".pt.manifest.json")
    manifest.write_bytes(manifest.read_bytes().replace(b"1.0.0", b"9.9.9"))
    with pytest.raises(IntegrityError, match="signature"):
        load_verified(path, key.public_key())


def test_untrusted_signer_is_rejected(signed):
    path, _ = signed
    with pytest.raises(IntegrityError, match="signature"):
        load_verified(path, Ed25519PrivateKey.generate().public_key())


@pytest.mark.parametrize("suffix", [".pt.sig", ".pt.manifest.json"])
def test_missing_companion_file_is_rejected(signed, suffix):
    path, key = signed
    path.with_suffix(suffix).unlink()
    with pytest.raises(IntegrityError, match="Missing"):
        load_verified(path, key.public_key())


def test_renamed_model_is_rejected(signed):
    path, key = signed
    for suffix in ("", ".manifest.json", ".sig"):
        path.with_name(path.name + suffix).rename(path.with_name("other.pt" + suffix))
    with pytest.raises(IntegrityError, match="different model"):
        load_verified(path.with_name("other.pt"), key.public_key())


def test_pickle_payload_is_blocked_even_when_signed(tmp_path):
    class Payload:
        def __reduce__(self):
            return (print, ("executed",))

    key, path = Ed25519PrivateKey.generate(), tmp_path / "evil.pt"
    torch.save(Payload(), path)
    sign_model(path, key, "1.0.0")
    with pytest.raises(pickle.UnpicklingError):
        load_verified(path, key.public_key())

"""Tests de la porte de qualité (sans modèle ni données)."""
import sys

sys.path.append("src")
from verifier_qualite import verifier  # noqa: E402

SEUILS = {"roc_auc_min": 0.80, "f1_min": 0.50}


def test_modele_au_dessus_des_seuils_accepte():
    assert verifier({"roc_auc": 0.8588, "f1": 0.5874}, SEUILS) == []


def test_auc_trop_basse_refusee():
    assert verifier({"roc_auc": 0.75, "f1": 0.5874}, SEUILS) == ["roc_auc = 0.75 < 0.8"]


def test_f1_trop_bas_refuse():
    assert verifier({"roc_auc": 0.8588, "f1": 0.40}, SEUILS) == ["f1 = 0.4 < 0.5"]


def test_seuil_exactement_atteint_accepte():
    assert verifier({"roc_auc": 0.80, "f1": 0.50}, SEUILS) == []

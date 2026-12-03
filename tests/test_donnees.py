"""Tests des données brutes : le « contrat » que data/raw/releves.csv doit respecter.

Si un test échoue, ce n'est pas le code qui est en cause, ce sont les données reçues.
"""
import pandas as pd
import pytest

COLONNES = ["date_heure", "heure", "jour_semaine", "vacances_scolaires", "jour_ferie",
            "meteo", "temperature", "velos_dispo", "evenement_arena", "evenement_nom",
            "vide_dans_1h"]


@pytest.fixture(scope="module")
def releves():
    return pd.read_csv("data/raw/releves.csv")


def test_colonnes_attendues(releves):
    assert list(releves.columns) == COLONNES


def test_aucune_valeur_manquante(releves):
    # evenement_nom est vide quand il n'y a pas d'événement : c'est normal
    assert not releves.drop(columns=["evenement_nom"]).isna().any().any()


def test_une_ligne_par_heure(releves):
    assert releves["date_heure"].is_unique


def test_modalites_connues(releves):
    assert set(releves["meteo"]) <= {"soleil", "nuageux", "pluie"}
    assert set(releves["jour_semaine"]) <= {"lundi", "mardi", "mercredi", "jeudi",
                                            "vendredi", "samedi", "dimanche"}
    assert set(releves["evenement_arena"]) <= {"aucun", "concert", "spectacle"}


def test_valeurs_dans_les_plages(releves):
    assert releves["heure"].between(0, 23).all()
    assert (releves["velos_dispo"] >= 0).all()
    assert releves["temperature"].between(-20, 45).all()
    for col in ["vacances_scolaires", "jour_ferie"]:
        assert set(releves[col]) <= {0, 1}


def test_cible_binaire_et_taux_plausible(releves):
    assert set(releves["vide_dans_1h"]) <= {0, 1}
    assert 0.05 <= releves["vide_dans_1h"].mean() <= 0.50

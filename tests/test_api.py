"""Tests de l'API.

À lancer après l'entraînement : l'API charge models/model.pkl à son démarrage.
Lancer : pytest tests/test_api.py -v   (depuis la racine du projet)
"""
import sys

import pytest

sys.path.insert(0, ".")          # pour que « from app.main import app » fonctionne

# Un relevé valide : sortie de concert, mardi soir de pluie, 3 vélos restants.
RELEVE = {"heure": 22, "jour_semaine": "mardi", "vacances_scolaires": 0, "jour_ferie": 0,
          "meteo": "pluie", "temperature": 9.5, "velos_dispo": 3,
          "evenement_arena": "concert"}


@pytest.fixture(scope="module")
def api():
    """Un faux client HTTP qui appelle l'API sans lancer uvicorn."""
    from fastapi.testclient import TestClient

    from app.main import app
    return TestClient(app)


def test_health(api):
    reponse = api.get("/health")
    assert reponse.status_code == 200
    assert reponse.json()["status"] == "ok"
    assert "version" in reponse.json()


def test_predict(api):
    reponse = api.post("/predict", json=RELEVE)
    assert reponse.status_code == 200
    assert 0 <= reponse.json()["risque"] <= 1


def test_refuse_une_meteo_inconnue(api):
    reponse = api.post("/predict", json=RELEVE | {"meteo": "neige"})
    assert reponse.status_code == 422


@pytest.mark.parametrize("modif", [
    {"heure": 25},
    {"heure": -1},
    {"velos_dispo": -3},
    {"jour_semaine": "lundy"},
    {"evenement_arena": "match"},
    {"vacances_scolaires": 2},
    {"champ_inconnu": 1},
])
def test_refuse_les_releves_invalides(api, modif):
    reponse = api.post("/predict", json=RELEVE | modif)
    assert reponse.status_code == 422

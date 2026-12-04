"""API de prédiction VéloCité."""
import sys
from pathlib import Path
from typing import Literal

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

sys.path.append("src")
from predict import charger_modele, preparer  # noqa: E402

# Version du service, lue dans le fichier VERSION (« dev » s'il n'existe pas)
VERSION = Path("VERSION").read_text().strip() if Path("VERSION").exists() else "dev"

app = FastAPI(title="VéloCité - station Accor Arena vide dans l'heure", version=VERSION)
model = charger_modele("models/model.pkl")


class Releve(BaseModel):
    """Un relevé horaire. Toute valeur hors de ces règles est refusée avec l'erreur 422."""
    model_config = ConfigDict(extra="forbid")      # champ inconnu -> 422

    heure: int = Field(ge=0, le=23)                 # 0 à 23
    jour_semaine: Literal["lundi", "mardi", "mercredi", "jeudi", "vendredi",
                          "samedi", "dimanche"]
    vacances_scolaires: Literal[0, 1]
    jour_ferie: Literal[0, 1]
    meteo: Literal["soleil", "nuageux", "pluie"]    # "neige" -> 422
    temperature: float = Field(ge=-20, le=45)
    velos_dispo: int = Field(ge=0)
    evenement_arena: Literal["aucun", "concert", "spectacle"]


@app.get("/health")
def health():
    return {"status": "ok", "version": VERSION}


@app.post("/predict")
def predict(releve: Releve):
    X = preparer(pd.DataFrame([releve.model_dump()]), model.feature_names_in_)
    risque = float(model.predict_proba(X)[0, 1])
    return {"risque": round(risque, 3), "vide_dans_1h": risque >= 0.5}

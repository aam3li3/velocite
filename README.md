# VéloCité : la station de vélos de l'Accor Arena sera-t-elle vide dans l'heure ?

[![CI](https://github.com/aam3li3/velocite/actions/workflows/ci.yml/badge.svg)](https://github.com/aam3li3/velocite/actions/workflows/ci.yml)

TP maison du cours MLOps (aivancity, PGE3), **en binôme**. **Version de départ** : le prototype
d'un data scientist, qui « marche sur son PC ». À vous d'en faire un service
reproductible, testé, intégré en continu, conteneurisé et livré en **deux versions** (consignes :
`tp-maison-velocite.html`). À rendre le **dimanche 6 décembre 2026 à 23h59**, sur Blackboard : le **projet en ZIP** + le lien du **dépôt GitHub public**.

## Le cas

VéloCité est une équipe **fictive** d'exploitation de vélos en libre-service. Elle
s'occupe d'une station bien réelle : celle de **Paris-Bercy, devant l'Accor Arena**
(12e). À la sortie d'un concert, des centaines de spectateurs cherchent un vélo
en même temps ; le week-end, Bercy Village et le parc de Bercy attirent du monde.
L'équipe veut prévoir **si la station sera vide dans l'heure** pour y envoyer à
l'avance un camion de vélos.

## Les données (`data/raw/`)

`releves.csv` : un relevé par heure, du 1er octobre au 25 novembre 2026 (1344 lignes).

- **Réel** : dates, vacances de la Toussaint (zone C), 1er et 11 Novembre, programmation
  de l'Accor Arena (relevée sur des billetteries en ligne, une date a pu changer),
  météo heure par heure à Bercy (`meteo_bercy.csv`, Open-Meteo, licence CC BY 4.0).
- **Simulé** : le nombre de vélos et la cible. Ce ne sont **pas** des données d'un
  opérateur de vélos. Le script `src/generer_donnees.py` les recrée à l'identique.

| Colonne | Signification |
|---|---|
| `date_heure` | date et heure du relevé (heure de Paris) |
| `heure` | 0 à 23 |
| `jour_semaine` | `lundi` … `dimanche` |
| `vacances_scolaires` | 1 pendant les vacances de la Toussaint |
| `jour_ferie` | 1 le 1er et le 11 novembre |
| `meteo` | `soleil`, `nuageux` ou `pluie` (vraie météo de l'heure) |
| `temperature` | température de l'heure, en °C (Open-Meteo) |
| `velos_dispo` | vélos présents au moment du relevé (0 à 35) |
| `evenement_arena` | `aucun`, `concert` ou `spectacle` (de 18 h à 23 h les soirs d'événement) |
| `evenement_nom` | nom de l'artiste ou du spectacle (vide sinon) |
| `vide_dans_1h` | **cible** : 1 si la station a été vide dans l'heure suivante |

## Structure

```
data/raw/releves.csv       données (cible incluse)
data/raw/meteo_bercy.csv   vraie météo horaire à Bercy
params.yaml                paramètres
src/generer_donnees.py     recrée releves.csv (déjà fait)
src/prepare.py             encodage + découpage -> data/processed/
src/train.py               entraînement -> models/model.pkl
src/evaluate.py            évaluation -> metrics.json
src/predict.py             prédiction sur un CSV
app/main.py                API FastAPI (/health, /predict)
tests/                     tests pytest (test_api.py : squelette à compléter)
```

## Installation (Python 3.12 conseillé)

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

Sur Mac, `md5sum` n'existe pas : `md5 -r fichier` donne la même empreinte.

## Utilisation (toujours depuis la racine du projet)

```bash
python src/prepare.py
python src/train.py
python src/evaluate.py
python src/predict.py data/raw/releves.csv
pytest                             # test_api.py : 2 tests « skipped » à compléter
uvicorn app.main:app --port 8000   # puis http://127.0.0.1:8000/docs
```

Exemple : sortie de concert, un mardi soir de pluie, 3 vélos restants :

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"pluie","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
```

## Défauts trouvés

Défauts du prototype de départ, trouvés et corrigés au fil des étapes (chaque ligne
correspond à une branche/PR) :

- **Graines aléatoires non fixées** (`fix/graines`) : le découpage train/test
  (`train_test_split`) et l'entraînement (`RandomForestClassifier`) n'utilisaient pas
  `params["seed"]`. Deux exécutions de la même chaîne donnaient donc des métriques
  différentes. Corrigé en passant `random_state=params["seed"]` aux deux.
- **Dépendances non épinglées** (`fix/versions`) : `requirements.txt` ne fixait aucune
  version (`numpy`, `pandas`, `scikit-learn`...), donc une nouvelle version publiée en
  amont peut casser le projet sans prévenir. Corrigé en épinglant chaque dépendance
  (`numpy==2.5.5`, etc.).
- **Aucune vérification des données en entrée de la chaîne** (`feat/run-sh`) :
  `data/raw/releves.csv` pouvait être modifié ou corrompu sans que personne ne s'en
  rende compte avant l'entraînement. Corrigé en ajoutant `src/verifier_donnees.py`
  (contrôle de l'empreinte md5) en première étape de `run.sh`.
- **Aucune porte de qualité avant mise en service** (`feat/qualite`) : un modèle moins
  bon qu'avant (AUC ou F1 en baisse) pouvait être déployé sans qu'on ne le détecte.
  Corrigé en ajoutant `src/verifier_qualite.py`, qui fait échouer la chaîne (`run.sh`)
  si les métriques passent sous un seuil.
- **L'API ne validait pas les relevés reçus** (`feat/docker-api`) : un relevé invalide
  (`meteo` inconnue, `heure` hors de 0-23, champ manquant ou inconnu...) faisait planter
  l'API avec une erreur 500 au lieu d'être rejeté proprement. Corrigé en décrivant les
  règles de validation dans le modèle Pydantic `Releve` (`Literal`, bornes `Field`,
  `extra="forbid"`) : l'API répond maintenant 422 avec le détail de l'erreur.

## Preuves (Docker, versions, API)

Captures prises sur Windows après `docker compose up -d --build` (voir `compose.yaml`).

**Les deux images versionnées (`docker images velocite`) :**

![docker images velocite](captures/docker-images.png)

**Bascule entre les versions 1.1.0 et 1.0.0 (retour arrière), via `/health`:**

```bash
$env:VERSION = "1.1.0"; docker compose up -d --no-build; curl.exe http://127.0.0.1:8000/health
$env:VERSION = "1.0.0"; docker compose up -d --no-build; curl.exe http://127.0.0.1:8000/health
```

![bascule de version](captures/bascule-version.png)

**Conteneur en bonne santé (`docker compose ps`) :**

![docker compose ps healthy](captures/compose-ps-healthy.png)

**Utilisateur non-root dans le conteneur (bonus) :**

```bash
docker compose exec api whoami   # -> velo
```

![whoami non-root](captures/whoami-non-root.png)

**`/predict` avec un relevé valide (200) :**

![curl relevé valide 200](captures/curl-releve-valide-200.png)

**`/predict` avec une météo inconnue (422) :**

![curl météo neige 422](captures/curl-meteo-neige-422.png)

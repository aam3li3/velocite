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
src/verifier_donnees.py    contrôle md5 des données brutes
src/verifier_qualite.py    porte de qualité (seuils de params.yaml)
run.sh                     chaîne complète
tests/                     tests pytest : données, qualité, API (21 tests)
Dockerfile, compose.yaml   image et service (healthcheck)
VERSION, CHANGELOG.md      version livrée et journal des versions
.github/workflows/ci.yml   intégration continue
exemples/                  relevés JSON pour tester /predict avec curl
captures/                  preuves (Docker, versions, API)
```

## Relancer le projet depuis un poste neuf

Python 3.12 et Docker sont nécessaires. Toujours depuis la racine du projet.

```bash
git clone https://github.com/aam3li3/velocite.git
cd velocite
python3.12 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\Activate.ps1
pip install -r requirements.txt    # versions épinglées avec ==
./run.sh                           # md5 des données, préparation, entraînement, évaluation, porte de qualité
pytest -v                          # 21 tests : données, porte de qualité, API
docker compose up -d --build       # API sur http://127.0.0.1:8000 (doc : /docs)
docker compose ps                  # STATUS : healthy
docker compose down                # arrêter
```

Sous Windows (PowerShell), `./run.sh` ne se lance pas : exécuter ses 5 lignes `python src/...` une par une.

Exemple : sortie de concert, un mardi soir de pluie, 3 vélos restants (fichier `exemples/releve.json`) :

```bash
curl -i -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d @exemples/releve.json
# HTTP/1.1 200 OK   {"risque":0.74,"vide_dans_1h":true}
curl -i -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d @exemples/neige.json
# HTTP/1.1 422 Unprocessable Entity   (meteo doit être soleil, nuageux ou pluie)
```

## Métriques et reproductibilité

Avant correction (prototype de départ, sans graines) : deux lancements de suite, deux résultats différents.

| Lancement | accuracy | f1 | roc_auc |
|---|---|---|---|
| 1 | 0.8216 | 0.6418 | 0.872 |
| 2 | 0.7993 | 0.5909 | 0.873 |

Après correction (graines lues dans `params.yaml`) : deux `./run.sh` de suite donnent exactement les mêmes métriques. Le résultat est aussi identique dans un clone neuf du dépôt, et sur Windows comme sur Mac.

| Version | accuracy | f1 | roc_auc |
|---|---|---|---|
| 1.0.0 (`max_depth` 8) | 0.7807 | 0.5874 | 0.8588 |
| 1.1.0 (`max_depth` 12) | 0.8141 | 0.6154 | 0.8524 |

Les données sont vérifiées à chaque lancement : si `data/raw/releves.csv` est modifié, son empreinte md5 change et `run.sh` s'arrête dès la 1re étape.

## Seuils de qualité (porte de qualité)

Dans `params.yaml` : `roc_auc_min: 0.80` et `f1_min: 0.50`. `src/verifier_qualite.py` arrête `run.sh` (et donc la CI) si le modèle est en dessous.

- **ROC AUC ≥ 0,80** : un modèle qui répond au hasard obtient 0,50. On exige un modèle qui classe nettement mieux les heures à risque.
- **F1 ≥ 0,50** : environ 20 % des heures sont « vide dans l'heure ». Un modèle naïf qui répond toujours « vide » obtient un F1 de 0,33. On exige nettement mieux.
- Les seuils sont un peu sous nos scores (0,85 et 0,59) : une petite variation passe, mais un modèle nettement dégradé est refusé. Preuve : avec `f1_min: 0.60`, `run.sh` s'arrête sur « Qualité INSUFFISANTE : f1 = 0.5874 < 0.6 ».

## Intégration continue

À chaque push sur `main` et à chaque pull request, GitHub Actions (`.github/workflows/ci.yml`) :

1. installe le projet sur une machine Ubuntu neuve ;
2. lance `./run.sh` puis `pytest -v` ;
3. construit l'image Docker et vérifie que `/health` répond.

Le badge en haut de cette page affiche l'état du dernier passage sur `main`.

## Versions

| Étiquette | Image | Changement |
|---|---|---|
| `v1.0.0` | `velocite:1.0.0` | prototype corrigé (étapes 1 à 6) |
| `v1.1.0` | `velocite:1.1.0` | `max_depth` 8 -> 12 (un seul réglage) |

**La v1.1.0 est-elle meilleure ?** Elle repère mieux les stations qui vont se vider (F1 0,5874 -> 0,6154, accuracy 0,7807 -> 0,8141), pour un ROC AUC à peine plus bas (0,8588 -> 0,8524), qui reste au-dessus du seuil.
**La garderiez-vous ?** Oui : prévenir à temps qu'une station va se vider est le but de VéloCité. Si besoin, le retour à la 1.0.0 prend une commande (voir la bascule ci-dessous). Détail dans `CHANGELOG.md`.

## Bonus

- **Image non-root** : le service tourne dans le conteneur avec l'utilisateur `velo` (instruction `USER` du Dockerfile) et non `root`. Si quelqu'un prenait le contrôle de l'API, il n'aurait pas les droits d'administrateur dans le conteneur. Preuve : `docker compose exec api whoami` répond `velo` (capture ci-dessous).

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

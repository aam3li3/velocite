# Journal des versions (CHANGELOG)

Toutes les évolutions notables du service VéloCité.
Métriques mesurées sur le jeu de test (269 relevés, graine 42).

## [1.0.0] - 2026-12-05

Première version livrable : le prototype rendu reproductible, testé, vérifié par la CI et conteneurisé.

### Corrigé
- Graines aléatoires lues dans `params.yaml` (`train_test_split` et `RandomForestClassifier`) : deux lancements donnent les mêmes métriques.
- Versions des dépendances épinglées avec `==` dans `requirements.txt`.
- L'API renvoie 422 (et non 500) pour un relevé invalide (météo inconnue, heure hors 0-23, champ inconnu...).
- Fins de ligne figées (`.gitattributes`) : même empreinte md5 sous Windows, Mac et Linux.

### Ajouté
- `run.sh` : vérification md5 des données, préparation, entraînement, évaluation, porte de qualité.
- Porte de qualité : `roc_auc >= 0.80` et `f1 >= 0.50`, sinon la chaîne s'arrête.
- Tests pytest : données, porte de qualité, API (21 tests).
- CI GitHub Actions (run.sh, pytest, construction de l'image et vérification de /health) et badge.
- `Dockerfile` (python:3.12-slim, utilisateur non-root), `compose.yaml` avec healthcheck, version dans `/health`.

### Métriques
| accuracy | f1 | roc_auc |
|---|---|---|
| 0.7807 | 0.5874 | 0.8588 |

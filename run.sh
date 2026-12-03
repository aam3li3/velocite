#!/usr/bin/env bash
# Chaîne complète VéloCité : vérifier les données, préparer, entraîner, évaluer.
# Usage (depuis la racine du projet, .venv activé) : ./run.sh
# set -e : on s'arrête à la première commande qui échoue
set -e

echo "== 1/4 Vérification des données (md5)"
python src/verifier_donnees.py

echo "== 2/4 Préparation"
python src/prepare.py

echo "== 3/4 Entraînement"
python src/train.py

echo "== 4/4 Évaluation"
python src/evaluate.py

echo "== Chaîne terminée sans erreur"

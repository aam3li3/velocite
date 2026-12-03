"""Vérifie que les données brutes n'ont pas changé (empreinte md5)."""
import hashlib
import sys

FICHIER = "data/raw/releves.csv"
REFERENCE = "data/raw/releves.csv.md5"

attendu = open(REFERENCE).read().split()[0]
calcule = hashlib.md5(open(FICHIER, "rb").read()).hexdigest()

if calcule != attendu:
    print(f"ERREUR : {FICHIER} a changé (attendu {attendu}, obtenu {calcule})")
    sys.exit(1)
print(f"OK : {FICHIER} est intact ({calcule})")

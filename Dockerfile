# Image du service VéloCité
# Construire :  docker build -t velocite:1.0.0 .
# Lancer     :  docker run --rm -p 8000:8000 velocite:1.0.0
# Le modèle doit exister AVANT la construction : entraîner d'abord (run.sh).

# 1. Image de départ : Debian minimale avec Python 3.12
FROM python:3.12-slim

# 2. Dossier de travail dans le conteneur
WORKDIR /app

# 3. Dépendances d'abord : Docker garde cette étape en cache tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Puis seulement ce dont le service a besoin : le code, le modèle entraîné et la version
COPY src/ src/
COPY app/ app/
COPY models/model.pkl models/
COPY VERSION .

# 5. Bonus : ne pas tourner en root (utilisateur sans droits d'administration)
RUN useradd --create-home velo
USER velo

# 6. Port de l'API et commande lancée au démarrage du conteneur
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

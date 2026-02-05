# Utiliser l'image officielle Python 3.12
FROM python:3.12-slim

# Empêcher Python d'écrire des fichiers .pyc
ENV PYTHONDONTWRITEBYTECODE 1
# Assurer que la sortie de Python est affichée immédiatement
ENV PYTHONUNBUFFERED 1

# Définir le répertoire de travail dans le conteneur
WORKDIR /app

# Installer les dépendances
# Copier d'abord le fichier des dépendances pour profiter du cache Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le reste du code de l'application
COPY . .

# Le port que le conteneur exposera (sera mappé dans docker-compose.yml)
EXPOSE 8000

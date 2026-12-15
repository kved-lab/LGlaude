#!/usr/bin/env bash
# Déploiement de La Bourse de fred : à lancer sur le serveur, depuis la racine du dépôt.
set -euo pipefail

cd "$(dirname "$0")"

echo "→ Récupération de la dernière version (main)…"
git fetch origin main
git reset --hard origin/main

echo "→ Mise à jour des cotations…"
python3 update_quotes.py "$(pwd)/data.json" || echo "Avertissement : cotations non mises à jour."

echo "→ Déploiement terminé : $(git rev-parse --short HEAD)"

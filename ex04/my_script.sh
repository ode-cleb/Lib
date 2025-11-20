#!/usr/bin/env bash
set -euo pipefail

# Se placer dans le dossier du script
cd "$(dirname "$0")"

# Crée le virtualenv Python 3 nommé django_venv
python3 -m venv django_venv

# Active le virtualenv dans le shell courant (si le script est sourcé)
. django_venv/bin/activate

# Met à jour pip et installe les dépendances
pip install --upgrade pip
pip install -r requirements.txt

echo "Virtualenv django_venv créé et activé. Source ce script pour conserver l'activation :"
echo "source $(pwd)/script.sh"

#!/bin/bash

# Affiche la version de pip
pip3 --version || { echo "pip3 n'est pas disponible."; exit 1; }

# Se placer dans le dossier où se trouve le script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR" || exit 1

# Nettoyer une éventuelle ancienne installation
rm -rf local_lib

# Installer la version de développement de path.py dans local_lib
# et écrire les logs dans install.log
pip3 install --upgrade \
  --target=local_lib \
  git+https://github.com/jaraco/path.git \
  > install.log 2>&1

if [ $? -ne 0 ]; then
  echo "Erreur : l'installation de path.py a échoué. Consultez install.log."
  exit 1
fi

echo "Installation de path.py terminée avec succès."

# Exécuter le programme Python en utilisant local_lib comme bibliothèque locale
PYTHONPATH="local_lib" python3 my_program.py
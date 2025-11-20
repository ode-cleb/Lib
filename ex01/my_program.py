#!/usr/bin/env python3

from path import Path

def my_program():
# Créer un dossier
    dir = Path("output")
    dir.mkdir_p()

#Creer un fichier dans ce dossier
    file_path = dir / "test.txt"

#Ecrire qqchose dans le fichier
    message = "Hello from path.py!\n"
    file_path.write_text(message)

#Lire et afficher le contenu
    content = file_path.read_text()
    print(content)

if __name__ == "__main__":
    my_program()
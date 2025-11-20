#!/usr/bin/env python3            # Shebang : exécuter avec l'interpréteur Python 3 trouvé dans le PATH

import sys                       # Module standard pour accéder aux arguments et infos système
import requests                  # Bibliothèque HTTP pour faire les requêtes web
from bs4 import BeautifulSoup    # Outil de parsing HTML/XML pour extraire des éléments

BASE_URL = "https://en.wikipedia.org"  # URL de base de Wikipédia (version anglaise) pour construire les liens absolus


def build_start_url(query: str) -> str:
    """
    Construit l'URL de départ à partir de la requête utilisateur.
    On remplace les espaces par des underscores comme sur Wikipédia.
    """
    title = query.replace(" ", "_")            # Remplace les espaces par des underscores pour suivre la convention Wikipédia
    return f"{BASE_URL}/wiki/{title}"           # Assemble et renvoie l'URL complète de l'article de départ


def get_soup(url: str) -> BeautifulSoup | None:
    """
    Télécharge l'URL et renvoie un objet BeautifulSoup.
    En cas de problème réseau ou HTTP, affiche un message et renvoie None.
    """
    headers = {
        "User-Agent": "PiscineDjango-roads_to_philosophy/1.0"  # UA personnalisé pour l’identification polie auprès de Wikipédia
    }
    try:
        resp = requests.get(url, headers=headers, timeout=10)  # Effectue la requête HTTP avec un délai max de 10s
        resp.raise_for_status()                                # Soulève une exception si le statut HTTP n’est pas 2xx
    except requests.RequestException:                          # Attrape toute erreur réseau/HTTP (timeout, 404, etc.)
        print("Error: unable to retrieve the Wikipedia page.") # Affiche un message d’erreur générique
        return None                                            # Renvoie None pour signaler l’échec

    return BeautifulSoup(resp.text, "html.parser")             # Parse le HTML retourné et renvoie l’objet BeautifulSoup


def get_title(soup: BeautifulSoup) -> str | None:
    """
    Récupère le titre de la page (balise <h1 id="firstHeading">).
    """
    h1 = soup.find("h1", id="firstHeading")   # Cherche l’en-tête principal de la page
    if not h1:                                # Si non trouvé (page atypique ou erreur de parse)
        return None                           # Signale l’absence de titre
    return h1.get_text(strip=True)            # Extrait et renvoie le texte du titre sans espaces superflus


def find_first_valid_link(soup: BeautifulSoup) -> str | None:
    """
    Trouve le premier lien 'valide' de l'introduction :
    - dans les paragraphes du contenu principal
    - href commence par /wiki/
    - ne contient pas ':' (évite Help:, File:, etc.)
    - ne commence pas par '#'
    Renvoie l'URL absolue ou None si aucun lien valide trouvé.
    """
    content = soup.find(id="mw-content-text")           # Localise le bloc principal du contenu de l’article
    if not content:                                     # Si le bloc n’existe pas (structure inattendue)
        return None                                     # Renvoie None (aucun lien exploitable)

    # Les paragraphes de l'intro sont les premiers <p> du contenu
    for p in content.find_all("p", recursive=True):     # Parcourt tous les paragraphes du contenu
        for a in p.find_all("a", href=True):            # Parcourt tous les liens présents dans ce paragraphe
            href = a["href"]                            # Récupère la valeur de l’attribut href
            # on ignore les ancres internes et les liens hors articles
            if not href.startswith("/wiki/"):           # Si ce n’est pas un lien vers un article (chemin wiki)
                continue                                # Passe au lien suivant
            # évite les pages de type Help:, File:, Category:, etc.
            article_part = href[len("/wiki/"):]         # Extrait la partie après /wiki/ pour inspection
            if ":" in article_part:                     # Si un ':' apparaît, c’est un espace de nom non article
                continue                                # Ignore ce lien
            # ok, lien vers un article
            return BASE_URL + href                      # Construit l’URL absolue et la renvoie immédiatement

    return None                                         # Aucun lien valide trouvé dans les paragraphes


def main() -> None:
    if len(sys.argv) != 2:                              # Vérifie qu’un seul argument (le sujet) est fourni
        # Le sujet ne précise pas explicitement, mais on choisit de ne rien faire
        # s'il n'y a pas exactement un argument.
        print("Usage: python3 roads_to_philosophy.py <QUERY>")
        return                                          # Sort silencieusement si le nombre d’arguments est incorrect

    start_query = sys.argv[1]                           # Récupère le terme de départ passé en argument
    current_url = build_start_url(start_query)          # Construit l’URL de l’article initial

    visited_titles: list[str] = []                      # Historique ordonné des titres déjà visités (pour l’affichage)
    visited_set: set[str] = set()                       # Ensemble des titres visités (pour détecter les boucles)

    while True:                                         # Boucle jusqu’à atteindre Philosophy, un cul-de-sac ou une boucle
        soup = get_soup(current_url)                    # Télécharge et parse la page courante
        if soup is None:                                # Si échec réseau/HTTP
            # erreur réseau ou HTTP déjà affichée
            return                                      # Arrêt du programme

        title = get_title(soup)                         # Extrait le titre de la page
        if not title:                                   # Si pas de titre récupérable
            print("Error: unable to find page title.")  # Signale l’erreur
            return                                      # Arrête le programme

        if title in visited_set:                        # Si on a déjà vu ce titre (boucle détectée)
            print("It leads to an infinite loop !")     # Informe qu’on tourne en rond
            return                                      # Stoppe l’exécution

        print(title)                                    # Affiche le titre actuel
        visited_titles.append(title)                    # Ajoute le titre à la liste (ordre de visite)
        visited_set.add(title)                          # Ajoute le titre à l’ensemble (détection rapide)

        if title == "Philosophy":                       # Condition de succès : on a atteint la page Philosophy
            count = len(visited_titles)                 # Calcule le nombre total d’étapes parcourues
            print(f"{count} roads from {start_query} to philosophy !")  # Message final avec le nombre d’étapes
            return                                      # Termine le programme

        next_url = find_first_valid_link(soup)          # Cherche le prochain lien “valide” dans l’intro
        if not next_url:                                # Si aucun lien trouvé (impasse)
            print("It leads to a dead end !")           # Informe qu’on est bloqué
            return                                      # Arrête le programme

        current_url = next_url                          # Met à jour l’URL courante pour l’itération suivante


if __name__ == "__main__":                              # Point d’entrée quand le script est exécuté directement
    main()                                              # Lance la logique principale

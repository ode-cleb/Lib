#!/usr/bin/env python3

import sys
import requests
import dewiki


WIKI_API_URL = "https://fr.wikipedia.org/w/api.php"


def get_wikipedia_text(query: str) -> str | None:
    """
    Renvoie le texte d'un article Wikipédia correspondant à `query`,
    ou None en cas de problème (réseau, pas de résultat, etc.).
    """

    params = {
        "action": "query",
        "format": "json",
        "prop": "extracts",
        "generator": "search",   # on utilise le moteur de recherche
        "gsrsearch": query,      # texte recherché (tolère les fautes)
        "gsrlimit": 1,           # on ne prend que le premier résultat
        "explaintext": 1,        # texte brut
        "redirects": 1,
    }

    headers = {
        "User-Agent": "PiscineDjango-ex02/1.0 (Kali VM exercice 02)"
    }

    try:
        response = requests.get(
            WIKI_API_URL,
            params=params,
            headers=headers,
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error: HTTP problem when calling Wikipedia API: {e}")
        return None

    data = response.json()

    query_part = data.get("query")
    if not query_part:
        print("Error: no result found.")
        return None

    pages = query_part.get("pages")
    if not pages:
        print("Error: no page found.")
        return None

    # `pages` est un dict {pageid: {...}}
    # avec generator=search, chaque page a normalement un champ `index`
    pages_list = sorted(pages.values(), key=lambda p: p.get("index", 0))
    page = pages_list[0]

    if "missing" in page:
        print("Error: the page does not exist.")
        return None

    extract = page.get("extract")
    if not extract or not extract.strip():
        print("Error: page has no extract.")
        return None

    return extract


def make_filename(query: str) -> str:
    """
    Transforme la requête en nom de fichier sans espaces,
    suffixé par .wiki
    """
    base = query.replace(" ", "_")
    return f"{base}.wiki"


def main() -> None:
    # On doit avoir exactement 1 argument (hors nom du script)
    if len(sys.argv) != 2:
        print("Usage: python3 request_wikipedia.py <QUERY>")
        return

    query = sys.argv[1]

    extract = get_wikipedia_text(query)
    if extract is None:
        # Un message d'erreur a déjà été affiché.
        # AUCUN fichier ne doit être créé dans ce cas.
        return

    cleaned = dewiki.from_string(extract)
    filename = make_filename(query)

    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(cleaned)
    except Exception:
        print("Error: unable to write output file.")


if __name__ == "__main__":
    main()

#python3 request_wikipedia.py "papaoutai" 

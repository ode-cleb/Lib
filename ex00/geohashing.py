#!/usr/bin/env python3

import sys
import antigravity


def main():
    # On attend 3 paramètres :
    #   latitude  (float)
    #   longitude (float)
    #   datedow   (ex: "2005-05-26-10458.68")
    if len(sys.argv) != 4:
        print("Error: usage: geohashing.py <latitude> <longitude> <YYYY-MM-DD-DOWJONES>")
        return

    try:
        lat = float(sys.argv[1])
        lon = float(sys.argv[2])
    except ValueError:
        print("Error: latitude and longitude must be valid numbers.")
        return

    datedow_str = sys.argv[3]
    datedow = datedow_str.encode("utf-8")

    try:
        # Cette fonction calcule le geohash et l'AFFICHE sur la sortie standard.
        antigravity.geohash(lat, lon, datedow)
    except Exception:
        print("Error: unable to compute geohash with given parameters.")
        return


if __name__ == "__main__":
    main()


#geohashing.py 37.421542 -122.085589 2005-05-26-10458.68
from Python.learner import BayesianLearner
from Python.bayes_network import BayesianNetwork
from Python.recommender import Recommender
from Python.validation import CrossValidator

from interfacciaKB import query_kb
from interfacciaRecommend import Recommend
from interfacciaPL import PrologInterface

import os
import csv

def visualizzaFilm(prolog):

    print("\nFILM PRESENTI NELLA KB:\n")

    films = prolog.get_films()

    for i, film in enumerate(films, 1):
        nome = film.replace("_", " ").title()

        print(f"{i}. {nome}")

def main():

    # =========================
    # INIZIALIZZAZIONE PROLOG
    # =========================
    prolog = PrologInterface()

    while True:

        print("\n=== SISTEMA DI RACCOMANDAZIONE FILM ===")
        print("1 - Interroga KB")
        print("2 - Consiglia film")
        print("3 - Lista Film Presenti")

        print("\n0 - Esci")

        scelta = input("Scelta: ")

        if scelta == "1":
            query_kb(prolog)

        elif scelta == "2":
            Recommend.avvia_raccomandazione(prolog)

        elif scelta == "3":
            visualizzaFilm(prolog)

        elif scelta == "0":
            break

        else:
            print("Scelta non valida.")


if __name__ == "__main__":
    main()
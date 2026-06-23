import csv
import os
from Python.dataset import Example


def carica_feedback(filename):
    """
    Carica il feedback utente dal file CSV
    e lo converte in esempi per il training
    """

    nuovi = []

    try:
        with open(filename) as f:

            reader = csv.reader(f)

            next(reader, None)  # salta header

            for row in reader:

                # evita righe corrotte
                if len(row) != 8:
                    continue

                try:
                    film, genere, attore, regista, lungo, nuovo, oscar, piace = row

                    example = Example(
                        film,
                        genere,
                        attore,
                        regista,
                        int(lungo),
                        int(nuovo),
                        int(oscar),
                        int(piace)
                    )

                    nuovi.append(example)

                except ValueError:
                    # salta righe sporche
                    continue

    except FileNotFoundError:
        print(f"File feedback non trovato: {filename}")

    return nuovi
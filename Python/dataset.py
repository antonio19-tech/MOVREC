import csv
import math
import random

from Python.genera_fatti import film_data, generi, registi, attori


class Example:
    """
    Esempio supervisionato:
    e = (x, y)
    """

    def __init__(self, film, genere, attore, regista, lungo, nuovo, oscar, piace):
        self.film = film
        self.genere = genere
        self.attore = attore
        self.regista = regista
        self.lungo = lungo
        self.nuovo = nuovo
        self.oscar = oscar
        self.piace = piace


# =========================
# UTIL: FILTRO INPUT
# =========================
def filtra_input(input_list, validi):
    return set(x.strip() for x in input_list if x.strip() in validi)


def scegli_da_lista(lista, minimo=0, massimo=None):
    """
    Permette di scegliere elementi tramite ID numerico
    """
    for i, elemento in enumerate(lista, 1):
        print(f"{i} - {elemento}")

    scelta = input("\nInserisci ID separati da virgola: ").split(",")

    selezionati = set()

    for s in scelta:
        s = s.strip()
        if not s.isdigit():
            continue

        idx = int(s) - 1

        if 0 <= idx < len(lista):
            selezionati.add(lista[idx])

    # controllo quantità
    if minimo and len(selezionati) < minimo:
        print(f"Seleziona almeno {minimo} elementi.")
        return scegli_da_lista(lista, minimo, massimo)

    if massimo and len(selezionati) > massimo:
        print(f"Seleziona al massimo {massimo} elementi.")
        return scegli_da_lista(lista, minimo, massimo)

    return selezionati


def chiedi_preferenze():
    print("\n--- QUESTIONARIO UTENTE ---")

    # GENERI
    print("\nSeleziona 1-2 generi preferiti:")
    generi_pref = scegli_da_lista(generi, minimo=1, massimo=2)

    # REGISTI
    print("\nSeleziona registi preferiti (opzionale):")
    registi_pref = scegli_da_lista(registi)

    # ATTORI
    print("\nSeleziona 2-4 attori preferiti:")
    attori_pref = scegli_da_lista(attori, minimo=2, massimo=4)

    # PREFERENZE GENERALI
    print("\n--- Preferenze generali ---")

    preferisce_lunghi = input("Ti piacciono film lunghi? (1=si, 0=no): ") == "1"
    preferisce_nuovi = input("Preferisci film recenti? (1=si, 0=no): ") == "1"
    preferisce_oscar = input("Ti piacciono film premiati (Oscar)? (1=si, 0=no): ") == "1"

    return {
        "generi_preferiti": generi_pref,
        "registi_preferiti": registi_pref,
        "attori_preferiti": attori_pref,
        "preferisce_lunghi": preferisce_lunghi,
        "preferisce_nuovi": preferisce_nuovi,
        "preferisce_oscar": preferisce_oscar
    }


# =========================
# MODELLO DI GRADIMENTO
# =========================
def probabilita_gradimento(dati_film, attore_osservato, profilo):
    score = 0.0

    if dati_film["genere"] in profilo["generi_preferiti"]:
        score += 1.5
    else:
        score -= 1.5

    if dati_film["regista"] in profilo["registi_preferiti"]:
        score += 0.8
    else:
        score += 0.4

    if attore_osservato in profilo["attori_preferiti"]:
        score += 0.8

    altri_attori_preferiti = sum(
        1
        for attore in dati_film["attori"]
        if attore in profilo["attori_preferiti"]
        and attore != attore_osservato
    )

    score += min(altri_attori_preferiti, 2) * 0.25

    if dati_film["lungo"] == profilo["preferisce_lunghi"]:
        score += 0.3
    else:
        score -= 0.3

    if dati_film["nuovo"] == profilo["preferisce_nuovi"]:
        score += 0.3
    else:
        score -= 0.3

    if dati_film["oscar"] == profilo["preferisce_oscar"]:
        score += 0.4
    else:
        score -= 0.2

    score += random.gauss(0, 0.5)

    return 1 / (1 + math.exp(-score))

def genera_profilo_random():
    return {
        "generi_preferiti": set(random.sample(generi, k=random.randint(1, 2))),
        "registi_preferiti": set(random.sample(registi, k=random.randint(0, 2))),
        "attori_preferiti": set(random.sample(attori, k=random.randint(2, 4))),
        "preferisce_lunghi": random.choice([True, False]),
        "preferisce_nuovi": random.choice([True, False]),
        "preferisce_oscar": random.choice([True, False])
    }

# =========================
# GENERAZIONE DATASET
# =========================
def genera_dataset_csv(filename, n=10000):

    profilo_reale = chiedi_preferenze()

    with open(filename, "w", newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            "film", "genere", "attore", "regista",
            "lungo", "nuovo", "oscar", "piace"
        ])

        films = list(film_data.items())

        for _ in range(n):

            if random.random() < 0.5:
                profilo = profilo_reale
            else:
                profilo = genera_profilo_random()

            film, dati = random.choice(films)

            # sicurezza attori
            if not dati["attori"]:
                continue

            genere = dati["genere"]
            regista = dati["regista"]
            attore = random.choice(dati["attori"])

            lungo = 1 if dati["lungo"] else 0
            nuovo = 1 if dati["nuovo"] else 0
            oscar = 1 if dati["oscar"] else 0

            prob = probabilita_gradimento(dati, attore, profilo)

            piace = 1 if random.random() < prob else 0

            # rumore realistico
            if random.random() < 0.05:
                piace = 1 - piace

            writer.writerow([
                film,
                genere,
                attore,
                regista,
                lungo,
                nuovo,
                oscar,
                piace
            ])

    print(f"Dataset generato: {filename} ({n} esempi)")

    return profilo_reale


# =========================
# CARICAMENTO DATASET
# =========================
def carica_dataset(filename):

    dataset = []

    try:
        with open(filename) as f:

            reader = csv.reader(f)
            next(reader, None)

            for row in reader:

                if len(row) != 8:
                    continue

                film, genere, attore, regista, lungo, nuovo, oscar, piace = row

                try:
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

                    dataset.append(example)

                except ValueError:
                    continue

    except FileNotFoundError:
        print(f"Errore: file '{filename}' non trovato")

    return dataset
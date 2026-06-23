import csv
import os

from Python.dataset import carica_dataset, chiedi_preferenze, genera_dataset_csv
from Python.validation import CrossValidator
from Python.feedback import carica_feedback
from Python.learner import BayesianLearner
from Python.bayes_network import BayesianNetwork
from Python.recommender import Recommender

RETRAIN_THRESHOLD = 2


class Recommend:

    def __init__(self, prolog, recommender, feedback_path, dataset_path, profilo):

        self.prolog = prolog
        self.recommender = recommender

        self.feedback_path = feedback_path
        self.dataset_path = dataset_path
        self.profilo = profilo

        # =========================
        # PREFERENZE
        # =========================
        self.preferenze = {
            "genere": {},
            "attore": {},
            "regista": {},
            "lungo": {},
            "nuovo": {},
            "oscar": {}
        }

        # =========================
        # INIZIALIZZA DA PROFILO
        # =========================
        for g in profilo["generi_preferiti"]:
            self.preferenze["genere"][g] = 1

        for r in profilo["registi_preferiti"]:
            self.preferenze["regista"][r] = 1

        for a in profilo["attori_preferiti"]:
            self.preferenze["attore"][a] = 1

        if profilo["preferisce_lunghi"]:
            self.preferenze["lungo"][True] = 1

        if profilo["preferisce_nuovi"]:
            self.preferenze["nuovo"][True] = 1

        if profilo["preferisce_oscar"]:
            self.preferenze["oscar"][True] = 1

        # =========================
        # SYNC PROLOG
        # =========================
        self.prolog.query("resetPreferenze")

        def safe_assert(query_check, query_insert):
            if not list(self.prolog.query(query_check)):
                self.prolog.query(query_insert)

        for g in profilo["generi_preferiti"]:
            safe_assert(f"known(genere,{g})", f"assertz(known(genere,{g}))")

        for r in profilo["registi_preferiti"]:
            safe_assert(f"known(regista,{r})", f"assertz(known(regista,{r}))")

        for a in profilo["attori_preferiti"]:
            safe_assert(f"known(attore,{a})", f"assertz(known(attore,{a}))")

        if profilo["preferisce_lunghi"]:
            safe_assert("known(lungo,true)", "assertz(known(lungo,true))")

        if profilo["preferisce_nuovi"]:
            safe_assert("known(nuovo,true)", "assertz(known(nuovo,true))")

        if profilo["preferisce_oscar"]:
            safe_assert("known(oscar,true)", "assertz(known(oscar,true))")

    # =========================
    # RANKING
    # =========================
    def calcola_ranking(self, films):

        ranking = []

        for film in films:

            f = self.prolog.get_film_features(film)

            genere = f["genere"]
            regista = f["regista"]
            attori = f["attori"]

            lungo = int(f["lungo"])
            nuovo = int(f["nuovo"])
            oscar = int(f["oscar"])

            # Ranking basato sulla probabilità stimata dal modello:
            # P(piace = 1 | genere, attore, regista, lungo, nuovo, oscar)
            # con peso maggiore assegnato al genere.
            if attori:
                score = sum(
                    self.recommender.score(
                        film,
                        {
                            "genere": genere,
                            "attore": attore,
                            "regista": regista,
                            "lungo": lungo,
                            "nuovo": nuovo,
                            "oscar": oscar
                        }
                    )
                    for attore in attori
                ) / len(attori)
            else:
                score = self.recommender.score(
                    film,
                    {
                        "genere": genere,
                        "attore": None,
                        "regista": regista,
                        "lungo": lungo,
                        "nuovo": nuovo,
                        "oscar": oscar
                    }
                )

            ranking.append((film, score))

        ranking.sort(key=lambda x: x[1], reverse=True)

        return ranking

    # =========================
    # RUN
    # =========================
    def run(self):

        print("\n=== CONSIGLIO FILM ===\n")

        films = [
            f for f in self.prolog.get_films()
            if list(self.prolog.query(f"ha_spiegazione({f})"))
        ]

        ranking = self.calcola_ranking(films)

        if not ranking:
            print("\nNessun film disponibile.")
            return self.recommender

        top = ranking[:5]

        print("\nTop film consigliati:\n")

        for i, (film, score) in enumerate(top, 1):
            nome = film.replace("_", " ").title()
            print(f"{i}. {nome} → {score * 100:.1f}%")

        # =========================
        # SPIEGAZIONE
        # =========================
        while True:

            scelta = input(f"\nVuoi una spiegazione? (1-{len(top)} / no): ")

            if scelta.lower() == "no":
                break

            if not scelta.isdigit():
                print("Inserisci un numero valido.")
                continue

            idx = int(scelta) - 1

            if 0 <= idx < len(top):
                self.prolog.query(f"spiegaFilm({top[idx][0]})")
            else:
                print("Numero non valido.")

        # =========================
        # FEEDBACK
        # =========================
        scelta = input(f"\nQuale film preferisci? (1-{len(top)} / no): ")

        if scelta.lower() != "no" and scelta.isdigit():

            idx = int(scelta) - 1

            if 0 <= idx < len(top):

                file_exists = os.path.exists(self.feedback_path)

                with open(self.feedback_path, "a", newline="") as f:

                    writer = csv.writer(f)

                    if not file_exists:
                        writer.writerow([
                            "film", "genere", "attore", "regista",
                            "lungo", "nuovo", "oscar", "piace"
                        ])

                    for i, (film, _) in enumerate(top):

                        features = self.prolog.get_film_features(film)

                        # film scelto = positivo
                        # film non scelti = negativi
                        label = 1 if i == idx else 0

                        for attore in features["attori"]:
                            writer.writerow([
                                film,
                                features["genere"],
                                attore,
                                features["regista"],
                                int(features["lungo"]),
                                int(features["nuovo"]),
                                int(features["oscar"]),
                                label
                            ])

                print("Feedback salvato.")

                # =========================
                # RETRAIN
                # =========================

                feedback = carica_feedback(self.feedback_path)

                # conta film unici
                film_unici = set(e.film for e in feedback)

                if len(film_unici) > 0 and len(film_unici) % RETRAIN_THRESHOLD == 0:
                    print("\nAggiornamento modello...")

                    dataset = carica_dataset(self.dataset_path)

                    dataset_esteso = dataset + feedback

                    learner = BayesianLearner()
                    learner.fit(dataset_esteso)

                    network = BayesianNetwork(learner)
                    self.recommender = Recommender(network)

        return self.recommender

    def avvia_raccomandazione(prolog):

        dataset_path = "dataset.csv"
        feedback_path = "feedback.csv"

        # =========================
        # GENERA DATASET (questionario)
        # =========================
        if not os.path.exists(dataset_path):
            print("Creazione dataset iniziale...")
            profilo = genera_dataset_csv(dataset_path)
        else:
            print("Dataset già esistente.")

            # questionario
            profilo = chiedi_preferenze()

        # =========================
        # CARICA DATASET
        # =========================
        dataset = carica_dataset(dataset_path)

        cv = CrossValidator(dataset, k=5)
        cv.run()

        if not dataset:
            print("Dataset vuoto.")
            return

        # =========================
        # TRAIN MODELLO
        # =========================
        learner = BayesianLearner()
        learner.fit(dataset)
        learner.stampa_modello()

        network = BayesianNetwork(learner)
        recommender = Recommender(network)

        # =========================
        # AVVIO SISTEMA
        # =========================
        sistema = Recommend(prolog, recommender, feedback_path, dataset_path, profilo)
        sistema.run()

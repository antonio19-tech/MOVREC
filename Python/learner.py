from collections import defaultdict


class BayesianLearner:

    def __init__(self):
        self.reset()

    # =========================
    # RESET MODELLO
    # =========================

    def reset(self):

        # conteggi per classe
        self.class_counts = defaultdict(int)

        # conteggi feature condizionate
        self.genere_counts = defaultdict(lambda: defaultdict(int))
        self.attore_counts = defaultdict(lambda: defaultdict(int))
        self.regista_counts = defaultdict(lambda: defaultdict(int))
        self.lungo_counts = defaultdict(lambda: defaultdict(int))
        self.nuovo_counts = defaultdict(lambda: defaultdict(int))
        self.oscar_counts = defaultdict(lambda: defaultdict(int))

        # domini (per smoothing)
        self.genere_values = set()
        self.attore_values = set()
        self.regista_values = set()

        self.total_examples = 0

    # =========================
    # TRAINING
    # =========================

    def fit(self, dataset):
        """
        Addestra il modello Naive Bayes
        """
        self.reset()

        for e in dataset:

            self.total_examples += 1
            y = e.piace

            # classi
            self.class_counts[y] += 1

            # feature
            self.genere_counts[y][e.genere] += 1
            self.attore_counts[y][e.attore] += 1
            self.regista_counts[y][e.regista] += 1
            self.lungo_counts[y][e.lungo] += 1
            self.nuovo_counts[y][e.nuovo] += 1
            self.oscar_counts[y][e.oscar] += 1

            # domini
            self.genere_values.add(e.genere)
            self.attore_values.add(e.attore)
            self.regista_values.add(e.regista)

        # dimensioni domini (Laplace smoothing)
        self.genere_size = max(len(self.genere_values), 1)
        self.attore_size = max(len(self.attore_values), 1)
        self.regista_size = max(len(self.regista_values), 1)

        self.lungo_size = 2
        self.nuovo_size = 2
        self.oscar_size = 2

    # =========================
    # PROBABILITÀ CLASSE
    # =========================

    def prob_class(self, y):
        """
        P(piace = y)
        """

        num_classes = 2
        return (self.class_counts.get(y, 0) + 1) / (self.total_examples + num_classes)

    # =========================
    # PROBABILITÀ FEATURE
    # =========================

    def prob_feature(self, counts, value, domain_size):
        """
        P(feature = value | classe)
        con Laplace smoothing
        """

        total = sum(counts.values())

        return (counts.get(value, 0) + 0.5) / (total + domain_size)

    def stampa_modello(self):

        print("\n=== MODELLO APPRESO (Naive Bayes) ===\n")

        print("P(piace=1):", round(self.prob_class(1), 3))
        print("P(piace=0):", round(self.prob_class(0), 3))

        print("\n--- GENERE ---")
        for g in self.genere_values:
            p1 = self.prob_feature(self.genere_counts[1], g, self.genere_size)
            p0 = self.prob_feature(self.genere_counts[0], g, self.genere_size)
            print(f"{g}: P(g|1)={p1:.3f}, P(g|0)={p0:.3f}")

        print("\n--- REGISTA ---")
        for r in self.regista_values:
            p1 = self.prob_feature(self.regista_counts[1], r, self.regista_size)
            p0 = self.prob_feature(self.regista_counts[0], r, self.regista_size)
            print(f"{r}: P(r|1)={p1:.3f}, P(r|0)={p0:.3f}")

        print("\n--- ATTORE ---")
        for a in list(self.attore_values)[:10]:  # limita output
            p1 = self.prob_feature(self.attore_counts[1], a, self.attore_size)
            p0 = self.prob_feature(self.attore_counts[0], a, self.attore_size)
            print(f"{a}: P(a|1)={p1:.3f}, P(a|0)={p0:.3f}")

        print("\n--- FEATURE BINARIE ---")
        for val in [0, 1]:
            print(f"lungo={val}:",
                  self.prob_feature(self.lungo_counts[1], val, self.lungo_size),
                  self.prob_feature(self.lungo_counts[0], val, self.lungo_size))

            print(f"nuovo={val}:",
                  self.prob_feature(self.nuovo_counts[1], val, self.nuovo_size),
                  self.prob_feature(self.nuovo_counts[0], val, self.nuovo_size))

            print(f"oscar={val}:",
                  self.prob_feature(self.oscar_counts[1], val, self.oscar_size),
                  self.prob_feature(self.oscar_counts[0], val, self.oscar_size))
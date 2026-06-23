import random
from Python.learner import BayesianLearner
from Python.bayes_network import BayesianNetwork
from Python.recommender import Recommender


class CrossValidator:

    def __init__(self, dataset, k=5):
        self.dataset = dataset
        self.k = k

    # =========================
    # SPLIT DATASET
    # =========================
    def _create_folds(self):

        dataset = self.dataset.copy()
        random.shuffle(dataset)

        fold_size = len(dataset) // self.k
        folds = []

        for i in range(self.k):
            start = i * fold_size
            end = start + fold_size
            folds.append(dataset[start:end])

        return folds

    # =========================
    # TRAIN + TEST
    # =========================
    def _evaluate_fold(self, train_set, test_set):

        learner = BayesianLearner()
        learner.fit(train_set)

        network = BayesianNetwork(learner)
        recommender = Recommender(network)

        correct = 0

        for e in test_set:

            prob = recommender.score(
                e.film,
                {
                    "genere": e.genere,
                    "attore": e.attore,
                    "regista": e.regista,
                    "lungo": e.lungo,
                    "nuovo": e.nuovo,
                    "oscar": e.oscar
                }
            )

            pred = 1 if prob > 0.35 else 0

            if pred == e.piace:
                correct += 1

        return correct / len(test_set) if test_set else 0

    # =========================
    # CROSS VALIDATION
    # =========================
    def run(self):

        folds = self._create_folds()
        accuracies = []

        for i in range(self.k):

            test_set = folds[i]
            train_set = []

            for j in range(self.k):
                if j != i:
                    train_set.extend(folds[j])

            acc = self._evaluate_fold(train_set, test_set)

            print(f"Fold {i+1}: {acc:.3f}")
            accuracies.append(acc)

        mean_acc = sum(accuracies) / len(accuracies)

        print(f"\nAccuratezza media: {mean_acc:.3f}")

        return mean_acc
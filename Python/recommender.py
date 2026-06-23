class Recommender:

    def __init__(self, network):
        self.network = network

    def score(self, film, features):

        return self.network.predict_probability(
            features["genere"],
            features["attore"],
            features["regista"],
            features["lungo"],
            features["nuovo"],
            features["oscar"]
        )
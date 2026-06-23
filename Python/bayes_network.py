import math


class BayesianNetwork:

    def __init__(self, learner):

        # controllo sicurezza
        if learner.total_examples == 0:
            raise ValueError("Il learner non è stato addestrato (dataset vuoto).")

        self.learner = learner
        self.genere_weight = 0.8

    # =========================
    # SAFE LOG
    # =========================
    def safe_log(self, x):
        """
        Evita log(0)
        """
        return math.log(max(x, 1e-10))

    # =========================
    # PROBABILITÀ
    # =========================
    def predict_probability(self, genere, attore, regista, lungo, nuovo, oscar):
        """
        Restituisce P(piace = 1 | features)
        """

        learner = self.learner

        log_p1 = self.safe_log(learner.prob_class(1))
        log_p0 = self.safe_log(learner.prob_class(0))

        # =========================
        # GENERE
        # =========================
        if genere is not None:
            log_p1 += self.genere_weight * self.safe_log(
                learner.prob_feature(learner.genere_counts[1], genere, learner.genere_size)
            )
            log_p0 += self.genere_weight * self.safe_log(
                learner.prob_feature(learner.genere_counts[0], genere, learner.genere_size)
            )

        # =========================
        # ATTORE
        # =========================
        if attore is not None:
            log_p1 += self.safe_log(
                learner.prob_feature(learner.attore_counts[1], attore, learner.attore_size)
            )
            log_p0 += self.safe_log(
                learner.prob_feature(learner.attore_counts[0], attore, learner.attore_size)
            )

        # =========================
        # REGISTA
        # =========================
        if regista is not None:
            log_p1 += self.safe_log(
                learner.prob_feature(learner.regista_counts[1], regista, learner.regista_size)
            )
            log_p0 += self.safe_log(
                learner.prob_feature(learner.regista_counts[0], regista, learner.regista_size)
            )

        # =========================
        # LUNGO
        # =========================
        if lungo is not None:
            log_p1 += self.safe_log(
                learner.prob_feature(learner.lungo_counts[1], lungo, learner.lungo_size)
            )
            log_p0 += self.safe_log(
                learner.prob_feature(learner.lungo_counts[0], lungo, learner.lungo_size)
            )

        # =========================
        # NUOVO
        # =========================
        if nuovo is not None:
            log_p1 += self.safe_log(
                learner.prob_feature(learner.nuovo_counts[1], nuovo, learner.nuovo_size)
            )
            log_p0 += self.safe_log(
                learner.prob_feature(learner.nuovo_counts[0], nuovo, learner.nuovo_size)
            )

        # =========================
        # OSCAR
        # =========================
        if oscar is not None:
            log_p1 += self.safe_log(
                learner.prob_feature(learner.oscar_counts[1], oscar, learner.oscar_size)
            )
            log_p0 += self.safe_log(
                learner.prob_feature(learner.oscar_counts[0], oscar, learner.oscar_size)
            )

        # =========================
        # LOG-SUM-EXP trick
        # =========================
        max_log = max(log_p1, log_p0)

        p1 = math.exp(log_p1 - max_log)
        p0 = math.exp(log_p0 - max_log)

        return p1 / (p1 + p0)

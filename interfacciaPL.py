import os
from pyswip import Prolog


class PrologInterface:

    def __init__(self):

        self.prolog = Prolog()

        # path KB
        base_dir = os.path.dirname(os.path.abspath(__file__))
        prolog_file = os.path.join(base_dir, "Prolog", "main.pl")

        # carica KB
        self.prolog.consult(prolog_file)

    # =========================
    # OTTIENE TUTTI I FILM
    # =========================

    def get_films(self):

        results = list(self.prolog.query("prop(F,type,film)"))

        # conversione sicura in stringa
        films = [str(r["F"]) for r in results]

        return films

    # =========================
    # FEATURE DI UN FILM
    # =========================

    def get_film_features(self, film):

        # GENERE
        genere_q = list(self.prolog.query(f"prop('{film}',genereFilm,G)"))
        genere = str(genere_q[0]["G"]) if genere_q else None

        # REGISTA
        regista_q = list(self.prolog.query(f"prop('{film}',diretto,R)"))
        regista = str(regista_q[0]["R"]) if regista_q else None

        # ATTORI
        attori_q = list(self.prolog.query(f"prop(A,recitare,'{film}')"))
        attori = [str(a["A"]) for a in attori_q]

        # BOOLEANI
        lungo = bool(list(self.prolog.query(f"prop('{film}', lungo,_)")))
        nuovo = bool(list(self.prolog.query(f"prop('{film}', nuovo,_)")))
        oscar = bool(list(self.prolog.query(f"prop('{film}', vinto,_)")))

        return {
            "genere": genere,
            "regista": regista,
            "attori": attori,
            "lungo": lungo,
            "nuovo": nuovo,
            "oscar": oscar
        }

    # =========================
    # QUERY GENERICA
    # =========================

    def query(self, q):
        return list(self.prolog.query(q))
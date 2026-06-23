import os

# =========================
# GENERI
# =========================
generi = ["drammatico", "fantascienza", "azione", "biografico", "gangster"]

# =========================
# REGISTI
# =========================
registi = [
    "james_cameron",
    "christopher_nolan",
    "ridley_scott",
    "francis_ford_coppola",
    "orson_welles",
    "frank_darabont",
    "quentin_tarantino"
]

# =========================
# ATTORI
# =========================
attori = [
    "leonardo_dicaprio", "kate_winslet", "christian_bale",
    "russell_crowe", "al_pacino", "matthew_mcconaughey",
    "cillian_murphy", "robert_de_niro", "sam_worthington",
    "orson_welles", "tim_robbins", "morgan_freeman",
    "heath_ledger", "john_travolta", "samuel_l_jackson",
    "zoe_saldana", "joseph_gordon_levitt", "anne_hathaway",
    "joaquin_phoenix", "marlon_brando"
]

# =========================
# FILM
# =========================
film_data = {
    "titanic": {
        "regista": "james_cameron",
        "genere": "drammatico",
        "attori": ["leonardo_dicaprio", "kate_winslet"],
        "oscar": True,
        "lungo": True,
        "nuovo": False
    },
    "inception": {
        "regista": "christopher_nolan",
        "genere": "fantascienza",
        "attori": ["leonardo_dicaprio", "cillian_murphy", "joseph_gordon_levitt"],
        "oscar": True,
        "lungo": True,
        "nuovo": False
    },
    "interstellar": {
        "regista": "christopher_nolan",
        "genere": "fantascienza",
        "attori": ["matthew_mcconaughey", "anne_hathaway"],
        "oscar": True,
        "lungo": True,
        "nuovo": False
    },
    "gladiator": {
        "regista": "ridley_scott",
        "genere": "azione",
        "attori": ["russell_crowe", "joaquin_phoenix"],
        "oscar": True,
        "lungo": True,
        "nuovo": False
    },
    "avatar": {
        "regista": "james_cameron",
        "genere": "fantascienza",
        "attori": ["sam_worthington", "zoe_saldana"],
        "oscar": True,
        "lungo": True,
        "nuovo": False
    },
    "oppenheimer": {
        "regista": "christopher_nolan",
        "genere": "biografico",
        "attori": ["cillian_murphy"],
        "oscar": True,
        "lungo": True,
        "nuovo": True
    },
    "il_padrino": {
        "regista": "francis_ford_coppola",
        "genere": "gangster",
        "attori": ["al_pacino", "robert_de_niro", "marlon_brando"],
        "oscar": True,
        "lungo": True,
        "nuovo": False
    },
    "quarto_potere": {
        "regista": "orson_welles",
        "genere": "drammatico",
        "attori": ["orson_welles"],
        "oscar": False,
        "lungo": False,
        "nuovo": False
    },
    "le_ali_della_liberta": {
        "regista": "frank_darabont",
        "genere": "drammatico",
        "attori": ["tim_robbins", "morgan_freeman"],
        "oscar": False,
        "lungo": True,
        "nuovo": False
    },
    "il_cavaliere_oscuro": {
        "regista": "christopher_nolan",
        "genere": "azione",
        "attori": ["christian_bale", "heath_ledger"],
        "oscar": False,
        "lungo": True,
        "nuovo": False
    },
    "pulp_fiction": {
        "regista": "quentin_tarantino",
        "genere": "gangster",
        "attori": ["john_travolta", "samuel_l_jackson"],
        "oscar": False,
        "lungo": True,
        "nuovo": False
    }
}


# =========================
# GENERAZIONE ABOX
# =========================

def genera_aboxFatti():
    """
    Genera automaticamente ABox.pl coerente con la TBox
    """

    base_dir = os.path.dirname(os.path.dirname(__file__))
    path = os.path.join(base_dir, "Prolog")

    os.makedirs(path, exist_ok=True)

    file_path = os.path.join(path, "ABox.pl")

    with open(file_path, "w") as f:

        f.write(":- multifile prop/3.\n\n")

        for film, dati in film_data.items():

            # =========================
            # BASE
            # =========================
            f.write(f"prop({film}, type, film).\n")
            f.write(f"prop({film}, diretto, {dati['regista']}).\n")
            f.write(f"prop({film}, genereFilm, {dati['genere']}).\n")

            # =========================
            # ATTORI
            # =========================
            for attore in dati["attori"]:
                f.write(f"prop({attore}, recitare, {film}).\n")

            # =========================
            # OSCAR (relazione, NON boolean)
            # =========================
            if dati["oscar"]:
                oscar = f"oscar_{film}"
                f.write(f"prop({oscar}, type, oscar).\n")
                f.write(f"prop({film}, vinto, {oscar}).\n")

                # boolean coerente con TBox
                f.write(f"prop({film}, premiatoOscar, true).\n")

            # =========================
            # BOOLEANI (FIX IMPORTANTISSIMO)
            # =========================
            if dati["lungo"]:
                f.write(f"prop({film}, lungo, true).\n")

            if dati["nuovo"]:
                f.write(f"prop({film}, nuovo, true).\n")

            f.write("\n")

    print("ABox.pl generato correttamente.")


if __name__ == "__main__":
    genera_aboxFatti()
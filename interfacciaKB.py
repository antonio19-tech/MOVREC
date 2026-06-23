def stampaQueryPossibili():

    print("\n----- QUERY DISPONIBILI -----\n")

    print("attoreFilm(F,A)                              filmRegista(R,F)                filmDelloStessoGenere(F1,F2)            filmStessoRegista(F1,F2)                filmStessoAttore(F1,F2)")
    print("attoriCheHannoLavoratoInsieme(A1,A2)         attoreConRegista(A,R)           filmConOscar(F)                         filmSenzaOscar(F)                       registaConOscar(R)")
    print("registaSenzaOscar(R)                         filmSimile(F1,F2)               collaborazioneIndiretta(A1,A2)          attorePreferitoRegista(R,A)             filmStessoStile(F1,F2)")
    print("registaImportante(R)                         attorePremiato(A)               filmCollegati(F1,F2)                    typeOf(X,C)                             prop(X,type,C)")
    print("prop(F,diretto,R)                            prop(A,recitare,F)              prop(F,genereFilm,G)                    prop(F,vinto,O)")

    print("\nEsempi:")
    print("attoreFilm(F,leonardo_dicaprio)")
    print("filmRegista(christopher_nolan,F)")
    print("filmSimile(inception,X)")
    print("attoriCheHannoLavoratoInsieme(X,al_pacino)")
    print("prop(F,genereFilm,drammatico)\n")


def query_kb(prolog):

    print("\n=== QUERY KNOWLEDGE BASE ===")
    print("Interroga la KB scrivendo una Query Prolog tra quelle proposte:\n")
    stampaQueryPossibili()
    print("Digita 'exit' per tornare al menu principale.\n")


    while True:

        q = input("?- ").strip()

        if q.lower() == "exit":
            break

        q = q.replace(".", "")

        try:

            query = prolog.prolog.query(q)

            trovato = False

            for res in query:

                trovato = True

                if res:
                    print(res)
                else:
                    print("true")

                scelta = input("';' per altra soluzione, '.' per fermarsi: ").strip()

                if scelta != ";":
                    break

            query.close()

            if not trovato:
                print("false")

        except Exception as e:
            print("Errore nella query:", e)
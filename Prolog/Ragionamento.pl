% =========================
% RELAZIONI BASE
% =========================

attoreFilm(Film,Attore) :-
    prop(Attore,recitare,Film).

filmRegista(Regista,Film) :-
    prop(Film,diretto,Regista).


% =========================
% RELAZIONI TRA FILM
% =========================

filmDelloStessoGenere(F1,F2) :-
    prop(F1,genereFilm,G),
    prop(F2,genereFilm,G),
    F1 @< F2.

filmStessoRegista(F1,F2) :-
    prop(F1,diretto,R),
    prop(F2,diretto,R),
    F1 @< F2.

filmStessoAttore(F1,F2) :-
    prop(A,recitare,F1),
    prop(A,recitare,F2),
    F1 @< F2.


% =========================
% COLLABORAZIONI
% =========================

attoriCheHannoLavoratoInsieme(A1,A2) :-
    prop(A1,recitare,F),
    prop(A2,recitare,F),
    A1 @< A2.

attoreConRegista(A,R) :-
    prop(A,recitare,F),
    prop(F,diretto,R).


% =========================
% OSCAR
% =========================

filmConOscar(F) :-
    prop(F,type,film),
    prop(F,vinto,_).

filmSenzaOscar(F) :-
    prop(F,type,film),
    \+ prop(F,vinto,_).

registaConOscar(R) :-
    prop(F,diretto,R),
    prop(F,vinto,_).

registaSenzaOscar(R) :-
    typeOf(R,regista),
    \+ registaConOscar(R).


% =========================
% FILM SIMILI
% =========================

filmSimile(F1,F2) :-
    filmDelloStessoGenere(F1,F2).

filmSimile(F1,F2) :-
    filmStessoRegista(F1,F2).

filmSimile(F1,F2) :-
    filmStessoAttore(F1,F2).


% =========================
% COLLABORAZIONI INDIRETTE
% =========================

collaborazioneIndiretta(A1,A2) :-
    attoriCheHannoLavoratoInsieme(A1,A3),
    attoriCheHannoLavoratoInsieme(A3,A2),
    A1 @< A2,
    A1 \= A3,
    A2 \= A3.


% =========================
% ATTORI DI UN REGISTA
% =========================

attorePreferitoRegista(Regista,Attore) :-
    attoreConRegista(Attore,Regista).


% =========================
% FILM STESSO STILE
% =========================

filmStessoStile(F1,F2) :-
    prop(F1,genereFilm,G),
    prop(F2,genereFilm,G),
    prop(F1,diretto,R),
    prop(F2,diretto,R),
    F1 @< F2.


% =========================
% REGISTI IMPORTANTI
% =========================

registaImportante(R) :-
    registaConOscar(R).


% =========================
% ATTORI PREMIATI
% =========================

attorePremiato(A) :-
    prop(A,recitare,F),
    filmConOscar(F).


% =========================
% FILM COLLEGATI (FIX DUPLICATI)
% =========================

filmCollegati(F1,F2) :-
    filmStessoAttore(F1,F2).

filmCollegati(F1,F2) :-
    filmStessoRegista(F1,F2).


% =========================
% FILM CON SPIEGAZIONE
% =========================

ha_spiegazione(Film) :-
    clause(spiegaFilm(Film), _).


% =========================
% CARATTERISTICHE FILM
% =========================

lungo(F) :-
    prop(F,lungo,_).

nuovo(F) :-
    prop(F,nuovo,_).

oscar(F) :-
    prop(F,vinto,_).


% =========================
% MEMORIA PREFERENZE
% =========================

:- dynamic known/2.

resetPreferenze :-
    retractall(known(_,_)).


% =========================
% SPIEGA RACCOMANDAZIONE
% =========================

spiegaFilm(Film) :-

    prop(Film,type,film),

    write('--- SPIEGAZIONE ---'), nl,
    write('Film consigliato: '), write(Film), nl, nl,

    % =========================
    % MOTIVAZIONE
    % =========================

    write('Motivazione:'), nl,

    spiega_preferenze(Film),

    nl,
    write('--- DETTAGLI ---'), nl,

    spiega_genere(Film),
    spiega_regista(Film),
    spiega_attori(Film),

    nl,
    write('--- CARATTERISTICHE ---'), nl,

    spiega_oscar(Film),
    spiega_lungo(Film),
    spiega_nuovo(Film),

    nl.


% =========================
% SPIEGA PREFERENZE
% =========================

spiega_preferenze(Film) :-

    % GENERE
    (prop(Film,genereFilm,G),
     known(genere,G)
        -> write('- Ti piace il genere '), write(G), nl
        ; true),

    % REGISTA
    (prop(Film,diretto,R),
     known(regista,R)
        -> write('- Ti piace il regista '), write(R), nl
        ; true),

    % ATTORI (FIX IMPORTANTE)
    (findall(A, (prop(A,recitare,Film), known(attore,A)), ListaAttori),
     ListaAttori \= []
        -> stampa_attori_preferiti(ListaAttori)
        ; true),

    % LUNGO
    (prop(Film,lungo,_),
     known(lungo,true)
        -> write('- Preferisci film lunghi'), nl
        ; true),

    % NUOVO
    (prop(Film,nuovo,_),
     known(nuovo,true)
        -> write('- Preferisci film recenti'), nl
        ; true),

    % OSCAR
    (prop(Film,vinto,_),
     known(oscar,true)
        -> write('- Preferisci film premiati con Oscar'), nl
        ; true).

stampa_attori_preferiti([]).
stampa_attori_preferiti([A|T]) :-
    write('- È presente un attore che ti piace: '), write(A), nl,
    stampa_attori_preferiti(T).


% =========================
% DETTAGLI FILM
% =========================

spiega_genere(Film) :-
    prop(Film,genereFilm,G),
    write('Genere: '), write(G), nl.

spiega_regista(Film) :-
    prop(Film,diretto,R),
    write('Regista: '), write(R), nl.

spiega_attori(Film) :-
    write('Attori:'), nl,
    forall(
        prop(A,recitare,Film),
        (write(' - '), write(A), nl)
    ).


% =========================
% CARATTERISTICHE FILM
% =========================

spiega_oscar(Film) :-
    prop(Film,vinto,_),
    write('- Oscar'), nl, !.
spiega_oscar(_) :-
    write('- No Oscar'), nl.

spiega_lungo(Film) :-
    prop(Film,lungo,_),
    write('- Lungo'), nl, !.
spiega_lungo(_) :-
    write('- Normale'), nl.

spiega_nuovo(Film) :-
    prop(Film,nuovo,_),
    write('- Nuovo'), nl, !.
spiega_nuovo(_) :-
    write('- Vecchio'), nl.

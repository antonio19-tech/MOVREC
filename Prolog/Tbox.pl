% =========================
% TBOX - Ontologia Cinema
% =========================

:- dynamic prop/3.
:- multifile prop/3.

% =========================
% CLASSI
% =========================

prop(film, type, class).
prop(persona, type, class).
prop(attore, type, class).
prop(regista, type, class).
prop(genere, type, class).
prop(oscar, type, class).
prop(boolean, type, class).

% =========================
% GERARCHIE
% =========================

prop(attore, subClassOf, persona).
prop(regista, subClassOf, persona).

% =========================
% PROPRIETA
% =========================

prop(recitare, type, property).
prop(diretto, type, property).
prop(genereFilm, type, property).
prop(vinto, type, property).

prop(lungo, type, property).
prop(nuovo, type, property).
prop(premiatoOscar, type, property).

% =========================
% DOMAIN / RANGE
% =========================

prop(recitare, domain, attore).
prop(recitare, range, film).

prop(diretto, domain, film).
prop(diretto, range, regista).

prop(genereFilm, domain, film).
prop(genereFilm, range, genere).

prop(vinto, domain, film).
prop(vinto, range, oscar).

% =========================
% PROPRIETA BOOLEANE
% =========================

prop(lungo, domain, film).
prop(lungo, range, boolean).

prop(nuovo, domain, film).
prop(nuovo, range, boolean).

prop(premiatoOscar, domain, film).
prop(premiatoOscar, range, boolean).

% =========================
% INFERENZA
% =========================

subClassOf(X,Y) :-
    prop(X,subClassOf,Y).

subClassOf(X,Y) :-
    prop(X,subClassOf,Z),
    subClassOf(Z,Y).

typeOf(X,C) :-
    setof(T, typeOf_raw(X,T), L),
    member(C,L).

typeOf_raw(X,C) :-
    directTypeOf(X,C).

typeOf_raw(X,C) :-
    directTypeOf(X,S),
    subClassOf(S,C).

directTypeOf(X,C) :-
    prop(X,type,C).

directTypeOf(X,C) :-
    prop(P,domain,C),
    prop(X,P,_).

directTypeOf(Y,C) :-
    prop(P,range,C),
    prop(_,P,Y).

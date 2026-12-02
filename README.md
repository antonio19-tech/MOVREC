# MOVREC: sistema di raccomandazione di film

Progetto di **Ingegneria della Conoscenza**. MOVREC consiglia film a un utente combinando due componenti:

- una **base di conoscenza in Prolog** (ontologia del cinema, con regole di ragionamento e spiegazioni);
- un **classificatore bayesiano in Python** che stima la probabilità che un film piaccia, e si aggiorna con il feedback dell'utente.

## Come funziona

1. L'utente compila un **questionario**: 1-2 generi, registi e 2-4 attori preferiti, e se gli piacciono film lunghi, recenti o premiati con l'Oscar.
2. Il sistema legge dalla base di conoscenza le caratteristiche di ogni film: genere, regista, attori, durata, novità, Oscar.
3. Un **Naive Bayes** calcola `P(piace = 1 | genere, attore, regista, lungo, nuovo, oscar)` per ciascun film. Per i film con più attori, il punteggio è la media sugli attori.
4. Il sistema mostra i **5 film con la probabilità più alta**.
5. Per ogni film consigliato si può chiedere una **spiegazione**, generata dalle regole Prolog.
6. L'utente indica il film che preferisce. Il feedback finisce in `feedback.csv` e, ogni due film diversi, il modello viene **riaddestrato** includendolo.

## Struttura

```
main.py                    menu principale
interfacciaKB.py           query libere alla base di conoscenza
interfacciaPL.py           ponte Python-Prolog (pyswip)
interfacciaRecommend.py    raccomandazione, spiegazioni, feedback, riaddestramento
Prolog/
  Tbox.pl                  ontologia: classi, proprietà, domini e range
  ABox.pl                  i 11 film con registi, attori, generi e premi
  Ragionamento.pl          regole di inferenza e spiegazioni
  main.pl                  carica i tre file
Python/
  genera_fatti.py          elenchi di generi, registi, attori e film
  dataset.py               questionario e generazione del dataset
  learner.py               addestramento: conteggi e smoothing di Laplace
  bayes_network.py         calcolo della probabilità (in scala logaritmica)
  recommender.py           punteggio di un film
  validation.py            cross-validation a k fold
  feedback.py              lettura del feedback dell'utente
dataset.csv                10.000 esempi di addestramento
feedback.csv               feedback raccolto durante l'uso
experiments/               risultati della ricerca degli iperparametri
Movrec_Hyperparameter_Selection_Experiment.ipynb
Movrec_CrossValidation_Experiment.ipynb
```

## Base di conoscenza

La conoscenza è rappresentata con fatti `prop(Soggetto, Proprietà, Oggetto)`.

- **TBox:** classi (`film`, `persona`, `attore`, `regista`, `genere`, `oscar`), la gerarchia `attore` e `regista` sottoclassi di `persona`, e le proprietà `recitare`, `diretto`, `genereFilm`, `vinto`, `lungo`, `nuovo`.
- **ABox:** i film, con i loro attori, registi, generi e Oscar.
- **Ragionamento:** relazioni derivate, per esempio `filmStessoAttore`, `filmStessoRegista`, `filmDelloStessoGenere`, `attoriCheHannoLavoratoInsieme`, `filmSimile`, `collaborazioneIndiretta`, `registaImportante`, `attorePremiato`. Il predicato `spiegaFilm` motiva ogni raccomandazione.

Dal menu, **Interroga KB** permette di scrivere query Prolog, per esempio:

```prolog
attoreFilm(F, leonardo_dicaprio).
filmRegista(christopher_nolan, F).
filmSimile(inception, X).
```

## Modello probabilistico

Un classificatore **Naive Bayes** stima la probabilità che un film piaccia.

- Le probabilità sono calcolate dai conteggi del training, con **smoothing di Laplace**.
- Il calcolo avviene con i **logaritmi** e il trucco *log-sum-exp*, per evitare problemi numerici.
- Il **genere** pesa di più delle altre caratteristiche (peso 0,8 sul logaritmo, scelto con la grid search).
- Un film è considerato "gradito" se la probabilità supera la **soglia 0,35**.

**Dataset.** `dataset.csv` è sintetico: contiene 10.000 esempi, generati da profili utente casuali con un modello di gradimento che include rumore casuale. Per questo le prestazioni assolute vanno lette come confronto tra configurazioni, non come accuratezza su utenti reali.

## Risultati

La ricerca degli iperparametri (`Movrec_Hyperparameter_Selection_Experiment.ipynb`) ha confrontato peso del genere, parametro di smoothing e soglia decisionale. La configurazione migliore per F1 è in `experiments/best_hyperparameters.json`:

| Peso genere | Smoothing | Soglia | Accuracy | Precision | Recall | F1 | Specificità | AUC |
|---|---|---|---|---|---|---|---|---|
| 0,8 | 0,5 | 0,35 | 0,632 | 0,627 | 0,680 | 0,652 | 0,582 | 0,645 |

La cross-validation a 5 fold (`Movrec_CrossValidation_Experiment.ipynb`) dà risultati simili: accuracy 0,628, F1 0,638, AUC 0,644. I risultati per fold sono in `cross_validation_metrics_per_fold.csv`.

## Come usarlo

Requisiti:

- **Python 3**;
- **SWI-Prolog** installato sul computer;
- le librerie Python `pyswip` (per il ponte con Prolog), e per i notebook anche `pandas`, `numpy`, `matplotlib` e `scikit-learn`.

```bash
git clone https://github.com/antonio19-tech/MOVREC.git
cd MOVREC
pip install pyswip pandas numpy matplotlib scikit-learn
python main.py
```

Il menu offre:

```
1 - Interroga KB
2 - Consiglia film
3 - Lista Film Presenti
0 - Esci
```

Se `dataset.csv` non esiste, "Consiglia film" lo genera in automatico (con un profilo utente casuale). Se esiste già, propone il questionario. In entrambi i casi il sistema esegue una cross-validation, addestra il modello e mostra i film consigliati.

## Limiti

- La base di conoscenza contiene solo 11 film, quindi la scelta è ristretta.
- Il dataset è sintetico, e l'unico utente reale è quello che compila il questionario.
- Naive Bayes assume le caratteristiche indipendenti tra loro, ipotesi semplificata.

# Ringraziamenti e contributi

## Chi ha fatto cosa

**A.D.L. (Alissa Di Lorenzo)**
- `dati.py`: scelta del dataset italiano, campione di 6.000 frasi, divisione in parole, liste di nomi italiani, trasformazione delle parole in numeri, divisione allenamento/test.
- `modelli.py`: rete neurale (MLP) usata nell'app.
- `regole.py`: regole per email, indirizzi (via, piazza... + numero civico) e città.
- `app.py`: app Streamlit (anonimizzazione, etichette numerate, "Rimetti i dati veri", caricamento di file .txt, .docx e .pdf).
- README: descrizione del progetto, istruzioni, licenza.

**S.V. (Sofia Verruso)**
- `regole.py`: regole per telefoni italiani (cellulari e fissi), codice fiscale e IBAN, con i test in `tests/test_regole.py`.
- `valuta_regole.py`: misura delle regole sulle stesse frasi di test dei modelli.
- `perceptron.py`: Perceptron, per il confronto con l'MLP.
- `prove_mlp.py`: prove sull'MLP cambiando neuroni, epoche e batch (`risultati_prove_mlp.csv`).
- `errori_mlp.py`: matrice di confusione e curva della loss dell'MLP.
- `app.py`: menu "Metodo" per confrontare regole, Perceptron e MLP.
- README: confronto tra i tre metodi e bibliografia.

**Insieme**: scelta del tema, divisione del lavoro, confronto finale tra regole, Perceptron e MLP, mini test con frasi italiane scritte da noi.

## Uso dell'AI

Abbiamo usato come assistente Claude di Anthropic (modello Claude Opus 5.5) per:
- scrivere una prima versione del codice, che poi abbiamo provato sui nostri computer e semplificato finché ogni riga era spiegabile;
- capire gli errori (per esempio il Perceptron di scikit-learn che non accettava la matrice di `DictVectorizer`);
- leggere i risultati (matrice di confusione, curva della loss);
- cercare e controllare le fonti della bibliografia: ogni fonte è stata aperta e verificata.

Le scelte (tema, dataset, quali prove fare, quale modello tenere nell'app) le abbiamo fatte noi, e tutti i numeri del README vengono da script eseguiti sui nostri computer.

## Dati e strumenti

Ringraziamo la piattaforma Kaggle, da cui abbiamo scaricato il dataset, e gli autori di AI4Privacy, che lo hanno creato e pubblicato (parte italiana di pii-masking-200k, vedi la sezione Licenza del README).

Abbiamo lavorato con Anaconda (ambiente `privacy-guard`), Visual Studio Code e Jupyter, e con le librerie scikit-learn, pandas, matplotlib, Streamlit, python-docx e pypdf.

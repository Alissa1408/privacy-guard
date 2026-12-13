# Privacy Guard

Privacy Guard controlla un testo prima che venga inviato a un sistema di AI e segnala le parole che sembrano dati personali: nomi, indirizzi email, numeri di telefono, codici fiscali, IBAN.

Progetto universitario per il corso di Data Mining, di Alissa Di Lorenzo e Sofia Verruso.

## Perché

Chi usa un chatbot spesso incolla email, contratti o messaggi senza togliere i dati delle persone citate. Una volta inviato, il testo arriva ai server di un'altra azienda e chi l'ha scritto non ne ha più il controllo. Per un'organizzazione è un problema di governance: bisogna sapere quali dati escono e poterli fermare prima.

Privacy Guard fa il controllo sul computer di chi scrive. L'app segnala le parole sospette, poi è la persona a decidere se toglierle.

## Dataset

Usiamo la versione da circa 43.000 frasi (`pii-masking-43k`) del dataset AI4Privacy, pubblicato su Kaggle: <https://www.kaggle.com/datasets/verracodeguacas/ai4privacy-pii>

Le frasi sono in inglese e i dati personali che contengono sono inventati. Ogni frase è già divisa in pezzi di parola (token), ciascuno con un'etichetta che dice se fa parte di un dato personale.

Il dataset non è in questo repository: ha una sua licenza e i file sono grandi. Per rieseguire il notebook:

1. scaricare il file zip da Kaggle;
2. estrarlo nella cartella `data/` del progetto;
3. controllare che il file si trovi in `data/archive/pii-masking-43k/PII43k.csv`.

Per usare solo l'app il dataset non serve, perché il modello già addestrato è nel repository.

## Come riprodurre il progetto

Serve conda (per esempio Anaconda). Dal terminale:

```bash
git clone https://github.com/Alissa1408/privacy-guard.git
cd privacy-guard
conda env create -f environment.yml
conda activate privacy-guard
```

Per aprire il notebook con l'analisi e l'addestramento:

```bash
jupyter notebook privacy_guard.ipynb
```

Per avviare l'app:

```bash
streamlit run app.py
```

Il modello salvato è stato creato con Python 3.11 e scikit-learn 1.9.1. Con un'altra versione di scikit-learn potrebbe non caricarsi: in quel caso basta rieseguire il notebook, che lo salva di nuovo.

### File

| File | Contenuto |
|---|---|
| `privacy_guard.ipynb` | preparazione dei dati, addestramento, esperimenti |
| `app.py` | app Streamlit |
| `modello.joblib` | rete neurale addestrata |
| `vettorizzatore.joblib` | trasforma le caratteristiche delle parole in numeri |
| `environment.yml` | ambiente conda |

## Metodo

1. Prendiamo un campione casuale di 5.000 frasi.
2. Ricostruiamo le parole intere. Nel dataset alcune sono spezzate in pezzi che iniziano con `##`: li riuniamo, e la parola conta come dato personale se lo è almeno uno dei suoi pezzi. Otteniamo 114.462 parole, di cui 22.914 sono dati personali.
3. Descriviamo ogni parola con alcune caratteristiche: la parola stessa, la lunghezza, le ultime tre lettere, la presenza di numeri, punti o chiocciole, la parola prima e quella dopo.
4. Trasformiamo le caratteristiche in numeri con `DictVectorizer` e addestriamo una rete neurale (`MLPClassifier`) con 50 neuroni e 10 epoche.
5. Dividiamo i dati per frase: 4.000 frasi per l'addestramento e 1.000 per il test. Così le parole di una stessa frase non finiscono in entrambi i gruppi.

Al modello affianchiamo delle regole (espressioni regolari) per i dati con un formato fisso: email, numeri di cellulare italiani, codice fiscale e IBAN italiano.

Nell'app una parola viene evidenziata quando la probabilità calcolata dal modello (`predict_proba`) supera una soglia, che si regola con un cursore da 0,5 a 0,99. Il valore iniziale è 0,8.

## Risultati

Sulle 1.000 frasi di test, con soglia 0,5, il modello ha una precisione di 0,98, un richiamo di 0,97 e un F1 di 0,98 sulla classe "dato personale".

Abbiamo provato a cambiare il numero di neuroni e di epoche:

| Neuroni | Epoche | Precisione | Richiamo | F1 | Secondi |
|---:|---:|---:|---:|---:|---:|
| 10 | 10 | 0,983 | 0,980 | 0,982 | 17,7 |
| 50 | 10 | 0,985 | 0,974 | 0,979 | 76,2 |
| 100 | 10 | 0,981 | 0,976 | 0,978 | 157,3 |
| 50 | 5 | 0,984 | 0,982 | 0,983 | 38,7 |
| 50 | 20 | 0,976 | 0,979 | 0,977 | 159,1 |

Aumentare neuroni o epoche allunga i tempi e non migliora il risultato. Con 50 neuroni l'F1 scende da 0,983 a 0,977 passando da 5 a 20 epoche, un possibile segnale di overfitting. Le differenze però sono piccole e ogni configurazione è stata provata una volta sola.

## Limiti

- Il dataset è sintetico e in inglese. L'F1 di 0,98 vale per frasi simili a quelle del dataset, non per testi reali.
- Sull'italiano il modello dà molti falsi allarmi. Nella frase "Domani andiamo al mare con gli amici e poi mangiamo una pizza", con soglia 0,8, segnala "andiamo", "al" e "mangiamo".
- La soglia è un compromesso. Alzandola diminuiscono i falsi allarmi, ma sfuggono più dati veri: in "I am Mario Rossi", con soglia 0,8, il modello segnala "mario" e non "rossi".
- Gli indirizzi vengono riconosciuti solo in parte. Di "via Roma 12 a Milano" il modello segnala, con soglia 0,5, soltanto "via" e "roma".
- Le regole per telefono, codice fiscale e IBAN coprono solo i formati italiani e non riconoscono, per esempio, un IBAN scritto con gli spazi.

Privacy Guard aiuta a controllare un testo, ma non garantisce che sia privo di dati personali.

## Licenza

Il codice è distribuito con licenza MIT (vedi [LICENSE](LICENSE)). L'abbiamo scelta perché è permissiva: chiunque può riusare e modificare il progetto, a patto di mantenere la nota di copyright con gli autori.

Il dataset AI4Privacy non è coperto da questa licenza e segue le condizioni dei suoi autori.

## Uso dell'AI

Per scrivere e capire il codice abbiamo usato come assistente solo Claude di Anthropic (modello Claude Opus 5.5).

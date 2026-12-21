# Privacy Guard

Privacy Guard controlla un testo prima che venga inviato a un sistema di AI. Trova le parole che sembrano dati personali (nomi, email, numeri di telefono, indirizzi, date, codici come IBAN e codice fiscale) e le sostituisce con etichette numerate come `[NOME_1]` o `[TELEFONO_1]`. Quando l'AI ha risposto, l'app rimette i dati veri al posto delle etichette.

Progetto universitario per il corso di Data Mining, di Alissa Di Lorenzo e Sofia Verruso.

## Perché

Chi usa un chatbot spesso incolla email, contratti o messaggi senza togliere i dati delle persone citate. Una volta inviato, il testo arriva ai server di un'altra azienda e chi l'ha scritto non ne ha più il controllo. Per un'organizzazione è un problema di governance: bisogna sapere quali dati escono e poterli fermare prima.

**Un caso reale.** Nell'aprile 2023 alcuni ingegneri di Samsung hanno caricato su ChatGPT codice sorgente interno e appunti di riunioni riservate. A maggio l'azienda ha vietato ai dipendenti l'uso degli strumenti di AI generativa pubblici, ma quei dati erano già sui server di un'altra azienda (Bloomberg, 2023; CyberGrant, 2025). È il problema della *shadow AI*: strumenti di AI usati in azienda senza controllo. Privacy Guard prova a fermare i dati prima che escano.

**Il legame con la cybersecurity.** Il tema si collega al Piano di Alta formazione sulla cybersecurity e l'evoluzione dell'AI che l'Università IULM ha organizzato per gli studenti magistrali per l'a.a. 2026/27, insieme a Cisco e al Museo Nazionale Scienza e Tecnologia "Leonardo da Vinci". Il corso si è svolto al Cybersecurity Co-Innovation Center di Cisco, che si trova dentro il museo (Semeraro, 2020). Lo abbiamo frequentato tutte e due, ottenendo il certificato finale di Cisco, e l'idea di Privacy Guard è nata da lì.

Privacy Guard fa il controllo sul computer di chi scrive. L'app mostra i dati trovati e una versione anonima del testo, pronta da copiare. È la persona a decidere cosa inviare.

## Dataset

Usiamo la parte in italiano (`italian_pii_50k.jsonl`, circa 51.000 frasi) del dataset AI4Privacy, pubblicato su Kaggle: <https://www.kaggle.com/datasets/verracodeguacas/ai4privacy-pii>

I dati personali nelle frasi sono inventati. Per ogni frase il dataset indica da quale carattere a quale carattere va ciascun dato e di che tipo è (per esempio `[0, 5, 'FIRSTNAME_1']`).

Il dataset non è in questo repository: ha una sua licenza e i file sono grandi. Per rieseguire il progetto:

1. scaricare il file zip da Kaggle;
2. estrarlo nella cartella `data/` del progetto;
3. controllare che il file si trovi in `data/archive/pii-masking-200k/italian_pii_50k.jsonl`.

Per usare solo l'app il dataset non serve, perché il modello già addestrato è nel repository.

## Come riprodurre il progetto

Serve conda (per esempio Anaconda). Tutti i comandi si danno dal terminale, nella cartella del progetto.

**1. Scaricare il progetto e creare l'ambiente** (una volta sola). `environment.yml` contiene le versioni esatte dei pacchetti: Python 3.11.18, scikit-learn 1.9.1, pandas 3.1.0, joblib 1.6.0, Streamlit 1.68.0, python-docx 1.2.0 e pypdf 7.4.2 (per leggere i file Word e PDF).

```bash
git clone https://github.com/Alissa1408/privacy-guard.git
cd privacy-guard
conda env create -f environment.yml
```

**2. Attivare l'ambiente** (ogni volta che si apre un nuovo terminale):

```bash
conda activate privacy-guard
```

**3. Ricreare il modello** (facoltativo: `modello.joblib` e `vettorizzatore.joblib` sono già nel repository). Serve il dataset nella cartella `data/` (vedi sopra) e ci vogliono circa due minuti:

```bash
python dati.py
python modelli.py
python perceptron.py   # facoltativo: il Perceptron, per il confronto
```

**4. Avviare l'app**, che si apre nel browser all'indirizzo <http://localhost:8501>:

```bash
streamlit run app.py
```

Nell'app si può incollare il testo oppure caricare un file `.txt`, `.docx` o `.pdf`: il testo del file finisce nella casella, dove si può controllare prima di premere **Controlla**. Con il pulsante **Scarica la versione anonima** si salva il testo anonimo in un file `.txt`.

Chi aveva già creato l'ambiente prima di questa funzione può aggiungere le due librerie con:

```bash
conda activate privacy-guard
pip install python-docx==1.2.0 pypdf==7.4.2
```

Il modello salvato è stato creato con scikit-learn 1.9.1, la versione dell'ambiente. Con un'altra versione potrebbe non caricarsi: per questo è importante attivare l'ambiente `privacy-guard` prima di avviare l'app. In alternativa basta rieseguire `dati.py` e `modelli.py`.

### File

| File | Passo | Contenuto |
|---|---|---|
| `dati.py` | 1 | legge il dataset, divide le frasi in parole, trasforma le parole in numeri |
| `regole.py` | 2 | espressioni regolari per email, telefoni italiani (cellulari e fissi), codice fiscale, IBAN e indirizzi |
| `modelli.py` | 3 | addestra la rete neurale e misura i risultati |
| `perceptron.py` | 3b | addestra il Perceptron sugli stessi dati, per confrontarlo con la rete neurale |
| `prove_mlp.py` | 3c | prove sull'MLP cambiando neuroni, epoche e batch, una cosa alla volta |
| `errori_mlp.py` | 3d | matrice di confusione dell'MLP (dove sbaglia) e curva della loss per epoca |
| `curva_loss.png` | | grafico della loss dell'MLP per epoca, creato da `errori_mlp.py` |
| `mini_test.py` | 5 | prova regole, Perceptron, MLP e Regole + MLP sulle 25 frasi del mini test |
| `mini_test/` | | le 25 frasi scritte da noi e l'etichetta giusta di ogni parola |
| `valuta_regole.py` | 2b | misura le regole sulle stesse frasi di test dei modelli |
| `app.py` | 4 | app Streamlit: testo incollato o file (.txt, .docx, .pdf), versione anonima da copiare o scaricare |
| `modello.joblib` | | rete neurale addestrata |
| `perceptron.joblib` | | Perceptron addestrato, per il menu Metodo dell'app |
| `risultati_prove_mlp.csv` | | risultati delle prove di `prove_mlp.py` |
| `vettorizzatore.joblib` | | trasforma le caratteristiche delle parole in numeri |
| `.streamlit/config.toml` | | colori dell'app |
| `environment.yml` | | ambiente conda |

## Metodo

1. **Campione.** Prendiamo 6.000 frasi a caso dal dataset italiano.
2. **Categorie.** Il dataset ha 56 tipi di dato. Li raggruppiamo in 7 categorie: NOME, EMAIL, TELEFONO, INDIRIZZO, DATA, CODICE (IBAN, codice fiscale, carte, password...) e WEB (indirizzi IP, URL...). I tipi che non identificano una persona, come la valuta o il colore degli occhi, contano come parole normali (`O`).
3. **Parole.** Dividiamo ogni frase in parole con la stessa regola usata nell'app, e diamo a ogni parola la categoria del dato in cui cade. Otteniamo 219.802 parole, di cui 50.726 sono dati personali.
4. **Nomi italiani.** Nel dataset le frasi sono in italiano, ma quasi tutti i nomi sono stranieri (per esempio "Tyree Hamill"). Nelle prime prove il modello riconosceva "Giulia" ma non "Rossi". Per questo sostituiamo, una volta su due, i nomi e i cognomi del dataset con nomi italiani comuni presi da due liste in `dati.py`. Dalle liste abbiamo tolto i cognomi che sono anche parole comuni, come Costa, Villa o Gentile, per non insegnare al modello che "la villa" è un nome.
5. **Parole in numeri.** Descriviamo ogni parola con alcune caratteristiche: la parola stessa, la lunghezza, le ultime tre lettere, se contiene numeri o una chiocciola, se inizia con la maiuscola, la parola prima e quella dopo. `DictVectorizer` trasforma queste caratteristiche in 64.771 colonne di numeri.
6. **Allenamento e test.** Dividiamo per frase: 4.800 frasi (80%) per l'addestramento e 1.200 (20%) per il test. Così le parole di una stessa frase non finiscono in entrambi i gruppi.
7. **Modello.** Addestriamo una rete neurale (`MLPClassifier`) con 20 neuroni e 10 epoche, che per ogni parola sceglie una delle 8 classi (le 7 categorie più `O`).

Al modello affianchiamo delle regole (espressioni regolari) per i dati con un formato fisso. Quando una regola e il modello segnalano la stessa parola, vince la regola: in "a Torino" la regola dice `[INDIRIZZO]` e il modello non può trasformarlo in `[NOME]`.

Nella barra laterale dell'app il menu **Metodo** permette di confrontare i metodi sulla stessa frase: "Regole + MLP" (quello normale), "Solo regole", "Solo Perceptron" e "Solo MLP". Il Perceptron salvato è `perceptron.joblib`. L'MLP dell'app è quello di `modelli.py` (20 neuroni, 10 epoche, batch 200). Nelle prove di `prove_mlp.py` (risultati in `risultati_prove_mlp.csv`) la prova migliore è stata quella con batch 50: F1 medio 0,852 contro 0,838. Nell'app abbiamo comunque lasciato batch 200, per scelta: la differenza è piccola, mentre l'allenamento con batch 50 richiede circa 5 volte più tempo (521 secondi contro 93).

Nell'app una parola viene segnalata quando la probabilità che *non* sia una parola normale supera una soglia, regolabile da 0,5 a 0,99 (valore iniziale 0,5). Le parole vicine con la stessa categoria diventano un'unica etichetta: "Giulia Bianchi" diventa un solo `[NOME_1]`.

Le etichette sono numerate per categoria (`[NOME_1]`, `[NOME_2]`, `[CODICI_1]`...) e lo stesso dato ripetuto prende sempre lo stesso numero. L'app ricorda quale dato c'è dietro ogni etichetta: nella sezione "Rimetti i dati veri" si incolla la risposta dell'AI e ogni etichetta torna il suo dato, anche se l'AI ha cambiato l'ordine delle frasi. Se nella risposta ci sono etichette che l'app non conosce, per esempio `[CODICE FISCALE]` inventata dall'AI, l'app le lascia com'erano e le mostra in un avviso.

## Risultati

Sulle 1.200 frasi di test:

| Categoria | Precisione | Richiamo | F1 |
|---|---:|---:|---:|
| NOME | 0,89 | 0,88 | 0,89 |
| EMAIL | 1,00 | 0,99 | 1,00 |
| TELEFONO | 0,51 | 0,42 | 0,46 |
| INDIRIZZO | 0,87 | 0,73 | 0,80 |
| DATA | 0,88 | 0,79 | 0,83 |
| CODICE | 0,74 | 0,85 | 0,79 |
| WEB | 0,94 | 0,97 | 0,95 |

Le email hanno un formato riconoscibile e il modello non sbaglia quasi mai. I numeri di telefono del dataset invece hanno formati di molti paesi diversi e il modello li confonde con altri codici: per questo il telefono italiano è coperto anche da una regola.

Anche le frasi di test contengono nomi presi dalle liste, quindi lo 0,89 sui nomi è un po' ottimista. Per questo abbiamo provato a mano anche cognomi che nelle liste non ci sono: "Verdi" e "Galli" vengono riconosciuti, "Gallo", "Neri" e "Testa" no.

Con il dataset inglese usato all'inizio, la frase "Domani andiamo al mare con gli amici e poi mangiamo una pizza" dava falsi allarmi su "andiamo", "al" e "mangiamo". Con il dataset italiano non segnala più nessuna parola.

### Confronto tra regole, Perceptron e MLP

Tutti e tre i metodi sono misurati sulle stesse 1.200 frasi di test (F1 per categoria). Le regole sono misurate con `valuta_regole.py`, il Perceptron con `perceptron.py`, l'MLP è quello dell'app (`modelli.py`). Il trattino vuol dire che non c'è una regola per quella categoria.

| Categoria | Regole | Perceptron | MLP |
|---|---:|---:|---:|
| NOME | – | 0,79 | 0,89 |
| EMAIL | 1,00 | 0,98 | 1,00 |
| TELEFONO | 0,54 | 0,34 | 0,46 |
| INDIRIZZO | 0,00 | 0,75 | 0,80 |
| DATA | – | 0,79 | 0,83 |
| CODICE | 0,00 | 0,77 | 0,79 |
| WEB | – | 0,93 | 0,95 |

- **Le regole** sono perfette sulle email e sono le migliori sui telefoni, ma prendono 0 su codici e indirizzi. Il motivo è il dataset: le frasi sono in italiano, ma molti dati sono in formato straniero (indirizzi come "Princess Street", numeri di previdenza sociale americani, IBAN non italiani), mentre le nostre regole cercano il codice fiscale, l'IBAN e gli indirizzi italiani. Quando una regola trova qualcosa, però, ha quasi sempre ragione (precisione 0,91 sui telefoni).
- **Il Perceptron** ha un solo strato e separa le categorie con confini dritti: va bene dove una parola basta a capire la categoria (email, web), peggio sui telefoni.
- **L'MLP**, con uno strato nascosto di 20 neuroni, è il migliore su quasi tutte le categorie.

Dalla matrice di confusione di `errori_mlp.py` (MLP con batch 50): le email sono giuste 103 su 103; i nomi sono giusti 803 su 906, ma 77 vengono presi per parole normali e quindi non verrebbero nascosti; i telefoni sono giusti solo 165 su 362, e 78 vengono scambiati per codici, perché per il modello una fila di cifre somiglia a un'altra. La curva della loss (`curva_loss.png`) scende molto nelle prime tre epoche e poi resta quasi piatta: per questo 20 epoche non migliorano il risultato rispetto a 10.

### Mini test su frasi scritte da noi

Per vedere come vanno i metodi su testi italiani veri, abbiamo scritto 25 frasi con dati inventati ma nel formato italiano (cartella `mini_test/`): 8 facili per le regole, 10 difficili (telefoni fissi, cognomi come Gallo e Neri, indirizzi come "v. Roma 5" o "p.zza Garibaldi 3") e 7 senza dati personali, con numeri che non vanno nascosti (prezzi, orari, numero del treno). Per ogni parola abbiamo scritto a mano l'etichetta giusta. `mini_test.py` fa rispondere i metodi su queste frasi; non serve il dataset, perché usa i modelli già salvati. "Regole + MLP" è il metodo dell'app, con la soglia iniziale 0,5.

F1 per categoria (le 25 frasi non contengono dati WEB):

| Categoria | Regole | Perceptron | MLP | Regole + MLP |
|---|---:|---:|---:|---:|
| NOME | – | 0,75 | 0,74 | 0,84 |
| EMAIL | 1,00 | 1,00 | 0,67 | 1,00 |
| TELEFONO | 1,00 | 0,29 | 0,50 | 1,00 |
| INDIRIZZO | 0,63 | 0,45 | 0,16 | 0,67 |
| DATA | – | 0,50 | 0,56 | 0,67 |
| CODICE | 1,00 | 0,51 | 0,47 | 0,71 |

| | Regole | Perceptron | MLP | Regole + MLP |
|---|---:|---:|---:|---:|
| Parole con dati personali nascoste, con qualsiasi categoria (su 79) | 41 (52%) | 61 (77%) | 63 (80%) | 70 (89%) |
| Parole normali nascoste per errore (su 207) | 0 | 9 | 9 | 9 |

- **Le regole qui funzionano.** Sul test del dataset prendevano 0 su codici e indirizzi, qui hanno F1 1,00 su telefoni, codici fiscali e IBAN, e 0,63 sugli indirizzi. La differenza viene dal dataset, che ha dati in formato straniero: le regole non erano sbagliate, cercavano formati che nel dataset quasi non ci sono. Inoltre non hanno fatto nessun falso allarme.
- **I modelli da soli vanno peggio che sul test del dataset**, soprattutto su telefoni e indirizzi italiani, che nel dataset hanno un altro formato.
- **Insieme sono meglio di ciascun metodo da solo**: l'app nasconde l'89% delle parole con dati personali. Le regole coprono telefoni, email e codici; l'MLP aggiunge nomi e date, che le regole non cercano.
- **Cosa sfugge ancora**: il cognome "Gallo", le città dopo una virgola ("piazza Duomo 12, Milano", che il modello scambia per un nome), gli indirizzi abbreviati ("v. Roma", "p.zza") e le date scritte in lettere ("2 maggio 1985").
- **Falsi allarmi**: 7 dei 9 sono nelle frasi senza dati, tutti pezzi di numeri: il prezzo "1.250", "300 euro", il treno "9542", il binario "3" e l'orario "14:35". Anche il numero d'ordine "458721" viene nascosto. Il modello ha imparato che una fila di cifre è spesso un codice.

25 frasi sono poche: questi numeri servono a vedere dove sbagliano i metodi, non a misurarli con precisione.

## Limiti

- Il dataset ha frasi in italiano ma molti dati in formato straniero (indirizzi come "Princess Street", numeri di previdenza sociale americani, IBAN non italiani). Per questo le regole, pensate per i formati italiani, sul test del dataset sembrano inutili su codici e indirizzi, mentre sulle frasi del mini test funzionano bene. Allo stesso modo i modelli, allenati su quei formati, riconoscono peggio telefoni e indirizzi italiani (vedi "Mini test su frasi scritte da noi").
- Il dataset è sintetico. Le liste di nomi italiani aiutano, ma i cognomi che sono anche parole comuni sfuggono ancora: in "Ho parlato con Chiara Gallo e con Davide Neri" il modello segnala i nomi ma non "Gallo" e "Neri".
- Gli indirizzi sono coperti da una regola semplice: "via/viale/piazza/corso/largo/vicolo + nome con la maiuscola + numero civico" (per esempio "via Garibaldi 12" o "piazza Duomo 3/A"), più 15 città principali quando seguono "a" o "in". Restano fuori gli indirizzi senza numero civico, altri tipi di strada (per esempio "lungomare" o "strada"), i nomi di via scritti in minuscolo e le città che non sono nella lista, come "a Lecce". Le città della lista vengono segnalate anche quando non indicano dove abita qualcuno, come in "una gita a Roma".
- Qualche errore strano sulla punteggiatura: in una frase che finisce con una data ("entro il 15/03/2025.") il punto finale viene segnato come `[DATI_WEB_1]`.
- La soglia è un compromesso. Alzandola diminuiscono i falsi allarmi, ma sfuggono più dati veri.
- Dai PDF fatti di immagini (per esempio documenti scansionati) l'app non riesce a leggere il testo, perché non fa il riconoscimento dei caratteri (OCR): in quel caso mostra un avviso. Nei file Word legge solo i paragrafi, non il testo dentro tabelle, intestazioni e piè di pagina. I file `.txt` devono essere in codifica UTF-8.
- Le regole per telefono, codice fiscale e IBAN coprono solo i formati italiani. Per tenerle semplici da spiegare non riconoscono il numero fisso scritto tutto attaccato ("0212345678") né il codice fiscale "omocodico" (con alcune cifre trasformate in lettere), e non verificano il carattere di controllo del codice fiscale.

Privacy Guard aiuta a controllare un testo, ma non garantisce che sia privo di dati personali.

## Licenza

Usiamo la **licenza MIT** (testo completo in [LICENSE](LICENSE)), © 2026 Alissa Di Lorenzo e Sofia Verruso.

In parole semplici, chiunque può usare, copiare, modificare e distribuire il codice, anche per scopi commerciali, a una sola condizione: mantenere la nota di copyright con i nostri nomi. Il codice è fornito "così com'è", senza garanzie.

L'abbiamo scelta per tre motivi:

- Privacy Guard è uno strumento per proteggere i dati personali, quindi vogliamo che chiunque, aziende comprese, possa usarlo e migliorarlo liberamente;
- è la licenza open source più semplice e più diffusa, molto usata anche per i progetti universitari;
- chiede solo di citare gli autori, senza altri obblighi.

Ecco come appare la MIT nel confronto tra le licenze di GitHub mostrato a lezione:

| Caratteristica | MIT |
|---|---|
| Tipo | permissiva |
| Protegge il copyright degli autori | sì |
| Si può usare in prodotti commerciali | sì |
| Dà una licenza esplicita sui brevetti | no |
| Si può usare in progetti a codice chiuso | sì |
| Progetti famosi che la usano | Angular.js, jQuery, .NET Core, Laravel |

Perché non le altre:

- **GPL, LGPL e AGPL** sono licenze *copyleft*: chi modifica il codice deve ridistribuirlo con la stessa licenza, e (del tutto o in parte) non si può usare in programmi a codice chiuso. Noi invece vogliamo che anche un'azienda possa integrare Privacy Guard nei suoi strumenti interni senza vincoli.
- **Apache** è permissiva come la MIT, ma in più dà una licenza esplicita sui brevetti. Nel nostro progetto non ci sono brevetti, quindi questa parte non serve e la MIT, più corta, basta.

Il dataset AI4Privacy non è nostro e non è coperto dalla licenza MIT. Ha una licenza propria dei suoi autori (© 2023 Ai4Privacy): l'uso non commerciale e da parte di singole persone è gratuito, mentre le aziende con più di 3 dipendenti che lo usano per scopi commerciali devono chiedere una licenza a pagamento. Le condizioni complete sono [sulla pagina del dataset](https://huggingface.co/datasets/ai4privacy/pii-masking-200k/blob/main/license.md). Per questo il dataset non è nel repository.

## Uso dell'AI

Per scrivere e capire il codice abbiamo usato come assistente solo Claude di Anthropic (modello Claude Opus 5.5).

## Bibliografia

Ai4Privacy (2023) *Ai4Privacy PII200k Dataset (pii-masking-200k)*. Hugging Face. doi:10.57967/hf/1532. Disponibile su: https://huggingface.co/datasets/ai4privacy/pii-masking-200k (Consultato: 20 dicembre 2026).

Bloomberg (2023) 'Samsung Bans Staff's AI Use After Spotting ChatGPT Data Leak', *Bloomberg*, 2 maggio. Disponibile su: https://www.bloomberg.com/news/articles/2023-05-02/samsung-bans-chatgpt-and-other-generative-ai-use-by-staff-after-leak (Consultato: 21 dicembre 2026).

CyberGrant (2025) '#2 Cold Case Samsung: il codice riservato finito su ChatGPT', *CyberGrant Blog*, 17 novembre. Disponibile su: https://blog.cybergrant.net/coldcase-samsung-shadow-ai (Consultato: 21 dicembre 2026).

Keskar, N.S., Mudigere, D., Nocedal, J., Smelyanskiy, M. e Tang, P.T.P. (2016) 'On Large-Batch Training for Deep Learning: Generalization Gap and Sharp Minima', *arXiv preprint* arXiv:1609.04836. Disponibile su: https://arxiv.org/abs/1609.04836 (Consultato: 20 dicembre 2026).

Masters, D. e Luschi, C. (2018) 'Revisiting Small Batch Training for Deep Neural Networks', *arXiv preprint* arXiv:1804.07612. Disponibile su: https://arxiv.org/abs/1804.07612 (Consultato: 20 dicembre 2026).

Pedregosa, F., Varoquaux, G., Gramfort, A. et al. (2011) 'Scikit-learn: Machine Learning in Python', *Journal of Machine Learning Research*, 12(85), pp. 2825–2830. Disponibile su: https://jmlr.org/papers/v12/pedregosa11a.html (Consultato: 20 dicembre 2026).

Rosenblatt, F. (1958) 'The perceptron: a probabilistic model for information storage and organization in the brain', *Psychological Review*, 65(6), pp. 386–408. doi:10.1037/h0042519.

Rumelhart, D.E., Hinton, G.E. e Williams, R.J. (1986) 'Learning representations by back-propagating errors', *Nature*, 323, pp. 533–536. doi:10.1038/323533a0.

Semeraro, D. (2020) 'Milano, ecco il Cybersecurity Co-Innovation Center di Cisco', *Sky TG24*, 30 gennaio. Disponibile su: https://tg24.sky.it/tecnologia/now/2020/01/30/milano-cybersecurity-co-innovation-center-cisco (Consultato: 21 dicembre 2026).

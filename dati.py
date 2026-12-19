# Passo 1: preparare i dati italiani e trasformare le parole in numeri.
# Si esegue una volta sola con:  python dati.py

import ast
import random
import re

import joblib
import pandas as pd
from sklearn.feature_extraction import DictVectorizer

FILE_DATASET = "data/archive/pii-masking-200k/italian_pii_50k.jsonl"

# Il dataset ha 56 tipi di dato. Li raggruppiamo in 7 categorie che si capiscono
# a colpo d'occhio. I tipi che non compaiono qui (per esempio la valuta, il colore
# degli occhi o il nome di un'azienda) diventano "O", cioè parola normale.
CATEGORIE = {
    "FIRSTNAME": "NOME", "MIDDLENAME": "NOME", "LASTNAME": "NOME",
    "USERNAME": "NOME", "ACCOUNTNAME": "NOME",
    "EMAIL": "EMAIL",
    "PHONENUMBER": "TELEFONO",
    "STREET": "INDIRIZZO", "BUILDINGNUMBER": "INDIRIZZO", "SECONDARYADDRESS": "INDIRIZZO",
    "CITY": "INDIRIZZO", "COUNTY": "INDIRIZZO", "STATE": "INDIRIZZO",
    "ZIPCODE": "INDIRIZZO", "NEARBYGPSCOORDINATE": "INDIRIZZO",
    "DATE": "DATA", "DOB": "DATA",
    "SSN": "CODICE", "IBAN": "CODICE", "BIC": "CODICE", "CREDITCARDNUMBER": "CODICE",
    "CREDITCARDCVV": "CODICE", "ACCOUNTNUMBER": "CODICE", "MASKEDNUMBER": "CODICE",
    "PIN": "CODICE", "PASSWORD": "CODICE", "PHONEIMEI": "CODICE",
    "VEHICLEVIN": "CODICE", "VEHICLEVRM": "CODICE", "BITCOINADDRESS": "CODICE",
    "ETHEREUMADDRESS": "CODICE", "LITECOINADDRESS": "CODICE",
    "IP": "WEB", "IPV4": "WEB", "IPV6": "WEB", "MAC": "WEB", "URL": "WEB", "USERAGENT": "WEB",
}

# Nel dataset quasi tutti i nomi sono stranieri ("Tyree Hamill"), quindi il modello
# non impara i nomi italiani. Durante la preparazione sostituiamo metà dei nomi
# con nomi e cognomi italiani comuni presi da queste liste.
# Abbiamo tolto i cognomi che sono anche parole comuni (Costa, Villa, Gentile...).
NOMI_ITALIANI = """alessandro andrea anna antonio beatrice carla carlo caterina claudia
cristina daniele davide domenico elena elisa emma federica federico francesca francesco
gabriele giacomo gianluca giorgia giorgio giovanni giulia giuseppe laura leonardo lorenzo
luca lucia luigi manuela marco maria mario martina massimo matteo michele monica nicola
paola paolo pietro raffaele riccardo roberta roberto salvatore sara silvia simone sofia
stefano tommaso valentina vincenzo alessia alice fabio gianni ilaria irene marta mattia
noemi sergio teresa""".split()
COGNOMI_ITALIANI = """rossi russo ferrari esposito bianchi colombo ricci marino rizzo
lombardi moretti barbieri fontana santoro mariani rinaldi caruso ferrara martinelli
lombardo coppola marchetti parisi ferraro fabbri marini valentini messina pellegrini
sanna rizzi cattaneo morelli silvestri grassi pellegrino giuliani benedetti rossetti
caputo montanari palmieri bernardi ferretti bellini basile donati piras sartori
costantini milani ruggiero sorrentino giordano mancini gentili""".split()


def dividi_in_parole(testo):
    # Restituisce le parole con la loro posizione nel testo (inizio, fine).
    # Un'email resta intera, poi parole e numeri, poi ogni segno di punteggiatura da solo.
    return [(m.group(), m.start(), m.end()) for m in re.finditer(r"\S+@\S+\w|\w+|[^\w\s]", testo)]


def caratteristiche(parole, i):
    # Descrive la parola numero i con alcune informazioni che il modello può usare.
    parola = parole[i].lower()
    return {
        "parola": parola,
        "lunghezza": len(parola),
        "ha_numeri": any(c.isdigit() for c in parola),
        "solo_numeri": parola.isdigit(),
        "ha_chiocciola": "@" in parola,
        "maiuscola": parole[i][0].isupper(),
        "finale": parola[-3:],
        "parola_prima": parole[i - 1].lower() if i > 0 else "<inizio>",
        "parola_dopo": parole[i + 1].lower() if i < len(parole) - 1 else "<fine>",
    }


# Il codice qui sotto parte solo con "python dati.py", non quando app.py
# importa le due funzioni qui sopra.
if __name__ == "__main__":
    # 1. Leggiamo il dataset e prendiamo 6.000 frasi a caso.
    frasi = pd.read_json(FILE_DATASET, lines=True).sample(6000, random_state=42)

    # 2. Dividiamo ogni frase in parole e diamo a ogni parola un'etichetta.
    #    span_labels dice da che carattere a che carattere va ogni dato,
    #    per esempio [0, 5, 'FIRSTNAME_1'].
    random.seed(42)  # così le sostituzioni dei nomi sono sempre le stesse
    righe = []
    for id_frase, (testo, zone) in enumerate(zip(frasi["unmasked_text"], frasi["span_labels"])):
        zone = ast.literal_eval(zone)
        parole, etichette = [], []
        for parola, inizio, fine in dividi_in_parole(testo):
            tipo = "O"
            for da, a, tipo_zona in zone:
                if da <= inizio < a:
                    tipo = tipo_zona.rsplit("_", 1)[0]  # "FIRSTNAME_1" -> "FIRSTNAME"
            # Una volta su due un nome straniero diventa un nome italiano.
            if tipo == "FIRSTNAME" and random.random() < 0.5:
                parola = random.choice(NOMI_ITALIANI).capitalize()
            if tipo == "LASTNAME" and random.random() < 0.5:
                parola = random.choice(COGNOMI_ITALIANI).capitalize()
            parole.append(parola)
            etichette.append(CATEGORIE.get(tipo, "O"))
        for i in range(len(parole)):
            righe.append({
                "id_frase": id_frase,
                "parola": parole[i],
                "etichetta": etichette[i],
                "indizi": caratteristiche(parole, i),
            })
    tabella = pd.DataFrame(righe)
    print("Parole:", len(tabella))
    print(tabella["etichetta"].value_counts())

    # 3. Allenamento e test: l'80% delle frasi per allenare, il 20% per controllare.
    #    Dividiamo per frase, così le parole di una frase stanno tutte dalla stessa parte.
    allenamento = tabella["id_frase"] < 4800

    # 4. Parole in numeri: DictVectorizer crea una colonna per ogni informazione.
    #    Le informazioni con testo ("parola", "finale"...) diventano una colonna
    #    per ogni valore visto, con 1 se è quella e 0 altrimenti.
    #    Impara le colonne solo dalle frasi di allenamento.
    vettorizzatore = DictVectorizer()
    X_train = vettorizzatore.fit_transform(tabella.loc[allenamento, "indizi"])
    X_test = vettorizzatore.transform(tabella.loc[~allenamento, "indizi"])
    y_train = tabella.loc[allenamento, "etichetta"].values
    y_test = tabella.loc[~allenamento, "etichetta"].values
    print("Colonne create:", X_train.shape[1])
    print("Parole per allenare:", X_train.shape[0], "- per testare:", X_test.shape[0])

    joblib.dump(vettorizzatore, "vettorizzatore.joblib")
    joblib.dump((X_train, X_test, y_train, y_test), "data/dati_pronti.joblib")
    print("Salvati vettorizzatore.joblib e data/dati_pronti.joblib")

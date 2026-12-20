# Passo 2b: quanto sono brave le regole fisse, sulle STESSE 1.200 frasi di test del Perceptron e dell'MLP.
# Si esegue con:  python valuta_regole.py   (serve il dataset in data/, come per dati.py)

import ast

import pandas as pd
from sklearn.metrics import classification_report

from dati import CATEGORIE, FILE_DATASET, dividi_in_parole
from regole import trova_con_regole

# 1. Le stesse 6.000 frasi di dati.py (stesso seme 42). Le ultime 1.200 sono quelle di test.
frasi = pd.read_json(FILE_DATASET, lines=True).sample(6000, random_state=42)
test = frasi.iloc[4800:]

vere, date = [], []
for testo, zone in zip(test["unmasked_text"], test["span_labels"]):
    zone = ast.literal_eval(zone)
    dalle_regole = trova_con_regole(testo)
    for parola, inizio, fine in dividi_in_parole(testo):
        # 2. L'etichetta vera, come in dati.py: il tipo di dato in cui cade la parola.
        tipo = "O"
        for da, a, tipo_zona in zone:
            if da <= inizio < a:
                tipo = tipo_zona.rsplit("_", 1)[0]
        vere.append(CATEGORIE.get(tipo, "O"))
        # 3. L'etichetta data dalle regole: se la parola cade dentro un dato trovato da una regola.
        data = "O"
        for r_inizio, r_fine, categoria in dalle_regole:
            if r_inizio <= inizio < r_fine:
                data = "CODICE" if categoria == "CODICI" else categoria  # stesso nome del dataset
        date.append(data)

# 4. Le regole cercano solo email, telefoni, codici e indirizzi: misuriamo solo queste categorie.
print(classification_report(vere, date, labels=["CODICE", "EMAIL", "INDIRIZZO", "TELEFONO"], zero_division=0))

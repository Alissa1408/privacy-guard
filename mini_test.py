# Passo 5: il mini test. Proviamo i metodi su 25 frasi italiane scritte da noi
# (mini_test/mini_test_frasi.csv), con l'etichetta giusta di ogni parola
# (mini_test/mini_test_parole.csv). Così vediamo come vanno su testi italiani "veri",
# non sulle frasi del dataset.
# Si esegue con:  python mini_test.py   (non serve il dataset: usa i modelli già salvati)

import joblib
import pandas as pd
from sklearn.metrics import f1_score

from dati import caratteristiche, dividi_in_parole
from regole import trova_con_regole

frasi = pd.read_csv("mini_test/mini_test_frasi.csv")
# keep_default_na=False: senza, pandas leggerebbe la parola "NA" come "valore mancante".
parole = pd.read_csv("mini_test/mini_test_parole.csv", keep_default_na=False)

vettorizzatore = joblib.load("vettorizzatore.joblib")
mlp = joblib.load("modello.joblib")
perceptron = joblib.load("perceptron.joblib")


def con_regole(testo):
    # Per ogni parola: la categoria della regola che la copre, altrimenti "O".
    dalle_regole = trova_con_regole(testo)
    risposte = []
    for parola, inizio, fine in dividi_in_parole(testo):
        categoria = "O"
        for r_inizio, r_fine, r_categoria in dalle_regole:
            if r_inizio <= inizio < r_fine:
                categoria = "CODICE" if r_categoria == "CODICI" else r_categoria  # stesso nome del dataset
        risposte.append(categoria)
    return risposte


def indizi_delle_parole(testo):
    # Le parole della frase trasformate in numeri, come in dati.py.
    solo_parole = [p for p, _, _ in dividi_in_parole(testo)]
    return vettorizzatore.transform([caratteristiche(solo_parole, i) for i in range(len(solo_parole))])


def con_perceptron(testo):
    # Il Perceptron dice direttamente la categoria di ogni parola.
    return list(perceptron.predict(indizi_delle_parole(testo)))


SOGLIA = 0.5  # la soglia iniziale dell'app


def con_mlp(testo):
    # Come nell'app: una parola è un dato se la probabilità che NON sia "O" arriva alla soglia;
    # in quel caso prendiamo la categoria più probabile tra quelle diverse da "O".
    probabilita = mlp.predict_proba(indizi_delle_parole(testo))
    colonna_o = list(mlp.classes_).index("O")
    risposte = []
    for riga in probabilita:
        if 1 - riga[colonna_o] >= SOGLIA:
            riga[colonna_o] = 0
            risposte.append(str(mlp.classes_[riga.argmax()]))
        else:
            risposte.append("O")
    return risposte


def regole_piu_mlp(testo):
    # Come nell'app: dove una regola ha trovato qualcosa vince la regola, altrove decide l'MLP.
    return [r if r != "O" else m for r, m in zip(con_regole(testo), con_mlp(testo))]


METODI = {
    "Regole": con_regole,
    "Perceptron": con_perceptron,
    "MLP": con_mlp,
    "Regole + MLP": regole_piu_mlp,
}

# 1. Facciamo rispondere ogni metodo su tutte le frasi.
vere = list(parole["etichetta"])
risposte = {nome: [] for nome in METODI}
for testo in frasi["frase"]:
    for nome, metodo in METODI.items():
        risposte[nome] += metodo(testo)

# 2. F1 per categoria, come per il test del dataset.
CATEGORIE = ["NOME", "EMAIL", "TELEFONO", "INDIRIZZO", "DATA", "CODICE"]
tabella = pd.DataFrame({
    nome: [round(f1_score(vere, date, labels=[c], average="macro", zero_division=0), 2) for c in CATEGORIE]
    for nome, date in risposte.items()
}, index=CATEGORIE)
print("F1 per categoria sulle 25 frasi:")
print(tabella.to_string())

# 3. Per la privacy conta soprattutto che il dato venga nascosto, anche con la categoria sbagliata:
#    "5" nascosto come [CODICI] invece che [INDIRIZZO] non esce comunque dal computer.
dati_veri = [v != "O" for v in vere]
print(f"\nParole con dati personali nascoste, con qualsiasi categoria (su {sum(dati_veri)}):")
for nome, date in risposte.items():
    nascosti = sum(d != "O" for d, e_dato in zip(date, dati_veri) if e_dato)
    print(f"  {nome}: {nascosti} ({nascosti / sum(dati_veri):.0%})")

# 4. Falsi allarmi: parole normali ("O") che il metodo avrebbe nascosto.
#    Contiamo a parte le 7 frasi senza nessun dato personale.
senza_dati = parole["id"].isin(frasi.loc[frasi["dati_personali"] == "(nessuno)", "id"])
print(f"\nParole normali nascoste per errore (su {vere.count('O')} parole normali):")
for nome, date in risposte.items():
    errori = [v == "O" and d != "O" for v, d in zip(vere, date)]
    nelle_frasi_senza_dati = sum(e for e, s in zip(errori, senza_dati) if s)
    print(f"  {nome}: {sum(errori)}, di cui {nelle_frasi_senza_dati} nelle 7 frasi senza dati")

# 5. Le parole che l'app (Regole + MLP) sbaglia, per capire dove.
print("\nErrori di Regole + MLP:")
for (id_frase, parola, vera), data in zip(parole[["id", "parola", "etichetta"]].values, risposte["Regole + MLP"]):
    if vera != data:
        print(f"  frase {id_frase}: '{parola}' è {vera}, il metodo dice {data}")

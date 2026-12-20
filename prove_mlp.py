# Passo 3c: prove sull'MLP. Cambiamo una impostazione alla volta e guardiamo cosa succede.
# Si esegue con:  python prove_mlp.py  (dopo python dati.py). Ci vuole qualche minuto per prova.
# Stessi dati e stessa divisione di modelli.py e perceptron.py.

import time

import joblib
import pandas as pd
from sklearn.metrics import f1_score
from sklearn.neural_network import MLPClassifier

X_train, X_test, y_train, y_test = joblib.load("data/dati_pronti.joblib")

# Partiamo dal modello di modelli.py: 20 neuroni, 10 epoche, batch da 200 parole
# (200 è il valore che scikit-learn usa se non scriviamo niente).
# Ogni prova cambia UNA sola cosa rispetto a questa base, così sappiamo cosa ha fatto la differenza.
#   neuroni: quanti neuroni ha lo strato nascosto (più neuroni = modello più "potente", ma più lento)
#   epoche:  quante volte il modello rilegge tutte le parole di allenamento
#   batch:   ogni quante parole il modello corregge i suoi pesi
PROVE = [
    # (neuroni, epoche, batch)
    (20, 10, 200),   # la base, uguale a modelli.py
    (10, 10, 200),   # meno neuroni
    (50, 10, 200),   # più neuroni
    (20, 5, 200),    # meno epoche
    (20, 20, 200),   # più epoche
    (20, 10, 50),    # batch piccolo: corregge i pesi più spesso
    (20, 10, 1000),  # batch grande: corregge i pesi più di rado
]

risultati = []
for neuroni, epoche, batch in PROVE:
    print(f"Prova: {neuroni} neuroni, {epoche} epoche, batch {batch}...")
    inizio = time.time()
    modello = MLPClassifier(hidden_layer_sizes=(neuroni,), max_iter=epoche,
                            batch_size=batch, random_state=42)
    modello.fit(X_train, y_train)
    previsti = modello.predict(X_test)
    risultati.append({
        "neuroni": neuroni,
        "epoche": epoche,
        "batch": batch,
        # F1 medio sulle 8 categorie: ogni categoria conta uguale, anche le più rare.
        "F1 medio": round(f1_score(y_test, previsti, average="macro"), 3),
        # F1 dei telefoni, il punto debole del Perceptron.
        "F1 telefono": round(f1_score(y_test, previsti, labels=["TELEFONO"], average="macro"), 3),
        "secondi": round(time.time() - inizio),
    })

tabella = pd.DataFrame(risultati)
print(tabella.to_string(index=False))
tabella.to_csv("risultati_prove_mlp.csv", index=False)
print("Salvato risultati_prove_mlp.csv")

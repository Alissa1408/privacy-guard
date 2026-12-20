# Passo 3d: analisi degli errori dell'MLP. Non basta sapere QUANTO sbaglia: vogliamo vedere DOVE sbaglia.
# Si esegue con:  python errori_mlp.py  (dopo python dati.py)

import joblib
import matplotlib.pyplot as plt   # per disegnare grafici
import pandas as pd
from sklearn.neural_network import MLPClassifier

X_train, X_test, y_train, y_test = joblib.load("data/dati_pronti.joblib")

# Le impostazioni migliori trovate con prove_mlp.py (F1 medio 0,852: la migliore delle 7 prove).
NEURONI, EPOCHE, BATCH = 20, 10, 50

modello = MLPClassifier(hidden_layer_sizes=(NEURONI,), max_iter=EPOCHE,
                        batch_size=BATCH, random_state=42)
modello.fit(X_train, y_train)
previsti = modello.predict(X_test)

# Matrice di confusione: righe = categoria vera, colonne = categoria data dal modello.
# Sulla diagonale ci sono le risposte giuste, fuori dalla diagonale gli errori.
# Es. riga TELEFONO, colonna O = telefoni che il modello ha lasciato passare come parole normali.
print(pd.crosstab(pd.Series(list(y_test), name="vera"),
                  pd.Series(list(previsti), name="data dal modello")))

# Curva della loss: quanto sbaglia il modello sui dati di allenamento, epoca dopo epoca.
# scikit-learn la salva da solo in modello.loss_curve_ (un numero per ogni epoca).
# Se la curva scende e poi si appiattisce, altre epoche servirebbero a poco.
plt.plot(range(1, len(modello.loss_curve_) + 1), modello.loss_curve_, marker="o")
plt.xlabel("epoca")
plt.ylabel("loss (errore sui dati di allenamento)")
plt.title("MLP: loss per epoca")
plt.savefig("curva_loss.png")
print("Salvato curva_loss.png")

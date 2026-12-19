# Passo 3: allenare il modello sulle parole preparate da dati.py.
# Si esegue con:  python modelli.py  (dopo python dati.py)

import joblib
from sklearn.metrics import classification_report
from sklearn.neural_network import MLPClassifier

X_train, X_test, y_train, y_test = joblib.load("data/dati_pronti.joblib")

# MLP: uno strato nascosto da 20 neuroni, 10 passate sui dati (epoche).
modello = MLPClassifier(hidden_layer_sizes=(20,), max_iter=10, random_state=42)
modello.fit(X_train, y_train)

# Precisione, richiamo e F1 per ogni categoria, sulle frasi di test.
print(classification_report(y_test, modello.predict(X_test)))

joblib.dump(modello, "modello.joblib")
print("Salvato modello.joblib")

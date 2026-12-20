# Passo 3b: il Perceptron, il modello più semplice, da confrontare con le regole e con l'MLP.
# Si esegue con:  python perceptron.py  (dopo python dati.py)
# Usa gli stessi dati e la stessa divisione di modelli.py: 4.800 frasi per allenare, 1.200 per il test.

import joblib
from sklearn.linear_model import Perceptron
from sklearn.metrics import classification_report

# Le parole già trasformate in numeri da dati.py.
X_train, X_test, y_train, y_test = joblib.load("data/dati_pronti.joblib")


def indici_a_32_bit(X):
    # X è una matrice "sparsa": salva solo le celle diverse da 0 e, per ognuna, la sua posizione.
    # Con la versione di scipy dell'ambiente le posizioni sono numeri a 64 bit, ma il Perceptron
    # di scikit-learn accetta solo numeri a 32 bit (l'MLP invece li accetta entrambi).
    # Le nostre posizioni arrivano al massimo a qualche milione, ben sotto il limite dei
    # 32 bit (circa 2 miliardi), quindi la conversione non cambia nessun dato.
    X.indices = X.indices.astype("int32")
    X.indptr = X.indptr.astype("int32")
    return X


X_train = indici_a_32_bit(X_train)
X_test = indici_a_32_bit(X_test)

# Il Perceptron è un solo neurone senza strati nascosti: per ogni parola fa una somma
# pesata dei numeri che la descrivono e, se la somma supera zero, dice "sì".
# Abbiamo 8 categorie (NOME, EMAIL, ..., O), quindi scikit-learn crea 8 Perceptron,
# uno per categoria, e sceglie quella con la somma più alta.
# Allenamento: quando sbaglia una parola, sposta i pesi un po' verso la risposta giusta.
# max_iter=10: 10 passate sui dati (epoche), come l'MLP di modelli.py.
perceptron = Perceptron(max_iter=10, random_state=42)
perceptron.fit(X_train, y_train)

# Precisione, richiamo e F1 per ogni categoria, sulle frasi di test.
print(classification_report(y_test, perceptron.predict(X_test)))

joblib.dump(perceptron, "perceptron.joblib")
print("Salvato perceptron.joblib")

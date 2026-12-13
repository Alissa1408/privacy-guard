import re
import joblib
import streamlit as st

modello = joblib.load("modello.joblib")
vettorizzatore = joblib.load("vettorizzatore.joblib")

regole = {
    "email": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "telefono": r"(?:\+39\s?)?3\d{2}\s?\d{6,7}",
    "codice fiscale": r"\b[A-Z]{6}\d{2}[A-Z]\d{2}[A-Z]\d{3}[A-Z]\b",
    "IBAN": r"\bIT\d{2}[A-Z]\d{10}[0-9A-Z]{12}\b",
}

def caratteristiche(parole, i):
    parola = parole[i]
    return {
        "parola": parola,
        "lunghezza": len(parola),
        "ha_numeri": any(c.isdigit() for c in parola),
        "solo_numeri": parola.isdigit(),
        "ha_chiocciola": "@" in parola,
        "ha_punto": "." in parola,
        "finale": parola[-3:],
        "parola_prima": parole[i - 1] if i > 0 else "<inizio>",
        "parola_dopo": parole[i + 1] if i < len(parole) - 1 else "<fine>",
    }

st.title("Privacy Guard")
st.write("Controlla il tuo testo prima di inviarlo a un sistema di AI.")

testo = st.text_area("Incolla qui il testo")
soglia = st.slider("Soglia di sicurezza del modello", 0.5, 0.99, 0.8)

if st.button("Controlla"):
    parole = re.findall(r"\S+@\S+|\w+|[^\w\s]", testo.lower())
    if parole:
        indizi = [caratteristiche(parole, i) for i in range(len(parole))]
        probabilita = modello.predict_proba(vettorizzatore.transform(indizi))[:, 1]
        risultati = probabilita >= soglia
        evidenziato = " ".join(f":red-background[{p}]" if r else p for p, r in zip(parole, risultati))
        st.subheader("Parole sospette secondo il modello")
        st.markdown(evidenziato)

    st.subheader("Dati trovati dalle regole")
    trovati = False
    for tipo, schema in regole.items():
        for valore in re.findall(schema, testo, flags=re.IGNORECASE):
            st.warning(f"{tipo}: {valore}")
            trovati = True
    if not trovati:
        st.success("Nessun dato con formato fisso trovato.")
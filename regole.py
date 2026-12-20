# Passo 2: regole fisse per i dati che hanno sempre lo stesso formato.

import re

# Indirizzo: tipo di strada + nome + numero civico, es. "via Garibaldi 12", "piazza Duomo 3/A".
# (?-i:...) vuol dire "qui conta la maiuscola", anche se le regole ignorano maiuscole e minuscole:
# così "via Garibaldi 12" è un indirizzo, ma "il corso dura 3 anni" no.
VIA = (
    r"\b(?:via|viale|piazza|corso|largo|vicolo)"   # il tipo di strada
    r"(?:\s+(?:di|dei|del|della|delle|degli))?"     # eventuale "dei", "della"... ("via dei Mille")
    r"(?:\s+(?-i:[A-Z])[\w']*)+"                    # una o più parole con la maiuscola ("Vittorio Emanuele II")
    r",?\s+(?:n\.\s*)?\d+(?:/[A-Z])?\b"            # il numero civico: "12", "n. 12", "3/A"
)

# Città principali: le segnaliamo solo dopo "a" o "in" ("abito a Torino", "in Milano").
CITTA = ["Torino", "Milano", "Roma", "Napoli", "Genova", "Bologna", "Firenze", "Venezia",
         "Verona", "Padova", "Trieste", "Bari", "Palermo", "Catania", "Cagliari"]
# (?<=...) guarda la parola prima senza includerla nel dato: "a Torino" diventa "a [INDIRIZZO]".
IN_CITTA = r"(?:(?<=\ba\s)|(?<=\bin\s))(?-i:" + "|".join(CITTA) + r")\b"

# Telefono.
# (?<!\d) e (?!\d) vogliono dire "nessuna cifra subito prima / subito dopo":
# così non prendiamo un pezzo di un numero più lungo (un codice d'ordine, un IBAN...).
# È lo stesso lavoro di \b, ma \b non funziona davanti a "+39".
# Prefisso internazionale facoltativo: "+39" o "0039", eventualmente seguito da uno spazio.
PREFISSO = r"(?:(?:\+|00)39\s?)?"
# Cellulare: 3 + altre 9 cifre. Tra una cifra e l'altra può esserci UN separatore
# (spazio, punto o trattino): vanno bene "3339876543", "333 9876543", "333-987-6543", "333.987.6543".
CELLULARE = r"(?<!\d)" + PREFISSO + r"3\d{2}(?:[\s.-]?\d){7}(?!\d)"
# Fisso: inizia con 0. Un numero che inizia con 0 da solo potrebbe essere qualsiasi cosa,
# quindi lo prendiamo solo se:
# 1) è scritto a pezzi, prefisso + separatore + resto ("02 12345678", "011/1234567", "06 1234 5678");
FISSO_A_PEZZI = r"(?<!\d)" + PREFISSO + r"0\d{1,3}[\s./-]\d{3,4}[\s.-]?\d{2,4}(?!\d)"
# 2) ha davanti "tel", "tel.", "telefono" o "al" ("chiamami al 0212345678").
#    Come per le città, (?<=...) guarda la parola prima senza includerla nel dato.
FISSO_DOPO_PAROLA = (
    r"(?:(?<=\btel\s)|(?<=\btel\.\s)|(?<=\btelefono\s)|(?<=\bal\s))"
    r"0\d{5,10}(?!\d)"
)
TELEFONO = CELLULARE + "|" + FISSO_A_PEZZI + "|" + FISSO_DOPO_PAROLA

# Codice fiscale: 6 lettere (cognome e nome), anno, mese, giorno, comune, lettera di controllo.
# Omocodia: se due persone avrebbero lo stesso codice, alcune cifre diventano lettere
# (0=L, 1=M, 2=N, 3=P, 4=Q, 5=R, 6=S, 7=T, 8=U, 9=V). Per questo dove ci aspettiamo
# una cifra accettiamo anche una di queste lettere.
CIFRA = r"[0-9LMNPQRSTUV]"
CODICE_FISCALE = r"\b[A-Z]{6}" + CIFRA + r"{2}[A-Z]" + CIFRA + r"{2}[A-Z]" + CIFRA + r"{3}[A-Z]\b"
# IBAN italiano: IT + 2 cifre + 1 lettera + 10 cifre + 12 lettere o cifre (27 caratteri in tutto).
# Si può scrivere attaccato o a gruppi di 4 ("IT60 X054 2811 1010 0000 0123 456"):
# \s? davanti a un carattere vuol dire "eventualmente uno spazio prima".
IBAN = r"\bIT\d{2}\s?[A-Z](?:\s?\d){10}(?:\s?[0-9A-Z]){12}\b"

# Ogni regola è un'espressione regolare con la categoria che le dà.
REGOLE = {
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.]*\w",
    "TELEFONO": TELEFONO,
    "CODICI": CODICE_FISCALE + "|" + IBAN,
    "INDIRIZZO": VIA + "|" + IN_CITTA,  # "|" vuol dire "oppure": una via o una città
}


def trova_con_regole(testo):
    # Restituisce i dati trovati come (inizio, fine, categoria).
    candidati = []
    for categoria, schema in REGOLE.items():
        for m in re.finditer(schema, testo, flags=re.IGNORECASE):
            candidati.append((m.start(), m.end(), categoria))

    # Sovrapposizioni: due regole possono prendere lo stesso pezzo di testo
    # (es. un numero dentro un'email). Vince il dato più lungo.
    candidati.sort(key=lambda d: d[1] - d[0], reverse=True)  # dal più lungo al più corto
    trovati = []
    for inizio, fine, categoria in candidati:
        # Lo teniamo solo se finisce prima o comincia dopo tutti quelli già tenuti.
        if all(fine <= i or inizio >= f for i, f, _ in trovati):
            trovati.append((inizio, fine, categoria))
    trovati.sort()  # di nuovo nell'ordine del testo
    return trovati

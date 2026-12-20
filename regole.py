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
# Due "pezzi" che useremo spesso, con un nome per leggerli meglio:
# NO_CIFRA_PRIMA e NO_CIFRA_DOPO vogliono dire "nessuna cifra subito prima / subito dopo".
# Così non prendiamo un pezzo di un numero più lungo (un codice d'ordine, un IBAN...).
NO_CIFRA_PRIMA = r"(?<!\d)"
NO_CIFRA_DOPO = r"(?!\d)"
# Prefisso facoltativo: "+39" o "0039", eventualmente seguito da uno spazio. Il "?" finale = facoltativo.
PREFISSO = r"((\+|00)39 ?)?"
# Separatore facoltativo tra i gruppi di cifre: uno spazio, un punto o un trattino.
SEP = r"[ .-]?"
# Cellulare: 3 cifre che iniziano con 3, poi 3 cifre, poi 4 cifre (10 cifre in tutto).
# Vanno bene "3339876543", "333 9876543", "333-987-6543", "333.987.6543".
CELLULARE = NO_CIFRA_PRIMA + PREFISSO + r"3\d\d" + SEP + r"\d{3}" + SEP + r"\d{4}" + NO_CIFRA_DOPO
# Fisso: inizia con 0. Lo prendiamo solo se è scritto a pezzi ("02 12345678", "011/1234567"),
# perché un numero attaccato che inizia con 0 potrebbe essere qualsiasi cosa.
FISSO = NO_CIFRA_PRIMA + PREFISSO + r"0\d{1,3}[ ./-]\d{3,4}" + SEP + r"\d{2,4}" + NO_CIFRA_DOPO
TELEFONO = CELLULARE + "|" + FISSO

# Codice fiscale: 6 lettere (cognome e nome), 2 cifre (anno), 1 lettera (mese),
# 2 cifre (giorno), 1 lettera + 3 cifre (comune), 1 lettera di controllo. Es. RSSMRA85T10A562S.
CODICE_FISCALE = r"\b[A-Z]{6}\d{2}[A-Z]\d{2}[A-Z]\d{3}[A-Z]\b"
# IBAN italiano: IT + 2 cifre, poi 5 gruppi da 4 caratteri, poi 3 caratteri (27 in tutto).
# Tra un gruppo e l'altro lo spazio è facoltativo, così va bene sia attaccato
# sia scritto a gruppi ("IT60 X054 2811 1010 0000 0123 456").
IBAN = r"\bIT\d{2}( ?[0-9A-Z]{4}){5} ?[0-9A-Z]{3}\b"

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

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

# Ogni regola è un'espressione regolare con la categoria che le dà.
REGOLE = {
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.]*\w",
    "TELEFONO": r"(?:\+39\s?)?3\d{2}\s?\d{6,7}",
    "CODICI": r"\b[A-Z]{6}\d{2}[A-Z]\d{2}[A-Z]\d{3}[A-Z]\b|\bIT\d{2}[A-Z]\d{10}[0-9A-Z]{12}\b",
    "INDIRIZZO": VIA + "|" + IN_CITTA,  # "|" vuol dire "oppure": una via o una città
}


def trova_con_regole(testo):
    # Restituisce i dati trovati come (inizio, fine, categoria).
    trovati = []
    for categoria, schema in REGOLE.items():
        for m in re.finditer(schema, testo, flags=re.IGNORECASE):
            trovati.append((m.start(), m.end(), categoria))
    return trovati

# Test delle regole fisse. Si lanciano con:  pytest
# Ogni test scrive una frase e controlla cosa trova trova_con_regole.

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))  # per trovare regole.py nella cartella sopra

from regole import trova_con_regole


def dati(testo, categoria):
    # Restituisce i pezzi di testo trovati per una categoria, es. ["333 9876543"].
    return [testo[i:f] for i, f, c in trova_con_regole(testo) if c == categoria]


# --- TELEFONO: casi che vanno trovati ---

def test_cellulare_come_nella_demo():
    testo = "Potete richiamarmi al 333 9876543 o scrivermi"
    assert dati(testo, "TELEFONO") == ["333 9876543"]


def test_cellulare_scritto_in_modi_diversi():
    for numero in ["3339876543", "333 987 6543", "333-987-6543", "333.987.6543",
                   "+39 3339876543", "+393339876543", "0039 333 9876543"]:
        assert dati("il mio numero è " + numero + ".", "TELEFONO") == [numero]


def test_fisso_scritto_a_pezzi():
    for numero in ["02 12345678", "011/1234567", "06 1234 5678", "+39 02 12345678"]:
        assert dati("ufficio: " + numero, "TELEFONO") == [numero]


def test_limite_fisso_attaccato_non_riconosciuto():
    # Limite noto, scelto per tenere le regole semplici: un fisso scritto tutto attaccato
    # non lo prendiamo, perché potrebbe essere un numero d'ordine o una pratica.
    assert dati("tel. 0212345678", "TELEFONO") == []


# --- TELEFONO: falsi positivi da evitare ---

def test_importi_non_sono_telefoni():
    for testo in ["Il totale è di 3.500.000,00 euro", "costa € 350.000",
                  "fatturato di 333.333.333 euro", "pagati 1.234,50 €"]:
        assert dati(testo, "TELEFONO") == []


def test_date_e_orari_non_sono_telefoni():
    for testo in ["nato il 03/12/1990", "scadenza 2024-03-12", "il 30.12.2024 alle 10:30",
                  "dal 01/01/2024 al 31/12/2024"]:
        assert dati(testo, "TELEFONO") == []


def test_numeri_ordine_non_sono_telefoni():
    for testo in ["ordine n. 2024/3381234", "codice ordine 12333987654321",
                  "pratica 0012345", "ordine 0212345678"]:
        assert dati(testo, "TELEFONO") == []


def test_cellulare_dentro_numero_piu_lungo():
    # 13 cifre: non è un cellulare anche se contiene "3339876543".
    assert dati("spedizione 1233398765430", "TELEFONO") == []


# --- EMAIL ---

def test_email():
    testo = "scrivermi a giulia.rossi@libero.it. Cordiali saluti"
    assert dati(testo, "EMAIL") == ["giulia.rossi@libero.it"]


# --- CODICE FISCALE ---

def test_codice_fiscale():
    assert dati("CF: RSSMRA85T10A562S", "CODICI") == ["RSSMRA85T10A562S"]


def test_codice_fiscale_minuscolo():
    assert dati("cf rssmra85t10a562s", "CODICI") == ["rssmra85t10a562s"]


def test_limite_codice_fiscale_omocodico_non_riconosciuto():
    # Limite noto, scelto per tenere le regole semplici: i rari codici "omocodici",
    # con alcune cifre trasformate in lettere (5->R, 0->L, 2->N), non li riconosciamo.
    assert dati("CF: RSSMRA8RT1LA56NM", "CODICI") == []


def test_parola_normale_non_e_codice_fiscale():
    assert dati("una frase precipitevolissimevolmente lunga", "CODICI") == []


# --- IBAN ---

def test_iban_attaccato():
    iban = "IT60X0542811101000000123456"
    assert dati("IBAN " + iban, "CODICI") == [iban]


def test_iban_a_gruppi_di_4():
    iban = "IT60 X054 2811 1010 0000 0123 456"
    assert dati("bonifico su " + iban + " grazie", "CODICI") == [iban]


def test_frase_con_it_non_e_iban():
    assert dati("it24 ore su sette giorni la settimana per tutti", "CODICI") == []


# --- SOVRAPPOSIZIONI ---

def test_numero_dentro_email_vince_email():
    testo = "scrivi a mario3339876543@gmail.com"
    assert trova_con_regole(testo) == [(9, 34, "EMAIL")]


def test_iban_non_produce_anche_un_telefono():
    testo = "IBAN IT60 X054 2811 1010 0000 0123 456"
    assert [c for _, _, c in trova_con_regole(testo)] == ["CODICI"]


def test_risultati_in_ordine_di_testo():
    testo = "Mario, 333 9876543, mario@gmail.com, via Roma 1"
    categorie = [c for _, _, c in trova_con_regole(testo)]
    assert categorie == ["TELEFONO", "EMAIL", "INDIRIZZO"]

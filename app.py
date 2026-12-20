# Passo 4: l'app. Si avvia con:  streamlit run app.py

import html
import re

import joblib
import streamlit as st
from docx import Document      # libreria python-docx, per leggere i file Word
from pypdf import PdfReader    # libreria pypdf, per leggere i PDF

from dati import caratteristiche, dividi_in_parole
from regole import trova_con_regole

# Un colore per ogni categoria, usato per evidenziare il testo.
COLORI = {
    "NOME": "#FFD6A5", "EMAIL": "#CAFFBF", "TELEFONO": "#9BF6FF", "INDIRIZZO": "#BDB2FF",
    "DATA": "#FFC6FF", "CODICI": "#FFADAD", "DATI_WEB": "#E9EDC9",
}

# Esempi di cosa c'è in ogni categoria, mostrati in grigio nella barra laterale.
SPIEGAZIONI = {
    "NOME": "nomi, cognomi, username",
    "EMAIL": "indirizzi email",
    "TELEFONO": "numeri di telefono",
    "INDIRIZZO": "via, città, CAP",
    "DATA": "date, data di nascita",
    "CODICI": "codice fiscale, IBAN, carta di credito, PIN, password, targa",
    "DATI_WEB": "indirizzo IP, link, indirizzo MAC",
}

# Il modello è stato allenato con i nomi vecchi "CODICE" e "WEB". Invece di
# riallenarlo, rinominiamo le categorie con nomi più chiari per chi usa l'app.
# La conversione avviene in un solo punto (funzione nomi_nuovi), per tutto
# quello che esce dal modello e dalle regole.
NUOVI_NOMI = {"CODICE": "CODICI", "WEB": "DATI_WEB"}

# Esempi cliccabili: casi in cui si chiede aiuto all'AI su un testo con dati personali.
# Tutti i dati sono inventati.
ESEMPI = {
    "Bozza da correggere": "Ciao Laura, ti giro i dati del cliente nuovo perche domani non ci sono: "
                           "si chiama Marco Esposito, il suo cellulare e 347 1234567 e la mail "
                           "marco.esposito@gmail.com. Chiamalo tu in mattinata x confermare l'apuntamento.",
    "Email di un cliente a cui rispondere": "Buongiorno, ho ricevuto la fattura di novembre ma l'importo è "
                                            "più alto del solito. Potete ricontrollarla? Potete richiamarmi "
                                            "al 333 9876543 o scrivermi a giulia.rossi@libero.it. "
                                            "Cordiali saluti, Giulia Rossi",
    "Contratto da riassumere": "Con la presente scrittura privata la signora Lucia Ferrari, codice fiscale "
                               "FRRLCU78A41L219M, residente in via Garibaldi 12 a Torino, concede in locazione "
                               "l'appartamento al signor Paolo Bianchi a partire dal 01/02/2025, "
                               "per la durata di quattro anni.",
    "Frase normale": "Domani andiamo al mare con gli amici e poi mangiamo una pizza.",
}

# Finte risposte di ChatGPT, una per esempio, per la demo di "Rimetti i dati veri".
# Sono testi nuovi (riscritti, risposte, riassunti) che usano solo le etichette
# numerate che l'app produce davvero per quell'esempio. L'ordine può cambiare:
# nel contratto [NOME_2] viene prima di [NOME_1].
RISPOSTE_ESEMPIO = {
    "Bozza da correggere": "Gentile [NOME_1], ti inoltro i recapiti del nuovo cliente, poiché domani sarò assente. "
                           "Si tratta del signor [NOME_2], raggiungibile al numero [TELEFONO_1] o all'indirizzo "
                           "[EMAIL_1]. Ti chiederei di contattarlo in mattinata per confermare l'appuntamento. Grazie.",
    "Email di un cliente a cui rispondere": "Gentile [NOME_1], la ringraziamo per la segnalazione. Stiamo ricontrollando "
                                            "la fattura di novembre e la richiameremo entro due giorni al numero "
                                            "[TELEFONO_1]; le invieremo anche un riepilogo scritto a [EMAIL_1]. "
                                            "Cordiali saluti, il Servizio Clienti.",
    "Contratto da riassumere": "Riassunto: [NOME_2] prende in affitto da [NOME_1] (codice fiscale [CODICI_1]) "
                               "l'appartamento in [INDIRIZZO_1] a [INDIRIZZO_2].\n"
                               "Il contratto dura quattro anni a partire dal [DATA_1].",
}

# Stile dei riquadri colorati (CSS): angoli arrotondati e categoria scritta in piccolo.
STILE = """<style>
mark { padding: 2px 6px; border-radius: 6px; }
mark b { font-size: 0.7em; opacity: 0.6; margin-left: 4px; }
</style>"""


@st.cache_resource  # carica i file una volta sola, non a ogni clic
def carica_modello():
    return joblib.load("modello.joblib"), joblib.load("vettorizzatore.joblib")


@st.cache_resource
def carica_perceptron():
    return joblib.load("perceptron.joblib")


def trova_con_perceptron(testo):
    # Come trova_con_modello, ma con il Perceptron. Il Perceptron non dà probabilità,
    # quindi niente soglia: per ogni parola dice direttamente la categoria.
    _, vettorizzatore = carica_modello()
    parole = dividi_in_parole(testo)
    if not parole:
        return []
    solo_parole = [p for p, _, _ in parole]
    indizi = [caratteristiche(solo_parole, i) for i in range(len(solo_parole))]
    categorie = carica_perceptron().predict(vettorizzatore.transform(indizi))
    # Teniamo solo le parole a cui il Perceptron NON ha dato "O" (parola normale).
    return [(inizio, fine, str(c)) for (_, inizio, fine), c in zip(parole, categorie) if c != "O"]


def trova_con_modello(testo, soglia):
    # Restituisce i dati trovati dal modello come (inizio, fine, categoria).
    modello, vettorizzatore = carica_modello()
    parole = dividi_in_parole(testo)
    if not parole:
        return []
    solo_parole = [p for p, _, _ in parole]
    indizi = [caratteristiche(solo_parole, i) for i in range(len(solo_parole))]
    probabilita = modello.predict_proba(vettorizzatore.transform(indizi))
    colonna_o = list(modello.classes_).index("O")
    trovati = []
    for (parola, inizio, fine), riga in zip(parole, probabilita):
        if 1 - riga[colonna_o] >= soglia:  # probabilità che NON sia una parola normale
            riga[colonna_o] = 0  # togliamo "O" e prendiamo la categoria più probabile
            trovati.append((inizio, fine, str(modello.classes_[riga.argmax()])))
    return trovati


def nomi_nuovi(trovati):
    # Unico punto in cui le etichette vecchie diventano nuove: "CODICE" -> "CODICI",
    # "WEB" -> "DATI_WEB". Le altre categorie (NOME, EMAIL...) restano uguali.
    return [(inizio, fine, NUOVI_NOMI.get(categoria, categoria)) for inizio, fine, categoria in trovati]


def precedenza_alle_regole(dal_modello, dalle_regole):
    # Le regole sono più sicure del modello: se una parola del modello cade
    # dentro un dato trovato da una regola, la scartiamo. Così in "a Torino"
    # la regola dice INDIRIZZO e il modello non può trasformarlo in [NOME].
    tenuti = []
    for inizio, fine, categoria in dal_modello:
        coperta = any(inizio < r_fine and fine > r_inizio for r_inizio, r_fine, _ in dalle_regole)
        if not coperta:
            tenuti.append((inizio, fine, categoria))
    return tenuti + dalle_regole


def unisci(testo, trovati):
    # Mette in ordine i dati e unisce quelli vicini della stessa categoria:
    # "Giulia" + "Rossi" diventano un solo [NOME]. Se due dati si sovrappongono
    # vince il più lungo, così una regola copre le parole che contiene.
    risultato = []
    for inizio, fine, categoria in sorted(trovati, key=lambda d: (d[0], -d[1])):
        if risultato and inizio < risultato[-1][1]:
            continue
        if risultato and categoria == risultato[-1][2] and testo[risultato[-1][1]:inizio].strip() == "":
            risultato[-1] = (risultato[-1][0], fine, categoria)
        else:
            risultato.append((inizio, fine, categoria))
    return risultato


def numera(testo, dati):
    # Dà a ogni dato un'etichetta numerata per categoria: NOME_1, NOME_2, CODICI_1...
    # Lo stesso dato ripetuto prende la stessa etichetta: se "Laura" compare due
    # volte, è [NOME_1] tutte e due le volte.
    gia_visti = {}   # (categoria, dato) -> etichetta, es. ("NOME", "Laura") -> "NOME_1"
    contatori = {}   # quante etichette diverse per categoria, es. {"NOME": 2}
    risultato = []
    for inizio, fine, categoria in dati:
        chiave = (categoria, testo[inizio:fine])
        if chiave not in gia_visti:
            contatori[categoria] = contatori.get(categoria, 0) + 1
            gia_visti[chiave] = f"{categoria}_{contatori[categoria]}"
        risultato.append((inizio, fine, categoria, gia_visti[chiave]))
    return risultato


def sostituisci(testo, dati, colorato):
    # Ricostruisce il testo pezzo per pezzo. dati contiene (inizio, fine, categoria, etichetta).
    # Con colorato=True ogni dato diventa un riquadro colorato (HTML),
    # altrimenti diventa la sua etichetta, es. [NOME_1].
    pezzi, ultimo = [], 0
    for inizio, fine, categoria, etichetta in dati:
        prima, dato = testo[ultimo:inizio], testo[inizio:fine]
        if colorato:
            pezzi.append(html.escape(prima))
            pezzi.append(f'<mark style="background:{COLORI[categoria]}">{html.escape(dato)}<b>{etichetta}</b></mark>')
        else:
            pezzi.append(prima + f"[{etichetta}]")
        ultimo = fine
    resto = testo[ultimo:]
    pezzi.append(html.escape(resto) if colorato else resto)
    return "".join(pezzi)


def rimetti_dati(risposta, mappa):
    # Fa il contrario di sostituisci: nella risposta dell'AI ogni etichetta torna
    # il suo dato vero. mappa dice quale dato c'è dietro ogni etichetta, es.
    # {"NOME_1": "Laura", "NOME_2": "Marco Esposito", "TELEFONO_1": "347 1234567"}.
    # Ogni etichetta ha il suo dato, quindi l'ordine nella risposta non conta.
    # Restituisce il testo e la lista delle etichette che non conosciamo.
    sconosciute = []

    def dato_vero(trovata):
        # Viene chiamata per ogni [qualcosa] trovato nella risposta.
        # Lo scriviamo come le nostre etichette: "nome 1" -> "NOME_1".
        etichetta = trovata.group(1).strip().upper().replace(" ", "_")
        if etichetta in mappa:
            return mappa[etichetta]
        if trovata.group(0) not in sconosciute:
            sconosciute.append(trovata.group(0))   # es. "[CODICE FISCALE]": la segnaliamo
        return trovata.group(0)                    # e la lasciamo com'è

    # [^\[\]\n]{1,40} = da 1 a 40 caratteri qualsiasi, tranne parentesi quadre e "a capo":
    # così troviamo anche etichette inventate dall'AI, come [CITTÀ].
    testo = re.sub(r"\[([^\[\]\n]{1,40})\]", dato_vero, risposta)
    return testo, sconosciute


def leggi_file(file):
    # Restituisce il testo del file caricato, oppure None se non si riesce a leggerlo.
    # file.name è il nome del file (es. "contratto.pdf"), file.getvalue() il suo contenuto.
    nome = file.name.lower()
    try:
        if nome.endswith(".txt"):
            # Un .txt sono solo byte: decode li trasforma in testo (codifica UTF-8).
            return file.getvalue().decode("utf-8")
        if nome.endswith(".docx"):
            # Un file Word è fatto di paragrafi: li uniamo andando a capo dopo ognuno.
            documento = Document(file)
            return "\n".join(paragrafo.text for paragrafo in documento.paragraphs)
        if nome.endswith(".pdf"):
            # Prendiamo il testo pagina per pagina. extract_text() dà "" (o None)
            # quando la pagina è un'immagine, per esempio un documento scansionato.
            pdf = PdfReader(file)
            return "\n".join(pagina.extract_text() or "" for pagina in pdf.pages)
    except Exception:
        # File rovinato, protetto da password o non in UTF-8: non lo leggiamo.
        return None
    return None


def incolla_risposta_esempio():
    # Viene chiamata dal pulsante "Prova con una risposta di esempio dell'AI": mette
    # la finta risposta dell'esempio controllato nell'area della risposta,
    # come se l'avessimo incollata noi da ChatGPT.
    st.session_state["risposta"] = RISPOSTE_ESEMPIO.get(st.session_state.get("esempio"), "")


# ---------------- Pagina ----------------
st.set_page_config(page_title="Privacy Guard", page_icon="🛡️", layout="wide")
st.markdown(STILE, unsafe_allow_html=True)

st.title("🛡️ Privacy Guard")
st.caption("Controlla il testo prima di incollarlo in ChatGPT o in un'altra AI: "
           "i dati personali vengono sostituiti da etichette come [NOME_1] o [TELEFONO_1].")
# Riquadro azzurro che spiega quando usare l'app e i tre passi.
# "\n\n" va a capo; le righe che iniziano con "1." diventano un elenco numerato.
st.info("Usala prima di chiedere a ChatGPT di correggere, riassumere, tradurre o rispondere "
        "a un testo con dati personali.\n\n"
        "1. Incolla il testo (o carica un file) e premi **Controlla**.\n"
        "2. Copia la versione anonima e mandala all'AI.\n"
        "3. Incolla la risposta dell'AI in **Rimetti i dati veri** per riavere nomi e numeri originali.")

with st.sidebar:
    st.header("Impostazioni")
    # Menu per confrontare i metodi sulla stessa frase. Il primo è quello normale dell'app.
    metodo = st.radio("Metodo", ["Regole + MLP", "Solo regole", "Solo Perceptron", "Solo MLP"],
                      help="Regole + MLP è quello consigliato. Gli altri servono per vedere "
                           "cosa trova ogni metodo da solo.")
    soglia = st.slider("Soglia del modello", 0.5, 0.99, 0.5,
                       help="Più è alta, meno parole vengono segnalate: meno falsi allarmi, ma più dati sfuggono.")
    st.subheader("Categorie")
    for nome, colore in COLORI.items():
        # L'etichetta colorata e, sotto (<br> = a capo), una riga piccola e grigia con gli esempi.
        # Stanno nello stesso st.markdown così restano attaccate.
        st.markdown(f'<mark style="background:{colore}">{nome}</mark><br>'
                    f'<small style="color:gray">{SPIEGAZIONI[nome]}</small>', unsafe_allow_html=True)

scelta = st.pills("Prova un esempio", list(ESEMPI))
file = st.file_uploader("Oppure carica un file", type=["txt", "docx", "pdf"])

# Cosa mettiamo nella casella di testo: il testo del file, se ne hai caricato uno,
# altrimenti l'esempio scelto (o niente).
testo_iniziale = ESEMPI.get(scelta, "")
if file is not None:
    testo_file = leggi_file(file)
    if testo_file is None:
        st.warning("Non riesco a leggere questo file. Controlla che non sia rovinato o protetto "
                   "da password; per un .txt, salvalo con codifica UTF-8.")
    elif not testo_file.strip():
        st.warning("Nel file non c'è testo da controllare. Forse è vuoto, oppure è un PDF fatto "
                   "di immagini (per esempio un documento scansionato): in quel caso copia il testo a mano.")
    else:
        testo_iniziale = testo_file
        st.caption("Il testo del file è nella casella qui sotto: controllalo e premi Controlla. "
                   "Per tornare agli esempi, togli il file con la X.")

testo = st.text_area("Il tuo testo", value=testo_iniziale, height=130,
                     placeholder="Incolla qui il testo che vuoi mandare all'AI...")
# st.button restituisce True solo nel giro in cui l'hai appena cliccato.
if st.button("Controlla", type="primary") and testo.strip():
    # 1) modello e regole cercano i dati; 2) le regole hanno la precedenza;
    # 3) i nomi vecchi diventano nuovi; 4) uniamo i pezzi vicini della stessa categoria.
    #    Con il menu "Metodo" si può usare anche un metodo solo, per confrontarli.
    if metodo == "Solo regole":
        trovati = trova_con_regole(testo)
    elif metodo == "Solo Perceptron":
        trovati = trova_con_perceptron(testo)
    elif metodo == "Solo MLP":
        trovati = trova_con_modello(testo, soglia)
    else:
        trovati = precedenza_alle_regole(trova_con_modello(testo, soglia), trova_con_regole(testo))
    dati = numera(testo, unisci(testo, nomi_nuovi(trovati)))  # 5) numeriamo le etichette
    # Salviamo tutto in session_state, la "memoria" dell'app che resta tra un clic e l'altro:
    st.session_state["testo_controllato"] = testo      # il testo che abbiamo controllato
    st.session_state["soglia_controllata"] = soglia    # con quale soglia
    st.session_state["metodo_controllato"] = metodo    # con quale metodo
    st.session_state["dati_numerati"] = dati           # (inizio, fine, categoria, etichetta)
    # etichetta -> dato vero, per la sezione "Rimetti i dati veri"
    st.session_state["mappa"] = {etichetta: testo[inizio:fine] for inizio, fine, _, etichetta in dati}
    # quale esempio abbiamo controllato (None se il testo è tuo o l'hai modificato)
    st.session_state["esempio"] = scelta if testo == ESEMPI.get(scelta) else None

# I risultati valgono solo se il testo (e la soglia) sono ancora quelli controllati.
# Se cambi esempio, modifichi il testo, sposti la soglia o cambi metodo, i vecchi risultati
# spariscono finché non premi di nuovo Controlla.
controllato = (testo.strip() != ""
               and testo == st.session_state.get("testo_controllato")
               and soglia == st.session_state.get("soglia_controllata")
               and metodo == st.session_state.get("metodo_controllato"))

if controllato:
    dati = st.session_state["dati_numerati"]
    if dati:
        st.warning(f"Trovati {len(st.session_state['mappa'])} dati personali. Controlla la versione anonima prima di inviarla.")
    else:
        st.success("Nessun dato personale trovato.")

    sinistra, destra = st.columns(2)
    with sinistra:
        st.subheader("Cosa abbiamo trovato")
        with st.container(border=True):
            st.markdown(sostituisci(testo, dati, colorato=True), unsafe_allow_html=True)
    with destra:
        st.subheader("Testo da inviare all'AI")
        anonimo = sostituisci(testo, dati, colorato=False)
        st.code(anonimo, language=None, wrap_lines=True)
        st.caption("Con l'icona in alto a destra nel riquadro copi il testo.")
        # Salva il testo anonimo in un file .txt nella cartella Download.
        st.download_button("Scarica la versione anonima", anonimo,
                           file_name="testo_anonimo.txt", mime="text/plain")
elif testo.strip():
    st.caption("Premi Controlla per vedere i dati trovati e la versione anonima.")

# ---------------- Rimetti i dati veri ----------------
st.divider()
st.subheader("Rimetti i dati veri")
st.markdown("Qui incolli la risposta che ti ha dato ChatGPT.")
st.caption("Ogni etichetta, come [NOME_1] o [TELEFONO_1], torna il suo dato vero, anche se l'AI ha cambiato l'ordine.")
# I dati da rimettere valgono solo se il testo in alto è quello controllato.
mappa = st.session_state.get("mappa", {}) if controllato else {}

if not controllato:
    st.warning("Prima premi Controlla: così l'app sa quali dati rimettere.")
elif not mappa:
    st.info("Nel testo controllato non ci sono dati personali da rimettere.")

# Pulsante per la demo: incolla una finta risposta di ChatGPT. on_click lo esegue
# prima che la pagina riparta, così l'area qui sotto si riempie subito.
# È attivo solo dopo aver controllato un esempio che ha una risposta pronta.
ha_risposta = controllato and st.session_state.get("esempio") in RISPOSTE_ESEMPIO
st.button("Prova con una risposta di esempio dell'AI", on_click=incolla_risposta_esempio,
          disabled=not (mappa and ha_risposta),
          help="Funziona dopo aver controllato uno degli esempi in alto.")

# key="risposta" collega l'area a st.session_state["risposta"]: è lì che il pulsante scrive.
risposta = st.text_area("Risposta dell'AI", height=130, key="risposta",
                        placeholder="Incolla qui la risposta di ChatGPT, con le etichette come [NOME_1]...")

if risposta.strip() and mappa:
    testo_finale, sconosciute = rimetti_dati(risposta, mappa)
    if sconosciute:
        st.warning("Queste etichette non le riconosco: " + ", ".join(sconosciute)
                   + ". Sostituiscile a mano o chiedi all'AI di usare le etichette del testo anonimo.")
    st.code(testo_finale, language=None, wrap_lines=True)

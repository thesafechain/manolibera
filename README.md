# ManoLibera — Deploy

Stessa struttura di TheSafeChain: backend Flask su Railway, frontend statico su Vercel.

## 1. Backend su Railway

1. Crea un nuovo progetto su Railway, collega la cartella `backend/`.
2. Aggiungi un database **Postgres** dal marketplace di Railway (un click).
   Railway imposta automaticamente la variabile `DATABASE_URL`: il codice la legge da solo.
3. Railway rileva `Procfile` e `requirements.txt` e fa il deploy in automatico.
4. Copia l'URL pubblico del servizio (tipo `https://manolibera-backend-production.up.railway.app`).
5. Verifica che sia vivo aprendo `<url>/api/health` nel browser: deve rispondere `{"status": "ok"}`.

## 2. Frontend su Vercel

1. Nel file `frontend/index.html`, cerca la riga:
   ```js
   const API_BASE_URL = "https://TUO-BACKEND.up.railway.app";
   ```
   e sostituiscila con l'URL vero copiato al punto 4 sopra.
2. Crea un nuovo progetto su Vercel, punta alla cartella `frontend/` (è un sito statico, nessuna build necessaria).
3. Deploy. Vercel ti dà un dominio tipo `manolibera.vercel.app`, poi puoi collegare il dominio vero (manolibera.com o quello che sceglierai) dalle impostazioni del progetto.

## 3. Cose da sistemare prima di usarlo con clienti veri

- **CORS**: nel backend, `CORS(app)` accetta richieste da qualsiasi origine. Prima di andare live, restringilo al dominio del frontend:
  ```python
  CORS(app, origins=["https://manolibera.com"])
  ```
- **GDPR / privacy**: il form raccoglie email, telefono, nome del referente — dati personali. Serve una pagina privacy e, se vuoi essere a norma, un consenso esplicito al trattamento prima dell'invio.
- **Anti-spam minimo**: il form è pubblico e senza captcha. Se inizi a ricevere segnalazioni finte, valuta un semplice honeypot o un captcha leggero.
- **Autenticazione admin**: al momento `/api/matches` è pubblico. Se vuoi che solo tu veda i match (prima di condividerli con le aziende), va protetto con una chiave/admin login.
- **Il matching è "v1"**: incrocia solo per competenza testuale esatta (es. "saldatura" = "saldatura", non "saldatore"). Va bene per validare l'idea con poche aziende, ma con più segnalazioni conviene normalizzare le competenze (es. un elenco fisso a tendina invece di testo libero).

import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, Company, Signal

app = Flask(__name__)
CORS(app)  # in produzione: restringere all'origine del frontend (Vercel)

# Railway inietta DATABASE_URL per Postgres. In locale usiamo SQLite.
database_url = os.environ.get("DATABASE_URL", "sqlite:///manolibera.db")
if database_url.startswith("postgres://"):
    # SQLAlchemy vuole "postgresql://", Railway a volte fornisce "postgres://"
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# ---------- Helpers ----------

def bad_request(msg):
    return jsonify({"error": msg}), 400


REQUIRED_COMPANY_FIELDS = ["nome_azienda", "referente", "email", "comune"]
REQUIRED_SIGNAL_FIELDS = ["company_id", "tipo", "competenza", "quantita"]
VALID_TIPI = {"disponibilita", "necessita"}


# ---------- Routes ----------

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/companies", methods=["POST"])
def create_company():
    data = request.get_json(silent=True) or {}

    missing = [f for f in REQUIRED_COMPANY_FIELDS if not data.get(f)]
    if missing:
        return bad_request(f"Campi mancanti: {', '.join(missing)}")

    company = Company(
        nome_azienda=data["nome_azienda"].strip(),
        referente=data["referente"].strip(),
        email=data["email"].strip().lower(),
        telefono=data.get("telefono", "").strip() or None,
        comune=data["comune"].strip(),
        settore=data.get("settore", "Metalmeccanica").strip(),
    )
    db.session.add(company)
    db.session.commit()

    return jsonify(company.to_dict()), 201


@app.route("/api/companies/<int:company_id>", methods=["GET"])
def get_company(company_id):
    company = Company.query.get_or_404(company_id)
    return jsonify(company.to_dict())


@app.route("/api/signals", methods=["POST"])
def create_signal():
    data = request.get_json(silent=True) or {}

    missing = [f for f in REQUIRED_SIGNAL_FIELDS if data.get(f) in (None, "")]
    if missing:
        return bad_request(f"Campi mancanti: {', '.join(missing)}")

    if data["tipo"] not in VALID_TIPI:
        return bad_request(f"tipo deve essere uno tra {VALID_TIPI}")

    company = Company.query.get(data["company_id"])
    if not company:
        return bad_request("company_id non valido")

    try:
        quantita = int(data["quantita"])
    except (TypeError, ValueError):
        return bad_request("quantita deve essere un numero")

    durata_giorni = data.get("durata_giorni")
    if durata_giorni is not None:
        try:
            durata_giorni = int(durata_giorni)
        except (TypeError, ValueError):
            return bad_request("durata_giorni deve essere un numero")

    signal = Signal(
        company_id=company.id,
        tipo=data["tipo"],
        competenza=data["competenza"].strip().lower(),
        quantita=quantita,
        durata_giorni=durata_giorni,
        note=data.get("note", "").strip() or None,
    )
    db.session.add(signal)
    db.session.commit()

    return jsonify(signal.to_dict()), 201


@app.route("/api/signals", methods=["GET"])
def list_signals():
    tipo = request.args.get("tipo")
    competenza = request.args.get("competenza")
    stato = request.args.get("stato", "aperto")

    query = Signal.query
    if tipo:
        query = query.filter_by(tipo=tipo)
    if competenza:
        query = query.filter(Signal.competenza == competenza.lower())
    if stato:
        query = query.filter_by(stato=stato)

    signals = query.order_by(Signal.created_at.desc()).all()
    return jsonify([s.to_dict() for s in signals])


@app.route("/api/signals/<int:signal_id>/chiudi", methods=["POST"])
def chiudi_signal(signal_id):
    signal = Signal.query.get_or_404(signal_id)
    signal.stato = "chiuso"
    db.session.commit()
    return jsonify(signal.to_dict())


@app.route("/api/matches", methods=["GET"])
def get_matches():
    """
    Abbinamento semplice v1: incrocia segnalazioni 'necessita' con 'disponibilita'
    aperte, stessa competenza, aziende diverse. Non e' persistito: calcolato al volo.
    """
    necessita = Signal.query.filter_by(tipo="necessita", stato="aperto").all()
    disponibilita = Signal.query.filter_by(tipo="disponibilita", stato="aperto").all()

    matches = []
    for bisogno in necessita:
        for offerta in disponibilita:
            if bisogno.competenza != offerta.competenza:
                continue
            if bisogno.company_id == offerta.company_id:
                continue
            matches.append({
                "competenza": bisogno.competenza,
                "necessita": bisogno.to_dict(),
                "disponibilita": offerta.to_dict(),
            })

    return jsonify(matches)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)

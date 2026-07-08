from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    nome_azienda = db.Column(db.String(120), nullable=False)
    referente = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    telefono = db.Column(db.String(30), nullable=True)
    comune = db.Column(db.String(80), nullable=False)
    settore = db.Column(db.String(80), nullable=False, default="Metalmeccanica")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    signals = db.relationship("Signal", backref="company", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "nome_azienda": self.nome_azienda,
            "referente": self.referente,
            "email": self.email,
            "telefono": self.telefono,
            "comune": self.comune,
            "settore": self.settore,
            "created_at": self.created_at.isoformat(),
        }


class Signal(db.Model):
    __tablename__ = "signals"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)

    tipo = db.Column(db.String(20), nullable=False)  # "disponibilita" | "necessita"
    competenza = db.Column(db.String(80), nullable=False)  # es. saldatura, tornitura
    quantita = db.Column(db.Integer, nullable=False, default=1)
    durata_giorni = db.Column(db.Integer, nullable=True)
    note = db.Column(db.Text, nullable=True)
    stato = db.Column(db.String(20), nullable=False, default="aperto")  # aperto | chiuso

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, include_company=True):
        data = {
            "id": self.id,
            "company_id": self.company_id,
            "tipo": self.tipo,
            "competenza": self.competenza,
            "quantita": self.quantita,
            "durata_giorni": self.durata_giorni,
            "note": self.note,
            "stato": self.stato,
            "created_at": self.created_at.isoformat(),
        }
        if include_company and self.company:
            data["azienda"] = {
                "nome_azienda": self.company.nome_azienda,
                "comune": self.company.comune,
            }
        return data

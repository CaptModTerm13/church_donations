from datetime import date
from .extensions import db

class Donation(db.Model):
    __tablename__ = 'donations'

    id = db.Column(db.Integer, primary_key=True)
    date_of_payment = db.Column(db.Date, nullable=False, index=True)
    payee_name = db.Column(db.String(120), nullable=False, index=True)
    address = db.Column(db.String(255))
    offered_amount = db.Column(db.Float, nullable=False, default=0.0)
    installment1 = db.Column(db.Float, nullable=False, default=0.0)
    installment2 = db.Column(db.Float, nullable=False, default=0.0)
    installment4 = db.Column(db.Float, nullable=False, default=0.0)
    total_amount = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())

    def to_dict(self):
        return {
            'id': self.id,
            'date_of_payment': self.date_of_payment.isoformat() if self.date_of_payment else None,
            'payee_name': self.payee_name,
            'address': self.address,
            'offered_amount': self.offered_amount,
            'installment1': self.installment1,
            'installment2': self.installment2,
            'installment4': self.installment4,
            'total_amount': self.total_amount,
        }

    def recalc_total(self):
        self.total_amount = (self.installment1 or 0) + (self.installment2 or 0) + (self.installment4 or 0)

    def __repr__(self):
        return f"<Donation {self.id} {self.payee_name} {self.total_amount}>"

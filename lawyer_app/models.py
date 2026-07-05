from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, Index

from .extensions import db


class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(50), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    installment_cycles = db.relationship(
        "InstallmentCycle",
        backref="client",
        lazy=True,
        order_by="InstallmentCycle.opened_at.desc()",
    )
    expense_cycles = db.relationship(
        "ExpenseCycle",
        backref="client",
        lazy=True,
        order_by="ExpenseCycle.opened_at.desc()",
    )

    def __repr__(self) -> str:
        return f"<Client {self.id} {self.name}>"


class InstallmentCycle(db.Model):
    __table_args__ = (
        CheckConstraint("status IN ('open', 'closed')", name="ck_installment_cycle_status"),
        Index(
            "ix_unique_open_installment_cycle",
            "client_id",
            unique=True,
            sqlite_where=db.text("status = 'open'"),
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("client.id"), nullable=False)
    status = db.Column(db.String(20), default="open", nullable=False)
    opened_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    closed_at = db.Column(db.DateTime, nullable=True)

    installments = db.relationship(
        "Installment",
        backref="cycle",
        lazy=True,
        order_by="Installment.date.desc(), Installment.id.desc()",
    )

    @property
    def total_amount(self) -> Decimal:
        return sum((entry.amount for entry in self.installments), Decimal("0.00"))


class Installment(db.Model):
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_installment_amount_positive"),
        CheckConstraint(
            "method IN ('espece', 'cheque', 'virement')",
            name="ck_installment_method_allowed",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    cycle_id = db.Column(db.Integer, db.ForeignKey("installment_cycle.id"), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    method = db.Column(db.String(30), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    note = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class ExpenseCycle(db.Model):
    __table_args__ = (
        CheckConstraint("status IN ('open', 'closed')", name="ck_expense_cycle_status"),
        Index(
            "ix_unique_open_expense_cycle",
            "client_id",
            unique=True,
            sqlite_where=db.text("status = 'open'"),
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("client.id"), nullable=False)
    status = db.Column(db.String(20), default="open", nullable=False)
    opened_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    closed_at = db.Column(db.DateTime, nullable=True)

    expenses = db.relationship(
        "Expense",
        backref="cycle",
        lazy=True,
        order_by="Expense.date.desc(), Expense.id.desc()",
    )

    @property
    def total_amount(self) -> Decimal:
        return sum((entry.amount for entry in self.expenses), Decimal("0.00"))


class Expense(db.Model):
    __table_args__ = (CheckConstraint("amount > 0", name="ck_expense_amount_positive"),)

    id = db.Column(db.Integer, primary_key=True)
    cycle_id = db.Column(db.Integer, db.ForeignKey("expense_cycle.id"), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    note = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from flask import Blueprint, flash, redirect, request, url_for

from ..extensions import db
from ..models import Client, Expense, ExpenseCycle


expenses_bp = Blueprint("expenses", __name__)


def get_open_expense_cycle(client_id: int, create_if_missing: bool = False) -> ExpenseCycle | None:
    cycle = ExpenseCycle.query.filter_by(client_id=client_id, status="open").first()
    if cycle or not create_if_missing:
        return cycle

    cycle = ExpenseCycle(client_id=client_id, status="open")
    db.session.add(cycle)
    db.session.flush()
    return cycle


def parse_positive_decimal(raw_value: str):
    try:
        value = Decimal(raw_value)
    except (InvalidOperation, TypeError):
        return None
    if value <= 0:
        return None
    return value.quantize(Decimal("0.01"))


def parse_form_date(raw_value: str):
    try:
        return datetime.strptime(raw_value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


@expenses_bp.route("/clients/<int:client_id>/expenses/add", methods=["POST"])
def add_expense(client_id: int):
    Client.query.get_or_404(client_id)

    amount = parse_positive_decimal(request.form.get("amount", ""))
    expense_date = parse_form_date(request.form.get("date", "")) or date.today()
    note = request.form.get("note", "").strip() or None

    if amount is None:
        flash("Le montant doit être supérieur à 0.", "danger")
        return redirect(url_for("clients.client_detail", client_id=client_id, section="expenses"))

    cycle = get_open_expense_cycle(client_id=client_id, create_if_missing=True)
    expense = Expense(
        cycle_id=cycle.id,
        amount=amount,
        date=expense_date,
        note=note,
    )
    db.session.add(expense)
    db.session.commit()

    flash("Dépense ajoutée.", "success")
    return redirect(url_for("clients.client_detail", client_id=client_id, section="expenses"))


@expenses_bp.route("/clients/<int:client_id>/expenses/close", methods=["POST"])
def close_expense_cycle(client_id: int):
    Client.query.get_or_404(client_id)

    cycle = get_open_expense_cycle(client_id=client_id, create_if_missing=False)
    if not cycle:
        flash("Aucun cycle dépense ouvert à clôturer.", "warning")
        return redirect(url_for("clients.client_detail", client_id=client_id, section="expenses"))

    try:
        cycle.status = "closed"
        cycle.closed_at = datetime.utcnow()
        db.session.add(ExpenseCycle(client_id=client_id, status="open"))
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("Impossible de clôturer le cycle dépense.", "danger")
        return redirect(url_for("clients.client_detail", client_id=client_id, section="expenses"))

    flash("Cycle dépense clôturé et nouveau cycle ouvert.", "success")
    return redirect(url_for("clients.client_detail", client_id=client_id, section="expenses"))

from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from flask import Blueprint, flash, redirect, request, url_for

from ..extensions import db
from ..models import Client, Installment, InstallmentCycle


installments_bp = Blueprint("installments", __name__)
ALLOWED_METHODS = {"espece", "cheque", "virement"}


def get_open_installment_cycle(client_id: int, create_if_missing: bool = False) -> InstallmentCycle | None:
    cycle = InstallmentCycle.query.filter_by(client_id=client_id, status="open").first()
    if cycle or not create_if_missing:
        return cycle

    cycle = InstallmentCycle(client_id=client_id, status="open")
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


@installments_bp.route("/clients/<int:client_id>/installments/add", methods=["POST"])
def add_installment(client_id: int):
    Client.query.get_or_404(client_id)

    amount = parse_positive_decimal(request.form.get("amount", ""))
    method = request.form.get("method", "").strip().lower()
    payment_date = parse_form_date(request.form.get("date", "")) or date.today()
    note = request.form.get("note", "").strip() or None

    if amount is None:
        flash("Le montant doit être supérieur à 0.", "danger")
        return redirect(url_for("clients.client_detail", client_id=client_id, section="installments"))

    if method not in ALLOWED_METHODS:
        flash("Le mode de paiement est invalide.", "danger")
        return redirect(url_for("clients.client_detail", client_id=client_id, section="installments"))

    cycle = get_open_installment_cycle(client_id=client_id, create_if_missing=True)
    installment = Installment(
        cycle_id=cycle.id,
        amount=amount,
        method=method,
        date=payment_date,
        note=note,
    )
    db.session.add(installment)
    db.session.commit()

    flash("Versement ajouté.", "success")
    return redirect(url_for("clients.client_detail", client_id=client_id, section="installments"))


@installments_bp.route("/clients/<int:client_id>/installments/close", methods=["POST"])
def close_installment_cycle(client_id: int):
    Client.query.get_or_404(client_id)

    cycle = get_open_installment_cycle(client_id=client_id, create_if_missing=False)
    if not cycle:
        flash("Aucun cycle acompte ouvert à clôturer.", "warning")
        return redirect(url_for("clients.client_detail", client_id=client_id, section="installments"))

    try:
        cycle.status = "closed"
        cycle.closed_at = datetime.utcnow()
        db.session.add(InstallmentCycle(client_id=client_id, status="open"))
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("Impossible de clôturer le cycle acompte.", "danger")
        return redirect(url_for("clients.client_detail", client_id=client_id, section="installments"))

    flash("Cycle acompte clôturé et nouveau cycle ouvert.", "success")
    return redirect(url_for("clients.client_detail", client_id=client_id, section="installments"))

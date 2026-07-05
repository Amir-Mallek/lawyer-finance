from datetime import date
from decimal import Decimal

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import Client, ExpenseCycle, InstallmentCycle


clients_bp = Blueprint("clients", __name__)


@clients_bp.route("/")
def dashboard():
    clients = Client.query.order_by(Client.name.asc()).all()
    rows = []

    for client in clients:
        open_installment_cycle = InstallmentCycle.query.filter_by(
            client_id=client.id,
            status="open",
        ).first()
        open_expense_cycle = ExpenseCycle.query.filter_by(
            client_id=client.id,
            status="open",
        ).first()

        installment_total = (
            open_installment_cycle.total_amount
            if open_installment_cycle
            else Decimal("0.00")
        )
        expense_total = open_expense_cycle.total_amount if open_expense_cycle else Decimal("0.00")

        rows.append(
            {
                "client": client,
                "installment_total": installment_total,
                "expense_total": expense_total,
            }
        )

    return render_template("dashboard.html", rows=rows)


@clients_bp.route("/clients")
def list_clients():
    query = request.args.get("q", "").strip()

    clients_query = Client.query.order_by(Client.name.asc())
    if query:
        clients_query = clients_query.filter(Client.name.ilike(f"%{query}%"))

    clients = clients_query.all()
    return render_template("clients/list.html", clients=clients, query=query)


@clients_bp.route("/clients/new", methods=["GET", "POST"])
def new_client():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip() or None
        email = request.form.get("email", "").strip() or None
        notes = request.form.get("notes", "").strip() or None

        if not name:
            flash("Le nom du client est obligatoire.", "danger")
            return render_template("clients/new.html")

        client = Client()
        client.name = name
        client.phone = phone
        client.email = email
        client.notes = notes
        db.session.add(client)
        db.session.commit()

        flash("Client créé avec succès.", "success")
        return redirect(url_for("clients.client_detail", client_id=client.id))

    return render_template("clients/new.html")


@clients_bp.route("/clients/<int:client_id>")
def client_detail(client_id: int):
    client = Client.query.get_or_404(client_id)
    active_section = request.args.get("section", "installments")

    open_installment_cycle = InstallmentCycle.query.filter_by(
        client_id=client.id,
        status="open",
    ).first()
    open_expense_cycle = ExpenseCycle.query.filter_by(
        client_id=client.id,
        status="open",
    ).first()

    closed_installment_cycles = (
        InstallmentCycle.query.filter_by(client_id=client.id, status="closed")
        .order_by(InstallmentCycle.closed_at.desc())
        .all()
    )
    closed_expense_cycles = (
        ExpenseCycle.query.filter_by(client_id=client.id, status="closed")
        .order_by(ExpenseCycle.closed_at.desc())
        .all()
    )

    return render_template(
        "clients/detail.html",
        client=client,
        active_section=active_section,
        today=date.today().isoformat(),
        open_installment_cycle=open_installment_cycle,
        open_expense_cycle=open_expense_cycle,
        installment_current_total=(
            open_installment_cycle.total_amount if open_installment_cycle else Decimal("0.00")
        ),
        expense_current_total=(
            open_expense_cycle.total_amount if open_expense_cycle else Decimal("0.00")
        ),
        closed_installment_cycles=closed_installment_cycles,
        closed_expense_cycles=closed_expense_cycles,
    )


@clients_bp.route("/clients/<int:client_id>/edit", methods=["GET", "POST"])
def edit_client(client_id: int):
    client = Client.query.get_or_404(client_id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip() or None
        email = request.form.get("email", "").strip() or None
        notes = request.form.get("notes", "").strip() or None

        if not name:
            flash("Le nom du client est obligatoire.", "danger")
            return render_template("clients/edit.html", client=client)

        client.name = name
        client.phone = phone
        client.email = email
        client.notes = notes

        db.session.commit()
        flash("Client mis à jour.", "success")
        return redirect(url_for("clients.client_detail", client_id=client.id))

    return render_template("clients/edit.html", client=client)

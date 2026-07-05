from decimal import Decimal, ROUND_HALF_UP
import sys
from pathlib import Path

from flask import Flask

from .extensions import db, migrate


def get_runtime_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def get_resource_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS"))
    return Path(__file__).resolve().parent


class Config:
    BASE_DIR = get_runtime_root()
    INSTANCE_PATH = BASE_DIR / "instance"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{INSTANCE_PATH / 'app.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "change-me-in-production"



def format_currency(value: Decimal | int | float | None, symbol: str = "TND") -> str:
    if value is None:
        value = Decimal("0")
    decimal_value = Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{decimal_value:,.2f} {symbol}".replace(",", " ")



def create_app() -> Flask:
    resource_root = get_resource_root()
    app = Flask(
        __name__,
        template_folder=str(resource_root / "templates"),
        static_folder=str(resource_root / "static"),
        instance_path=str(Config.INSTANCE_PATH),
    )
    app.config.from_object(Config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)

    from . import models
    from .routes.clients import clients_bp
    from .routes.expenses import expenses_bp
    from .routes.installments import installments_bp

    app.register_blueprint(clients_bp)
    app.register_blueprint(installments_bp)
    app.register_blueprint(expenses_bp)

    @app.template_filter("money")
    def money_filter(value):
        return format_currency(value)

    @app.template_filter("display_date")
    def display_date_filter(value):
        if not value:
            return "-"
        return value.strftime("%d/%m/%Y")

    @app.cli.command("init-db")
    def init_db_command():
        db.create_all()
        print("Base de données initialisée.")

    return app

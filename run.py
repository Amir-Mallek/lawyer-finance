import os

from lawyer_app import create_app


app = create_app()


if __name__ == "__main__":
    host = os.environ.get("LAWYER_APP_HOST", "127.0.0.1")
    port = int(os.environ.get("LAWYER_APP_PORT", "5000"))
    debug = os.environ.get("LAWYER_APP_DEBUG", "0") == "1"
    app.run(host=host, port=port, debug=debug, use_reloader=False)

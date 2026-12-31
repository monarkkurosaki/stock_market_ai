"""Root Flask entry point for `flask run`."""

from src.web import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)

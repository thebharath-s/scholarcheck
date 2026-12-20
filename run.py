import os

from app import create_app

def run():
    app = create_app()
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "5050")),
        debug=os.getenv("FLASK_DEBUG") == "1",
    )

if __name__ == "__main__":
    run()

import run


class AppStub:
    def __init__(self):
        self.run_options = None

    def run(self, **options):
        self.run_options = options


def test_run_debug_is_disabled_by_default(monkeypatch):
    app = AppStub()
    monkeypatch.delenv("FLASK_DEBUG", raising=False)
    monkeypatch.setattr(run, "create_app", lambda: app)

    run.run()

    assert app.run_options["debug"] is False


def test_run_debug_requires_exact_environment_value_one(monkeypatch):
    app = AppStub()
    monkeypatch.setenv("FLASK_DEBUG", "1")
    monkeypatch.setattr(run, "create_app", lambda: app)

    run.run()

    assert app.run_options["debug"] is True

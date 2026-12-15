from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from accounts.errors import DatabaseError
from accounts.service import Accounts
from tests.support import signed_in_app
from ui.i18n import translate

APP = Path(__file__).resolve().parents[1] / "app.py"


def button(app, text):
    return next(b for b in app.button if b.label == text)


def test_demo_prepare_review_export_and_reset():
    app = signed_in_app(APP, default_timeout=30).run()
    assert not app.exception
    app.button(key="demo_start").click().run()
    assert not app.exception
    button(app, "Appliquer et contrôler").click().run()
    assert not app.exception
    assert [m.value for m in app.metric] == ["12", "8", "4", "1"]
    button(app, "Passer à l’export").click().run()
    assert not app.exception
    assert button(app, "Générer le dossier ZIP").disabled
    app.checkbox[0].check().run()
    button(app, "Générer le dossier ZIP").click().run()
    assert not app.exception
    assert app.session_state["package"][1][:2] == b"PK"
    app.selectbox[0].select("Parquet").run()
    assert app.session_state["package"] is None
    button(app, "Vider la session").click().run()
    assert not app.exception
    assert app.session_state["datasets"] == []


def test_navigation_without_data_does_not_crash():
    app = signed_in_app(APP, default_timeout=30).run()
    for stage in ["1 · Importer", "2 · Préparer", "3 · Contrôler", "4 · Exporter", "Journal"]:
        app.radio(key="stage").set_value(stage).run()
        assert not app.exception


def test_batch_selection_survives_navigation():
    from etl.engine import default_recipe, extract

    app = signed_in_app(APP, default_timeout=30)
    sources = extract("a.csv", b"id,n\n001,2") + extract("b.csv", b"id,n\n002,3")
    app.session_state["datasets"] = sources
    app.session_state["recipe"] = default_recipe(["id", "n"])
    app.session_state["stage"] = "2 · Préparer"
    app.run()
    app.multiselect[0].set_value([d.key for d in sources]).run()
    button(app, "Appliquer et contrôler").click().run()
    assert not app.exception
    assert app.metric[0].value == "2"
    button(app, "Ajuster la recette").click().run()
    assert not app.exception
    assert len(app.multiselect[0].value) == 2


def unavailable_database(*args, **kwargs):
    raise DatabaseError("Base de comptes indisponible.")


@pytest.mark.parametrize("language", ["fr", "en", "ar"])
def test_anonymous_outage_demo_reaches_export(monkeypatch, language):
    monkeypatch.setattr("ui.accounts._service", unavailable_database)
    app = AppTest.from_file(APP, default_timeout=30)
    app.session_state["language"] = language
    app.run()
    assert not app.exception
    assert "Mon compte" not in app.radio(key="stage").options
    app.button(key="demo_start").click().run()
    assert not app.exception
    button(app, translate("Appliquer et contrôler", language)).click().run()
    assert not app.exception
    assert [m.value for m in app.metric] == ["12", "8", "4", "1"]
    button(app, translate("Passer à l’export", language)).click().run()
    app.checkbox[0].check().run()
    button(app, translate("Générer le dossier ZIP", language)).click().run()
    assert not app.exception
    assert app.session_state["package"][1][:2] == b"PK"
    app.radio(key="stage").set_value("Journal").run()
    assert not app.exception
    assert len(app.session_state["history"]) == 1


def test_signed_in_outage_does_not_become_anonymous(monkeypatch):
    app = signed_in_app(APP).run()
    token = app.session_state["auth_token"]
    app.button(key="demo_start").click().run()
    monkeypatch.setattr("ui.accounts._service", unavailable_database)
    app.run()
    assert not app.exception
    assert app.error
    assert app.session_state["auth_token"] == token
    assert not app.button
    assert app.session_state["result"] is None


def test_quota_outage_blocks_authenticated_execution(monkeypatch):
    app = signed_in_app(APP).run()
    app.button(key="demo_start").click().run()
    monkeypatch.setattr(Accounts, "quota", unavailable_database)
    app.run()
    assert not app.exception
    assert button(app, "Appliquer et contrôler").disabled
    assert app.warning
    assert app.session_state["result"] is None


def test_landing_preview_does_not_change_the_workspace(monkeypatch):
    monkeypatch.setattr("ui.accounts._service", unavailable_database)
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert not app.exception
    app.segmented_control(key="landing_preview_view").set_value("Avant traitement").run()
    assert not app.exception
    assert any("12 lignes à préparer" in item.proto.body for item in app.get("html"))
    app.segmented_control(key="landing_preview_view").set_value("Après traitement").run()
    assert any("8 lignes prêtes à analyser" in item.proto.body for item in app.get("html"))
    assert app.session_state["datasets"] == []
    assert app.session_state["recipe"] is None
    assert app.session_state["result"] is None
    assert app.session_state["history"] == []
    app.button(key="landing_import").click().run()
    assert not app.exception
    assert app.session_state["stage"] == "1 · Importer"

from streamlit.testing.v1 import AppTest


def run():
    app = AppTest.from_file("dashboard.py", default_timeout=30).run()
    assert not app.exception
    return app


def test_shows_every_city_by_default():
    assert [m.value for m in run().metric] == ["51.8°C", "80 days", "3,261", "53,728"]


def test_city_filter_narrows_the_totals():
    app = run()
    app.multiselect[0].select("Quetta").run()
    assert not app.exception
    assert app.metric[2].value == "27"


def test_asks_for_a_year_when_none_is_picked():
    app = run()
    app.button_group[0].set_value([]).run()
    assert not app.exception
    assert "at least one year" in app.info[0].value


def test_says_so_when_there_are_no_livestock_reports():
    app = run()
    app.multiselect[0].select("Quetta").run()
    assert any("No livestock loss" in i.value for i in app.info)

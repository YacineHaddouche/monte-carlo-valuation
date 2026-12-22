"""Smoke tests of the Streamlit dashboard: every page runs without error."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent


def test_home_page_is_asml() -> None:
    app = AppTest.from_file(str(ROOT / "Investment_project_NPV.py"), default_timeout=180).run()
    assert not app.exception
    assert app.title[0].value == "ASML: what is a share worth?"
    metrics = {metric.label: metric.value for metric in app.metric}
    assert metrics["Share price"] == "€1,295"
    assert metrics["With export controls"] == "€1,283"


def test_investment_project_page_runs_for_both_models() -> None:
    app = AppTest.from_file(str(ROOT / "dashboard" / "investment_project.py"), default_timeout=120).run()
    assert not app.exception
    app.sidebar.radio[0].set_value("Three independent normals").run()
    assert not app.exception
    metrics = {metric.label: metric.value for metric in app.metric}
    assert metrics["Deterministic NPV"] == "€33,973"


def test_asml_export_control_slider() -> None:
    app = AppTest.from_file(str(ROOT / "dashboard" / "asml_valuation.py"), default_timeout=180).run()
    slider = next(s for s in app.slider if s.label.startswith("Sales lost"))
    slider.set_value(0).run()
    assert not app.exception
    central = [metric.value for metric in app.metric if metric.label == "Central value"]
    assert central == ["€1,461", "€1,461"]  # headline and stress test agree when nothing is lost

"""The Excel DCF and the Python DCF give the same value per share."""

from dataclasses import replace
from pathlib import Path

import pytest

from mc_valuation.asml.assumptions import ASML_OPERATIONS
from mc_valuation.asml.comparables import peer_implied_values
from mc_valuation.asml.simulation import central_value, central_values, export_control_scenarios

openpyxl = pytest.importorskip("openpyxl")
WORKBOOK = Path(__file__).resolve().parent.parent / "excel" / "asml_dcf_model.xlsx"


@pytest.fixture(scope="module")
def sheets():
    return openpyxl.load_workbook(WORKBOOK, data_only=True)  # values as last calculated and saved


def test_value_per_share_matches(sheets) -> None:
    exit_multiple = replace(ASML_OPERATIONS, terminal_method="exit_multiple")
    assert sheets["DCF"]["C24"].value == pytest.approx(central_value(), abs=0.01)
    assert sheets["DCF"]["D24"].value == pytest.approx(central_value(operations=exit_multiple), abs=0.01)


def test_export_control_case_matches(sheets) -> None:
    assert sheets["Summary"]["C6"].value == pytest.approx(float(export_control_scenarios(central_values())), abs=0.01)


def test_peer_values_match(sheets) -> None:
    excel = [[cell.value for cell in row] for row in sheets["Comps"]["C30:E32"]]
    assert excel == [pytest.approx(row, abs=0.01) for row in peer_implied_values().to_numpy().tolist()]


def test_no_formula_error(sheets) -> None:
    errors = [f"{sheet.title}!{cell.coordinate}" for sheet in sheets for row in sheet.iter_rows() for cell in row
              if isinstance(cell.value, str) and cell.value.startswith("#")]
    assert errors == []

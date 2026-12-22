"""Entry point of the Streamlit dashboard: ASML first, then the investment project.

Run from the project root:  streamlit run Investment_project_NPV.py
The file keeps its original name because the hosted app points to it.
"""

import streamlit as st

st.set_page_config(page_title="ASML valuation", page_icon="📈", layout="wide")
st.navigation([
    st.Page("dashboard/asml_valuation.py", title="ASML valuation", default=True),
    st.Page("dashboard/investment_project.py", title="Investment project NPV", url_path="investment-project"),
]).run()

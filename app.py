"""Entry point of the Streamlit app: page settings and navigation between pages."""

import streamlit as st

# Must be the first Streamlit command
st.set_page_config(page_title="Island Hopper", page_icon="✈", layout="wide")

pages = st.navigation(
    [
        st.Page(
            "pages/route_finder.py", title="Plan a journey", icon="🗺️", default=True
        ),
        st.Page("pages/trip_details.py", title="Journey details", icon="🧾"),
        st.Page("pages/planes_catalogue.py", title="Planes", icon="✈"),
    ]
)
pages.run()

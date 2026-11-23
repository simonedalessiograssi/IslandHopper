"""

Streamlit app for the Island Hopper project.

"""

import streamlit as st

from IslandHopper.data_preparation import airports_clean, airport_labels
from IslandHopper.routes import min_stops_route
from IslandHopper.plots import route_map

st.set_page_config(page_title="Island Hopper", page_icon="✈", layout="wide")


@st.cache_data
def load_data():
    return airports_clean()


def map_theme(choice):
    """Return "dark" or "light": the choice made in the sidebar, or the app theme if "auto"."""
    if choice in ("dark", "light"):
        return choice
    try:
        theme = st.context.theme.type  # "light" or "dark" in recent Streamlit versions
    except Exception:
        theme = None
    return theme if theme in ("dark", "light") else "dark"


airports = load_data()
labels = airport_labels(airports)
names = sorted(labels)  # alphabetical order

st.title("✈ Island Hopper")
st.caption(
    "Route with the fewest stops between two airports for a plane with a limited range."
)

# ---------- Inputs (sidebar) ----------
st.sidebar.header("Flight settings")
start_label = st.sidebar.selectbox(
    "Departure airport",
    names,
    index=names.index("Milan Malpensa International Airport (MXP)"),
)
end_label = st.sidebar.selectbox(
    "Arrival airport",
    names,
    index=names.index("Sydney Kingsford Smith International Airport (SYD)"),
)
max_range = st.sidebar.slider("Maximum range (km)", 500, 17000, 1000, step=100)
customs_time = st.sidebar.number_input("Customs time (hours)", 0.0, 24.0, 2.0, step=0.5)

st.sidebar.header("Map")
map_choice = st.sidebar.radio("Map style", ["Auto", "Dark", "Light"], horizontal=True)

# ---------- Search ----------
# The result is saved in session_state: Streamlit reruns the script at every
# interaction, and a button is True only in the run started by the click.
if st.sidebar.button("Find route", type="primary"):
    with st.spinner("Searching..."):
        path = min_stops_route(
            airports, labels[start_label], labels[end_label], max_range, customs_time
        )
    st.session_state["result"] = {
        "path": path,
        "start": start_label,
        "end": end_label,
        "range": max_range,
    }

# ---------- Results ----------
result = st.session_state.get("result")

if result is None:
    st.info(
        "Choose the airports and the range in the sidebar, then click **Find route**."
    )
else:
    path = result["path"]
    st.subheader(f"{result['start']} → {result['end']}")
    st.caption(f"Maximum range used for this search: {result['range']} km")

    if path is None:
        st.warning("No route found with this range.")
    else:
        flights = len(path) - 1
        col1, col2 = st.columns(2)
        col1.metric("Flights", flights)
        col2.metric("Stops", max(flights - 1, 0))

        # Show the route flight by flight
        shown = flights
        if flights > 1:
            shown = st.slider("Flights shown on the map", 1, flights, flights)

        fig = route_map(
            airports, path[: shown + 1], theme=map_theme(map_choice.lower())
        )
        st.plotly_chart(fig, width="stretch", theme=None)

        with st.expander("Route details"):
            details = airports.set_index("ident").loc[path, ["name", "iso_country"]]
            st.dataframe(details.reset_index(), hide_index=True)

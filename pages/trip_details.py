"""Page 2: every flight of the last journey found, with times, stops and customs."""

import streamlit as st

from IslandHopper.airports_data import airports_clean
from IslandHopper.travel_time import format_hours
from IslandHopper.plots import time_breakdown


@st.cache_data
def load_airports():
    return airports_clean()


def place(row_position):
    """'Name (CODE), Country' for a matrix row position."""
    a = airports.iloc[row_position]
    code = a["iata_code"] if isinstance(a["iata_code"], str) and a["iata_code"] else a["ident"]
    return f"{a['name']} ({code}), {a['iso_country']}"


def chart_theme():
    """'dark' or 'light', following the app theme."""
    try:
        theme = st.context.theme.type
    except Exception:
        theme = None
    return theme if theme in ("dark", "light") else "dark"


airports = load_airports()
result = st.session_state.get("result")

st.title("🧾 Journey details")

if result is None or result["legs"] is None:
    st.info("There is no journey to show yet. Plan one first, then come back here.")
    st.page_link("pages/route_finder.py", label="Plan a journey", icon="🗺️")
    st.stop()

legs = result["legs"]
st.write(f"From **{place(legs['from'].iloc[0])}** to **{place(legs['to'].iloc[-1])}**, "
         f"flown with the {result['plane']} at {result['speed']:,} km/h.")

# Where the time goes
flying, customs, refuel = legs["flight_h"].sum(), legs["customs_h"].sum(), legs["refuel_h"].sum()
with st.container(border=True):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total time", format_hours(flying + customs + refuel))
    c2.metric("In the air", format_hours(flying))
    c3.metric("Refuelling", format_hours(refuel), help="1 hour at every intermediate stop")
    c4.metric("Customs", format_hours(customs), help="1 hour every time the country changes")

# One row per flight
table = legs.assign(
    From=legs["from"].map(place),
    To=legs["to"].map(place),
    Flight=legs["flight_h"].map(format_hours),
    Customs=legs["customs_h"].map(lambda h: "Yes, 1 h" if h > 0 else "No"),
    Refuelling=legs["refuel_h"].map(lambda h: "1 h" if h > 0 else "Arrival"),
    Leg_total=legs["total_h"].map(format_hours),
)[["leg", "From", "To", "distance_km", "Flight", "Customs", "Refuelling", "Leg_total"]]

st.subheader("Flight by flight")
st.dataframe(
    table,
    hide_index=True,
    width="stretch",
    column_config={
        "leg": st.column_config.NumberColumn("Flight", format="%d"),
        "distance_km": st.column_config.NumberColumn("Distance", format="%.0f km"),
        "Leg_total": "Time with stop",
    },
)


st.subheader("Where the time goes")


def code(row_position):
    """IATA code, or ident when there is none."""
    a = airports.iloc[row_position]
    return a["iata_code"] if isinstance(a["iata_code"], str) and a["iata_code"] else a["ident"]


leg_labels = [f"{leg}. {code(a)} → {code(b)}"
              for leg, a, b in zip(legs["leg"], legs["from"], legs["to"])]
st.plotly_chart(time_breakdown(legs, leg_labels, theme=chart_theme()),
                width="stretch", theme=None)
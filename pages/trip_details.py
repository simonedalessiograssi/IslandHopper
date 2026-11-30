"""Page 2: every flight of the last journey found, with times, stops and customs."""

import streamlit as st

from island_hopper.airports_data import airport_code, airports_clean
from island_hopper.plots import time_breakdown
from island_hopper.travel_time import format_hours


@st.cache_data
def load_airports():
    """
    Load the airports once per session.

    Returns
    -------
    pandas.DataFrame
        The cleaned airports, in the same order as the distance matrix.
    """
    return airports_clean()


def app_theme():
    """
    Theme of the app, to draw the chart in matching colours.

    Returns
    -------
    str
        ``"dark"`` or ``"light"``; ``"dark"`` if the Streamlit version cannot
        tell.
    """
    try:
        theme = st.context.theme.type
    except AttributeError:
        theme = None
    return theme if theme in ("dark", "light") else "dark"


def place(row_position):
    """
    Describe an airport for the table of flights.

    Parameters
    ----------
    row_position : int
        Row position of the airport in the table (and in the matrix).

    Returns
    -------
    str
        ``"Name (CODE), Country"``.
    """
    airport = airports.iloc[row_position]
    return f"{airport['name']} ({airport_code(airport)}), {airport['iso_country']}"


def code(row_position):
    """
    Code of an airport, for the labels of the chart.

    Parameters
    ----------
    row_position : int
        Row position of the airport in the table (and in the matrix).

    Returns
    -------
    str
        The IATA code, or the ident when there is none.
    """
    return airport_code(airports.iloc[row_position])


airports = load_airports()
result = st.session_state.get("result")

st.title("🧾 Journey details")

if result is None or result["legs"] is None:
    st.info("There is no journey to show yet. Plan one first, then come back here.")
    st.page_link("pages/route_finder.py", label="Plan a journey", icon="🗺️")
    st.stop()

legs = result["legs"]
st.write(
    f"From **{place(legs['from'].iloc[0])}** to **{place(legs['to'].iloc[-1])}**, "
    f"flown with the {result['plane']} at {result['speed']:,} km/h."
)

flying, customs, refuel = (
    legs["flight_h"].sum(),
    legs["customs_h"].sum(),
    legs["refuel_h"].sum(),
)
with st.container(border=True):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total time", format_hours(flying + customs + refuel))
    c2.metric("In the air", format_hours(flying))
    c3.metric(
        "Refuelling", format_hours(refuel), help="1 hour at every intermediate stop"
    )
    c4.metric(
        "Customs", format_hours(customs), help="1 hour every time the country changes"
    )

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
leg_labels = [
    f"{leg}. {code(a)} → {code(b)}"
    for leg, a, b in zip(legs["leg"], legs["from"], legs["to"], strict=True)
]
st.plotly_chart(
    time_breakdown(legs, leg_labels, theme=app_theme()), width="stretch", theme=None
)

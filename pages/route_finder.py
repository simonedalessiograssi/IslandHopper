"""Page 1: plan a journey with the fewest stops for the chosen plane."""

import streamlit as st

from IslandHopper.airports_data import airports_clean, airport_labels
from IslandHopper.planes_data import load_planes
from IslandHopper.dist import distance_matrix
from IslandHopper.routes import min_stops_route, farthest_airport, fastest_route
from IslandHopper.travel_time import route_legs, format_hours
from IslandHopper.plots import route_map


@st.cache_data
def load_data():
    return airports_clean(), load_planes()


@st.cache_resource  # computed once (about 1 s, 111 MB) and shared, not copied
def load_matrix(airports):
    return distance_matrix(airports["latitude_deg"].to_numpy(),
                           airports["longitude_deg"].to_numpy())


def map_theme():
    """'dark' or 'light', following the app theme."""
    try:
        theme = st.context.theme.type  # recent Streamlit versions
    except Exception:
        theme = None
    return theme if theme in ("dark", "light") else "dark"


def airport_code(row):
    """IATA code when there is one, otherwise the ident."""
    return row["iata_code"] if isinstance(row["iata_code"], str) and row["iata_code"] else row["ident"]


def route_header(start, end, middle_text):
    """Departure and arrival codes, with the journey summary between them."""
    left, middle, right = st.columns([2, 3, 2], vertical_alignment="center")
    with left:
        st.header(airport_code(start))
        st.caption(start["name"])
    with middle:
        st.subheader(f"✈ {middle_text}")
    with right:
        st.header(airport_code(end))
        st.caption(end["name"])


airports, planes = load_data()
matrix = load_matrix(airports)
countries = airports["iso_country"].to_numpy()
position = {ident: i for i, ident in enumerate(airports["ident"])}  # ident -> matrix row
labels = airport_labels(airports)
names = sorted(labels)

st.title("✈ Island Hopper")
st.write("Plan a journey between two airports with a small plane: it lands only at "
         "large and medium airports and refuels at every stop.")

# ---------- Inputs (sidebar) ----------
st.sidebar.header("Your journey")
start_label = st.sidebar.selectbox(
    "From", names, index=names.index("Milan Malpensa International Airport (MXP)"))
end_label = st.sidebar.selectbox(
    "To", names, index=names.index("Sydney Kingsford Smith International Airport (SYD)"))

# The plane can also be chosen on the Planes page: it is kept in session_state
plane_names = list(planes["name"])
selected = st.session_state.get("selected_plane", "Cirrus Vision SF50 G2+")
plane_name = st.sidebar.selectbox(
    "Plane", plane_names,
    index=plane_names.index(selected) if selected in plane_names else 0)
st.session_state["selected_plane"] = plane_name
plane = planes[planes["name"] == plane_name].iloc[0]
st.sidebar.caption(f"Cruises at {plane['cruise_speed_kmh']:,} km/h, "
                   f"up to {plane['range_km']:,} km per flight.")
st.sidebar.page_link("pages/planes_catalogue.py", label="Compare all planes", icon="✈")
st.sidebar.caption("Every stop adds 1 hour of refuelling, every border crossing 1 hour of customs.")

# ---------- Search ----------
# Saved in session_state, so the result stays when inputs change and the
# details page can read it
goal = st.sidebar.radio("Find the route with", ["Fewest stops", "Shortest time"],
                        help="The route with the fewest stops is not always the fastest one.")
if st.sidebar.button("Find route", type="primary", width="stretch"):
    start_row = position[labels[start_label]]
    end_row = position[labels[end_label]]

    with st.spinner("Searching for the route..."):
        if goal == "Fewest stops":
            rows = min_stops_route(matrix, start_row, end_row, plane["range_km"])
        else:
            rows, _ = fastest_route(matrix, countries, start_row, end_row,
                                    plane["range_km"], plane["cruise_speed_kmh"])

    # The times always come from route_legs, whichever search found the route
    legs = None
    if rows is not None and len(rows) > 1:
        legs = route_legs(rows, matrix, countries, plane["cruise_speed_kmh"])

    st.session_state["result"] = {
        "rows": rows,
        "path": None if rows is None else list(airports["ident"].iloc[rows]),
        "legs": legs,
        "goal": goal,
        "start": labels[start_label],
        "end": labels[end_label],
        "plane": plane_name,
        "speed": plane["cruise_speed_kmh"],
        "range": plane["range_km"],
    }

# ---------- Results ----------
result = st.session_state.get("result")

if result is None:
    st.info("Choose where to fly from and to, pick a plane, then select **Find route**.")

elif result["path"] is None:
    start = airports.iloc[position[result["start"]]]
    end = airports.iloc[position[result["end"]]]
    route_header(start, end, "no route")
    st.warning(f"The {result['plane']} cannot reach this airport: every hop would be longer than "
               f"its {result['range']:,} km range. Try a plane with a longer range.")

else:
    start = airports.iloc[position[result["start"]]]
    end = airports.iloc[position[result["end"]]]
    legs = result["legs"]
    flights = len(result["path"]) - 1
    stops = max(flights - 1, 0)
    route_header(start, end, "direct flight" if flights == 1 else f"{stops} stops")

    if legs is not None:
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total time", format_hours(legs["total_h"].sum()))
            c2.metric("Flights", flights)
            c3.metric("Distance", f"{legs['distance_km'].sum():,.0f} km")
            c4.metric("Border crossings", int((legs["customs_h"] > 0).sum()))

    st.caption(f"{result['goal']} route, flown with the {result['plane']} "f"({result['range']:,} km range).")
    fig = route_map(airports, result["path"], theme=map_theme())
    st.plotly_chart(fig, width="stretch", theme=None)
    st.page_link("pages/trip_details.py", label="See every flight, stop and customs check", icon="🧾")

# ---------- Farthest airport ----------
# Uses the departure and plane chosen in the sidebar, so it works before any search
st.divider()
st.subheader("Farthest airport you can reach")
st.write(f"From {start_label}, with the {plane_name}.")

max_stops = st.slider("Maximum number of flights", 1, 20, 10, help="1 means a direct flight only")

departure = position[labels[start_label]]
far, far_flights, far_km = farthest_airport(matrix, departure, plane["range_km"], max_stops)
far_row = airports.iloc[far]

with st.container(border=True):
    c1, c2, c3 = st.columns(3)
    c1.metric("Airport", airport_code(far_row))
    c2.metric("Distance in a straight line", f"{far_km:,.0f} km")
    c3.metric("Flights needed", far_flights)
    st.caption(f"{far_row['name']}, {far_row['iso_country']}")

# The route to get there: the fewest-stops search gives the same number of flights
far_path = min_stops_route(matrix, departure, far, plane["range_km"])
if len(far_path) > 1:
    st.plotly_chart(route_map(airports, list(airports["ident"].iloc[far_path]), theme=map_theme()),
                    width="stretch", theme=None)
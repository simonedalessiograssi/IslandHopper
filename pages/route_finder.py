"""
Page 1: plan a journey for the chosen plane, and find the farthest airport.
"""

import streamlit as st

from island_hopper.airports_data import airport_code, airport_labels, airports_clean
from island_hopper.dist import distance_matrix
from island_hopper.planes_data import load_planes
from island_hopper.plots import route_map
from island_hopper.routes import farthest_airport, fastest_route, min_stops_route
from island_hopper.travel_time import format_hours, route_legs


@st.cache_data
def load_data():
    """
    Load the airports and the planes once per session.

    Returns
    -------
    tuple of pandas.DataFrame
        The cleaned airports and the planes database.
    """
    return airports_clean(), load_planes()


@st.cache_resource
def load_matrix(airports):
    """
    Build the distance matrix once and share it.

    ``cache_resource`` returns the same object at every rerun, while
    ``cache_data`` would return a copy of the 111 MB matrix each time.

    Parameters
    ----------
    airports : pandas.DataFrame
        The cleaned airports.

    Returns
    -------
    numpy.ndarray
        The distance matrix, in the same order as ``airports``.
    """
    return distance_matrix(
        airports["latitude_deg"].to_numpy(), airports["longitude_deg"].to_numpy()
    )


def app_theme():
    """
    Theme of the app, to draw the maps in matching colours.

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


def route_header(start, end, middle_text):
    """
    Show the departure and arrival codes, with a summary between them.

    Parameters
    ----------
    start, end : pandas.Series
        Rows of the departure and arrival airports.
    middle_text : str
        Summary of the journey, e.g. ``"7 stops"``.
    """
    left, middle, right = st.columns([2, 3, 2], vertical_alignment="center")
    with left:
        st.header(airport_code(start))
        st.caption(start["name"])
    with middle:
        st.subheader(f"✈ {middle_text}")
    with right:
        st.header(airport_code(end))
        st.caption(end["name"])


def airport_menu(title, default_ident):
    """
    Two menus in the sidebar: a country, then an airport of that country.

    The country menu narrows the airport menu, since typing a country code in
    the airport menu would also match the names that contain those letters.

    Parameters
    ----------
    title : str
        Label of the airport menu, ``"From"`` or ``"To"``.
    default_ident : str
        Ident of the airport chosen at the start, e.g. ``"LIMC"``.

    Returns
    -------
    str
        The label of the chosen airport, a key of ``labels``.
    """
    country = st.sidebar.selectbox(
        f"{title}: country", ["All countries", *country_codes]
    )
    if country == "All countries":
        options = names
    else:
        options = [name for name in names if country_of[labels[name]] == country]

    default = next(name for name in names if labels[name] == default_ident)
    return st.sidebar.selectbox(
        title,
        options,
        index=options.index(default) if default in options else 0,
    )


airports, planes = load_data()
matrix = load_matrix(airports)
countries = airports["iso_country"].to_numpy()
position = {ident: i for i, ident in enumerate(airports["ident"])}
labels = airport_labels(airports)
names = sorted(labels)
country_of = dict(zip(airports["ident"], airports["iso_country"], strict=True))
country_codes = sorted(set(country_of.values()))

st.title("✈ Island Hopper")
st.write(
    "Plan a journey between two airports with a small plane: it lands only at "
    "large and medium airports and refuels at every stop."
)

st.sidebar.header("Your journey")
start_label = airport_menu("From", "LIMC")
end_label = airport_menu("To", "YSSY")

# The plane can also be chosen on the Planes page, so it is kept in session_state
plane_names = list(planes["name"])
selected = st.session_state.get("selected_plane", "Cirrus Vision SF50 G2+")
plane_name = st.sidebar.selectbox(
    "Plane",
    plane_names,
    index=plane_names.index(selected) if selected in plane_names else 0,
)
st.session_state["selected_plane"] = plane_name
plane = planes[planes["name"] == plane_name].iloc[0]
st.sidebar.caption(
    f"Cruises at {plane['cruise_speed_kmh']:,} km/h, "
    f"up to {plane['range_km']:,} km per flight."
)
st.sidebar.page_link("pages/planes_catalogue.py", label="Compare all planes", icon="✈")
st.sidebar.caption(
    "Every stop adds 1 hour of refuelling, every border crossing 1 hour of customs."
)

goal = st.sidebar.radio(
    "Find the route with",
    ["Fewest stops", "Shortest time"],
    help="The route with the fewest stops is not always the fastest one.",
)

# A button is True only in the rerun started by the click: the result is saved
# in session_state, so it stays on screen and the details page can read it
if st.sidebar.button("Find route", type="primary", width="stretch"):
    start_row = position[labels[start_label]]
    end_row = position[labels[end_label]]

    with st.spinner("Searching for the route..."):
        if goal == "Fewest stops":
            rows = min_stops_route(matrix, start_row, end_row, plane["range_km"])
        else:
            rows, _ = fastest_route(
                matrix,
                countries,
                start_row,
                end_row,
                plane["range_km"],
                plane["cruise_speed_kmh"],
            )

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

result = st.session_state.get("result")

if result is None:
    st.info(
        "Choose where to fly from and to, pick a plane, then select **Find route**."
    )

elif result["path"] is None:
    start = airports.iloc[position[result["start"]]]
    end = airports.iloc[position[result["end"]]]
    route_header(start, end, "no route")
    st.warning(
        f"The {result['plane']} cannot reach this airport: with a range of "
        f"{result['range']:,} km, some of the flights needed are too long. "
        "Try a plane with a longer range."
    )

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

    st.caption(
        f"{result['goal']} route, flown with the {result['plane']} "
        f"({result['range']:,} km range)."
    )
    st.plotly_chart(
        route_map(airports, result["path"], theme=app_theme()),
        width="stretch",
        theme=None,
    )
    st.page_link(
        "pages/trip_details.py",
        label="See every flight, stop and customs check",
        icon="🧾",
    )

# Uses the departure and plane of the sidebar, so it works before any search
st.divider()
st.subheader("Farthest airport you can reach")
st.write(f"From {start_label}, with the {plane_name}.")

max_flights = st.slider(
    "Maximum number of flights", 1, 20, 10, help="1 means a direct flight only"
)

departure = position[labels[start_label]]
far, far_flights, far_km = farthest_airport(
    matrix, departure, plane["range_km"], max_flights
)
far_row = airports.iloc[far]

with st.container(border=True):
    c1, c2, c3 = st.columns(3)
    c1.metric("Airport", airport_code(far_row))
    c2.metric("Distance in a straight line", f"{far_km:,.0f} km")
    c3.metric("Flights needed", far_flights)
    st.caption(f"{far_row['name']}, {far_row['iso_country']}")

far_path = min_stops_route(matrix, departure, far, plane["range_km"])
if len(far_path) > 1:
    st.plotly_chart(
        route_map(airports, list(airports["ident"].iloc[far_path]), theme=app_theme()),
        width="stretch",
        theme=None,
    )
"""
Charts of the project: the map of a route and the time of each flight.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from island_hopper.travel_time import format_hours

# Colours of the map for the light and dark themes of the app
PALETTES = {
    "dark": {
        "ocean": "#0B1626",
        "land": "#24384F",
        "borders": "#3A5270",
        "route": "#F2A93B",
        "shadow": "#8A9BB0",
        "point": "#FFFFFF",
    },
    "light": {
        "ocean": "#FFFFFF",
        "land": "#E3E3E3",
        "borders": "#BDBDBD",
        "route": "#D62828",
        "shadow": "#9A9A9A",
        "point": "#222222",
    },
}

# Colours of the time breakdown chart, checked for colour-blind readers
TIME_COLORS = {
    "dark": {
        "In the air": "#d28e05",
        "Customs": "#338ced",
        "Refuelling": "#00a888",
        "surface": "#0F1C2E",
        "text": "#E8EEF5",
        "grid": "rgba(232, 238, 245, 0.12)",
    },
    "light": {
        "In the air": "#f2a600",
        "Customs": "#257de0",
        "Refuelling": "#00b894",
        "surface": "#F5F8FB",
        "text": "#0F1C2E",
        "grid": "rgba(15, 28, 46, 0.10)",
    },
}


def arc_points(lat1, lon1, lat2, lon2, n=60, height=0.2):
    """
    Points of a flight drawn as an arch on a flat map.

    The ground line is the straight segment between the two airports. The
    arch is the same segment, with each point moved north following a
    parabola: no lift at the airports, maximum lift in the middle,
    proportional to the length of the flight. Longitudes go the short way
    round: a flight from 175°E to 176°W crosses the date line (9°) instead
    of the whole map (351°).

    Parameters
    ----------
    lat1, lon1 : float
        Departure airport, in decimal degrees.
    lat2, lon2 : float
        Arrival airport, in decimal degrees.
    n : int, optional
        Number of points of the line.
    height : float, optional
        Maximum lift, as a fraction of the length of the flight.

    Returns
    -------
    tuple of numpy.ndarray
        ``lat`` and ``lon`` of the ground line, and ``lat_arch``, the
        latitudes of the arch (same longitudes as the ground line).
    """
    t = np.linspace(0, 1, n)

    # shortest longitude difference, between -180 and 180 degrees
    dlon = (lon2 - lon1 + 180) % 360 - 180

    lat = lat1 + (lat2 - lat1) * t
    lon = lon1 + dlon * t
    lon = (lon + 180) % 360 - 180

    lift = height * np.hypot(lat2 - lat1, dlon) * 4 * t * (1 - t)
    lat_arch = np.minimum(lat + lift, 89)
    return lat, lon, lat_arch


def route_map(airports, path, theme="dark"):
    """
    Map of a route, with each flight as an arch over its shadow.

    The map is flat (equirectangular) and zoomed on the route with a margin
    of 10 degrees. The departure and arrival are drawn bigger, the plane
    symbol marks the arrival, and the name and code of each airport are
    shown on hover.

    Parameters
    ----------
    airports : pandas.DataFrame
        Table from ``airports_data.airports_clean``.
    path : list of str
        Airport idents, from start to end.
    theme : {"dark", "light"}, optional
        Colours of the map (see ``PALETTES``).

    Returns
    -------
    plotly.graph_objects.Figure
        The map, zoomed on the route.
    """
    colors = PALETTES[theme]

    # .loc keeps the order of the path (isin would keep the order of the table)
    route = airports.set_index("ident").loc[path]

    labels = [
        f"{row['name']} ({row['iata_code'] if pd.notna(row['iata_code']) else ident})"
        for ident, row in route.iterrows()
    ]

    fig = go.Figure()
    all_lat = list(route["latitude_deg"])
    all_lon = list(route["longitude_deg"])

    for i in range(len(route) - 1):
        a, b = route.iloc[i], route.iloc[i + 1]
        lat, lon, lat_arch = arc_points(
            a["latitude_deg"], a["longitude_deg"], b["latitude_deg"], b["longitude_deg"]
        )
        all_lat.extend(lat_arch)
        fig.add_trace(
            go.Scattergeo(
                lat=lat,
                lon=lon,
                mode="lines",
                hoverinfo="skip",
                line={"width": 1, "color": colors["shadow"], "dash": "dot"},
            )
        )
        fig.add_trace(
            go.Scattergeo(
                lat=lat_arch,
                lon=lon,
                mode="lines",
                hoverinfo="skip",
                line={"width": 2, "color": colors["route"]},
            )
        )

    sizes = [6] * len(route)
    sizes[0] = sizes[-1] = 10
    fig.add_trace(
        go.Scattergeo(
            lat=route["latitude_deg"].tolist(),
            lon=route["longitude_deg"].tolist(),
            mode="markers",
            marker={"size": sizes, "color": colors["point"]},
            text=labels,
            hoverinfo="text",
        )
    )

    fig.add_trace(
        go.Scattergeo(
            lat=[route["latitude_deg"].iloc[-1]],
            lon=[route["longitude_deg"].iloc[-1]],
            mode="text",
            text=["✈"],
            textfont={"size": 24, "color": colors["route"]},
            textposition="top center",
            hoverinfo="skip",
        )
    )

    margin = 10
    fig.update_geos(
        projection_type="equirectangular",
        showocean=True,
        oceancolor=colors["ocean"],
        showland=True,
        landcolor=colors["land"],
        showcountries=True,
        countrycolor=colors["borders"],
        showcoastlines=False,
        showframe=False,
        bgcolor="rgba(0,0,0,0)",
        lonaxis_range=[
            max(min(all_lon) - margin, -180),
            min(max(all_lon) + margin, 180),
        ],
        lataxis_range=[max(min(all_lat) - margin, -90), min(max(all_lat) + margin, 90)],
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        height=600,
        showlegend=False,
    )
    return fig


def time_breakdown(legs, leg_labels, theme="dark"):
    """
    Time of each flight, split into time in the air, customs and refuelling.

    One stacked horizontal bar per flight, first flight on top. A thin line
    in the background colour separates the segments, and the times are shown
    on hover as rounded text.

    Parameters
    ----------
    legs : pandas.DataFrame
        Table from ``travel_time.route_legs``.
    leg_labels : list of str
        One label per flight, e.g. ``"1. MXP → ATH"``.
    theme : {"dark", "light"}, optional
        Colours of the chart (see ``TIME_COLORS``).

    Returns
    -------
    plotly.graph_objects.Figure
        The chart, whose height grows with the number of flights.
    """
    colors = TIME_COLORS[theme]
    parts = [
        ("flight_h", "In the air"),
        ("customs_h", "Customs"),
        ("refuel_h", "Refuelling"),
    ]

    fig = go.Figure()
    for column, name in parts:
        fig.add_trace(
            go.Bar(
                y=leg_labels,
                x=legs[column],
                name=name,
                orientation="h",
                marker={
                    "color": colors[name],
                    "line": {"width": 2, "color": colors["surface"]},
                },
                customdata=[format_hours(h) for h in legs[column]],
                hovertemplate=f"{name}: %{{customdata}}<extra>%{{y}}</extra>",
            )
        )

    fig.update_layout(
        barmode="stack",
        bargap=0.4,
        height=110 + 34 * len(legs),
        margin={"l": 0, "r": 0, "t": 10, "b": 0},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": colors["text"]},
        legend={
            "orientation": "h",
            "x": 0,
            "y": 1.02,
            "yanchor": "bottom",
            "title": None,
        },
        xaxis={"title": "Hours", "gridcolor": colors["grid"], "zeroline": False},
        yaxis={"autorange": "reversed"},
    )
    return fig

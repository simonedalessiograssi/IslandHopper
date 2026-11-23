"""Plot the routes and airports on a map."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go

# Colours of the map for each theme.
PALETTES = {
    "dark": {
        "ocean": "#000000",
        "land": "#3a3a3a",
        "borders": "#5a5a5a",
        "route": "#ffb703",
        "shadow": "#8a8a8a",
        "point": "#ffffff",
    },
    "light": {
        "ocean": "#ffffff",
        "land": "#e3e3e3",
        "borders": "#bdbdbd",
        "route": "#d62828",
        "shadow": "#9a9a9a",
        "point": "#222222",
    },
}


def arc_points(lat1, lon1, lat2, lon2, n=60, height=0.2):
    """
    Build the points of a flight drawn as an arch on a flat map.

    The ground line is the straight segment between the two airports.
    The arch is the same segment, with each point moved
    up following a parabola: no lift at the airports,
    maximum lift in the middle, proportional to the length of the flight.

    Parameters:
    - lat1, lon1: departure airport
    - lat2, lon2: arrival airport
    - n: number of points of the line
    - height: maximum lift, as a fraction of the length of the flight

    Returns:
    - lat, lon: points of the ground line (the shadow)
    - lat_arch: latitudes of the arch (same longitudes as the ground line)
    """
    t = np.linspace(0, 1, n)
    lat = lat1 + (lat2 - lat1) * t
    lon = lon1 + (lon2 - lon1) * t
    lift = height * np.hypot(lat2 - lat1, lon2 - lon1) * 4 * t * (1 - t)
    lat_arch = np.minimum(lat + lift, 89)  # stay inside the map
    return lat, lon, lat_arch


def route_map(airports, path, theme="dark"):
    """
    Draw the route on a flat map, with each flight as an arch over its shadow.

    Parameters:
    - airports: table from airports_clean()
    - path: list of airport idents, from start to end (output of the route functions)
    - theme: "dark" or "light" (see PALETTES)

    Returns:
    - a Plotly figure
    """
    colors = PALETTES[theme]

    # 1. Rows of the airports in the route, IN THE ORDER of the path
    route = airports.set_index("ident").loc[path]

    # 2. Text to show on hover: name and code (iata_code can be missing: use ident then)
    labels = [
        f"{row['name']} ({row['iata_code'] if pd.notnull(row['iata_code']) else ident})"
        for ident, row in route.iterrows()
    ]

    fig = go.Figure()
    all_lat = list(route["latitude_deg"])
    all_lon = list(route["longitude_deg"])

    # 3. One shadow and one arch for each flight
    for i in range(len(route) - 1):
        a, b = route.iloc[i], route.iloc[i + 1]
        lat, lon, lat_arch = arc_points(a["latitude_deg"], a["longitude_deg"],
                                        b["latitude_deg"], b["longitude_deg"])
        all_lat.extend(lat_arch)
        fig.add_trace(go.Scattergeo(
            lat=lat, lon=lon, mode="lines", hoverinfo="skip",
            line=dict(width=1, color=colors["shadow"], dash="dot"),
        ))
        fig.add_trace(go.Scattergeo(
            lat=lat_arch, lon=lon, mode="lines", hoverinfo="skip",
            line=dict(width=2, color=colors["route"]),
        ))

    # 4. The airports (start and end a bit bigger)
    sizes = [6] * len(route)
    sizes[0] = sizes[-1] = 10
    fig.add_trace(go.Scattergeo(
        lat=route["latitude_deg"].tolist(),
        lon=route["longitude_deg"].tolist(),
        mode="markers",
        marker=dict(size=sizes, color=colors["point"]),
        text=labels,
        hoverinfo="text",
    ))

    # 5. The plane at the last airport shown
    fig.add_trace(go.Scattergeo(
        lat=[route["latitude_deg"].iloc[-1]],
        lon=[route["longitude_deg"].iloc[-1]],
        mode="text",
        text=["✈"],
        textfont=dict(size=24, color=colors["route"]),
        textposition="top center",
        hoverinfo="skip",
    ))

    # 6. Look of the map: flat, zoomed on the route, colours of the theme
    margin = 10  # degrees around the route
    fig.update_geos(
        projection_type="equirectangular",
        showocean=True, oceancolor=colors["ocean"],
        showland=True, landcolor=colors["land"],
        showcountries=True, countrycolor=colors["borders"],
        showcoastlines=False,
        showframe=False,
        bgcolor="rgba(0,0,0,0)",
        lonaxis_range=[max(min(all_lon) - margin, -180), min(max(all_lon) + margin, 180)],
        lataxis_range=[max(min(all_lat) - margin, -90), min(max(all_lat) + margin, 90)],
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=0, b=0),
        height=600,
        showlegend=False,
    )

    return fig
"""Page 3: the planes in the database; pick one to plan a journey with it."""

import streamlit as st

from IslandHopper.planes_data import load_planes, plane_photo


@st.cache_data
def get_planes():
    return load_planes()


planes = get_planes()
selected = st.session_state.get("selected_plane")

st.title("✈ Planes")
st.write("From a 1940s trainer to a supersonic airliner. Pick a plane to plan your journey with it.")

# Sorting
c1, c2 = st.columns([2, 1])
sort_by = c1.radio("Sort by", ["Range", "Speed", "Occupants", "Name"], horizontal=True)
order = c2.radio("Order", ["Ascending", "Descending"], horizontal=True)
sort_column = {"Range": "range_km", "Speed": "cruise_speed_kmh",
               "Occupants": "max_occupants_including_pilot", "Name": "name"}[sort_by]
shown = planes.sort_values(sort_column, ascending=(order == "Ascending"))

# One card per plane, three per row
columns = st.columns(3)
for i, (_, plane) in enumerate(shown.iterrows()):
    with columns[i % 3].container(border=True):
        photo = plane_photo(plane)
        if photo:
            st.image(photo, width="stretch")
        else:
            st.caption("Photo coming soon")

        st.subheader(plane["name"])
        st.caption(plane["category"])

        # A Markdown table: it shows the full numbers, unlike st.metric in narrow columns
        st.markdown(
            "| | |\n"
            "|---|---:|\n"
            f"| Cruising speed | {plane['cruise_speed_kmh']:,} km/h |\n"
            f"| Range per flight | {plane['range_km']:,} km |\n"
            f"| People on board | {plane['max_occupants_including_pilot']} |"
        )
        st.caption(plane["typical_or_stated_capacity"])

        if plane["name"] == selected:
            st.button("Selected for your journey", key=f"pick_{plane['icao']}",
                      disabled=True, width="stretch")
        elif st.button("Fly this plane", key=f"pick_{plane['icao']}", width="stretch"):
            st.session_state["selected_plane"] = plane["name"]
            st.switch_page("pages/route_finder.py")

# Picture licences ask for the author to be credited where the picture is shown
with st.expander("Picture credits"):
    for _, plane in planes.iterrows():
        if plane_photo(plane):
            st.caption(f"{plane['name']}: {plane['picture_author']}, {plane['picture_license']}, "
                       "via Wikimedia Commons")

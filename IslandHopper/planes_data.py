"""Load the planes database (assets/planes.csv)."""

import pandas as pd

planes_file = "data/planes.csv"


def load_planes(path = planes_file):
    """
    Load the planes database.

    Returns:
    - table with one row per plane. The route search uses
      cruise_speed_kmh (cruising speed) and range_km (maximum range).
    """
    planes = pd.read_csv(path)

    # Check the two values used by the route search
    if (planes["cruise_speed_kmh"] <= 0).any() or (planes["range_km"] <= 0).any():
        raise ValueError("Every plane needs a positive speed and range.")

    return planes


def plane_photo(plane):
    """Return the picture URL of a plane (a row of the table), or None if missing."""
    url = plane["picture_url"]
    if pd.isna(url) or url == "":
        return None
    return url


if __name__ == "__main__":
    planes = load_planes()
    print(planes[["name", "cruise_speed_kmh", "range_km"]])

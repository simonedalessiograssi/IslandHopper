"""
Load the planes database.
"""

import pandas as pd

PLANES_FILE = "Data/planes.csv"


def load_planes(path=PLANES_FILE):
    """
    Load the planes database.

    Parameters
    ----------
    path : str, optional
        Path of the planes CSV file, relative to the root of the repository.

    Returns
    -------
    pandas.DataFrame
        One row per plane. The route searches use ``cruise_speed_kmh``
        (cruising speed) and ``range_km`` (maximum distance of one flight).

    Raises
    ------
    ValueError
        If a plane has a speed or a range that is not positive: a speed of 0
        would divide by zero when computing flight times.
    """
    planes = pd.read_csv(path)
    if (planes["cruise_speed_kmh"] <= 0).any() or (planes["range_km"] <= 0).any():
        raise ValueError("Every plane needs a positive speed and range.")
    return planes


def plane_photo(plane):
    """
    Picture of a plane.

    Parameters
    ----------
    plane : pandas.Series
        One row of the table returned by ``load_planes``.

    Returns
    -------
    str or None
        URL of the picture on Wikimedia Commons, or None if there is none.
    """
    url = plane["picture_url"]
    if pd.isna(url) or url == "":
        return None
    return url


if __name__ == "__main__":
    planes = load_planes()
    print(planes[["name", "cruise_speed_kmh", "range_km"]])

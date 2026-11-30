"""
Load and clean the OurAirports dataset.
"""

import pandas as pd

AIRPORTS_FILE = "Data/airports.csv"
AIRPORT_TYPES = ["large_airport", "medium_airport"]
USEFUL_COLUMNS = [
    "ident",
    "name",
    "type",
    "latitude_deg",
    "longitude_deg",
    "iso_country",
    "municipality",
    "iata_code",
]


def airports_clean(path=AIRPORTS_FILE):
    """
    Load the airports file and keep the airports the plane can land at.

    Only large and medium airports are kept, with the columns used by the
    project. Rows without coordinates or country, and entries marked as
    duplicates in their name, are removed.

    Parameters
    ----------
    path : str, optional
        Path of the OurAirports ``airports.csv`` file, relative to the root
        of the repository. The folder name is case-sensitive on macOS and
        Linux.

    Returns
    -------
    pandas.DataFrame
        One row per airport, with the columns in ``USEFUL_COLUMNS`` and an
        index from 0 to n - 1, so that row ``i`` of the table is row ``i``
        of the distance matrix.
    """
    # "NA" is the country code of Namibia: by default pandas reads it as missing
    df = pd.read_csv(path, keep_default_na=False, na_values=[""])

    df = df[df["type"].isin(AIRPORT_TYPES)]
    df = df[USEFUL_COLUMNS]
    df = df.dropna(subset=["latitude_deg", "longitude_deg", "iso_country"])
    df = df[~df["name"].str.contains("duplicate", case=False, na=False)]
    return df.reset_index(drop=True)


def airport_labels(airports):
    """
    Build the labels shown in the airport menus of the app.

    Parameters
    ----------
    airports : pandas.DataFrame
        Table returned by ``airports_clean``.

    Returns
    -------
    dict of str to str
        ``{label: ident}``, e.g.
        ``{"Milan Malpensa International Airport (MXP), IT": "LIMC"}``. The
        label uses the IATA code when there is one, the ident otherwise, and
        ends with the country code.
    """
    codes = airports["iata_code"].fillna(airports["ident"])
    labels = airports["name"] + " (" + codes + "), " + airports["iso_country"]
    return dict(zip(labels, airports["ident"], strict=True))


def airport_code(airport):
    """
    Code to show for an airport.

    Parameters
    ----------
    airport : pandas.Series
        One row of the table returned by ``airports_clean``.

    Returns
    -------
    str
        The IATA code when there is one (e.g. ``"MXP"``), the ident
        otherwise.
    """
    if isinstance(airport["iata_code"], str) and airport["iata_code"]:
        return airport["iata_code"]
    return airport["ident"]


if __name__ == "__main__":
    airports = airports_clean()
    print(airports.shape)
    print(airports.head())
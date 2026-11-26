'''

Calculate the distance between two airports using the Haversine formula.

'''

import numpy as np


def haversine_array(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between a point 
    and an array of points on the earth (specified in decimal degrees)

    """
    # convert decimal degrees to radians 
    lat1, lon1 = np.radians(lat1), np.radians(lon1)
    lat2, lon2 = np.radians(lat2), np.radians(lon2)

    # haversine formula 
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(a)) 

    # Radius of earth in kilometers is 6371
    km = 6371 * c
    return km


def distance_matrix(lat, lon):
    """
    Distances (km) between every pair of airports: a symmetric n x n matrix with 0 on the diagonal.
    """
    n = len(lat)
    matrix = np.empty((n, n), dtype=np.float32)
    for i in range(n):
        matrix[i] = haversine_array(lat[i], lon[i], lat, lon)
    return matrix
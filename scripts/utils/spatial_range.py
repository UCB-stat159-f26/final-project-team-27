import pandas as pd
import math

def spatial_range(data, latitude=37.86582679128436, longitude=-122.25702927507311, radius=0.00504):
    """
    Constrains a dataset::DataFrame to a circular neighborhood of incidents that occurred within an approximate ~561 meter radius of 
    the provided latitude and longitude. Assumes that the radius is defined by the longitude degrees, and adjusts the latitude's radius equivalently. 
    Returns: 
        df::DataFrame 
    """
    # check if supplied latitude and longitude are valid 
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180): 
        raise ValueError(f"Center defined by lat={latitude} and long={longitude} is invalid.") 
    if not math.isfinite(radius) or radius < 0:
        raise ValueError(f"Radius={radius} must be finite and positive.")

    data_lat = pd.to_numeric(data["Latitude"], errors="coerce")
    data_long = pd.to_numeric(data["Longitude"], errors="coerce")

    # calculate displacement from the center for lat and long
    lat_diff = data_lat - latitude
    long_diff = (data_long - longitude) * math.cos(math.radians(latitude))
    within = lat_diff ** 2 + long_diff ** 2 <= radius ** 2
    
    # constrain data 
    df = data.loc[(within).fillna(False)].copy()

    return df
import pandas as pd

from utils import spatial_to_coords as spatial

def add_spatial_columns(data):
    """
    Function to append the 4 spatial_to_coords columns for location information onto clean datasets.
    Input must be a csv, only expecting the ones in the clean data folder. 
    """
    coords = spatial.convert_to_coords(data)

    # check if dataset is still the same shape 
    if len(coords) != len(data) or not coords.index.equals(data.index):
        raise ValueError("Number of rows in dataset and number of coordinate rows are not equal.")

    # set rows that did not pass the spatial coordinate processing rules to location type "other"
    rejected = spatial.rejected_mask(coords)
    coords.loc[rejected, "LocationType"] = "other"

    # stop data has columns Lat/Long, so this will supply missing Lat/Long values if they're (0,0) or missing
    # as long as it has sufficient location information (like intersections, block descriptions...)
    coordinate_columns = [column for column in data.columns
        if "".join(str(column).split()).replace("_", "").lower() in {"latitude", "longitude"}
    ]

    result = data.drop(columns=coordinate_columns).copy()
    for column in spatial.OUTPUT_COLUMNS:
        result[column] = coords[column].array

    return result

def main():
    PATH_TO_CLEAN_DATA = "data/clean/"
    files = ["arrests_data.csv", "stop_data.csv", "use_of_force_data.csv"]
    cleaned = {filename : pd.read_csv(PATH_TO_CLEAN_DATA + filename, dtype="string", keep_default_na=False)
    for filename in files}

    processed = {filename : add_spatial_columns(data) for filename, data in cleaned.items()}

    for filename, data in processed.items():
        data.to_csv(PATH_TO_CLEAN_DATA + filename, index=False, na_rep="")

        rejected = spatial.rejected_mask(data)

        # check the shapes to make sure they are consistent
        print(filename, {
            "rows": len(data),
            "columns": len(data.columns),
            "with_coordinates": int((~rejected).sum()),
            "without_coordinates": int(rejected.sum()),
        })

if __name__ == "__main__": 
    main()

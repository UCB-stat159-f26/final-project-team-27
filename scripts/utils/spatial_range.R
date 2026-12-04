#' @title Constrain dataset to a spatial range
#' @description Constrains a dataset to a circular neighborhood of incidents that occurred within an approximate ~561 meter radius of the provided latitude and longitude. 
#' Assumes that the radius is defined by the longitude degrees, and adjusts the latitude's radius equivalently. 
#' @param data Dataframe containing dataset to be analyzed
#' @param latitude Latitude of the central point, in degrees
#' @param longitude Longitude of the central point, in degrees
#' @param radius Radius around the central point to constrain the dataset to, in degrees
#' @return Dataframe filtered for the provided location 
#' @examples
#' spatial_range(df)
#' spatial_range(df, 37.5, -122.5, 0.005)
spatial_range = function(data, latitude=37.86582679128436, longitude=-122.25702927507311, radius=0.00504) {
    # check if supplied latitude and longitude are valid 
    if (!((-90 <= latitude) & (latitude <= 90) & (-180 <= longitude) & (longitude <= 180))) {
        stop(glue::glue("Center defined by lat={latitude} and long={longitude} is invalid."))
    } else if (!(is.finite(radius)) | radius < 0) {
        stop(glue::glue("Radius={radius} must be finite and positive."))
    }  

    data |>
        # calculate displacement from the center for lat and long
        mutate(
            lat_diff = Latitude - latitude,
            long_diff = (Longitude - longitude) * cos(pracma::deg2rad(latitude))
        ) |>
        # constrain data 
        filter((lat_diff^2 + long_diff^2) <= (radius^2)) |>
        select(-lat_diff, -long_diff)
}
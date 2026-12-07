import pandas as pd
import matplotlib.pyplot as plt
import math, requests

from io import BytesIO
from matplotlib.lines import Line2D
from matplotlib.offsetbox import AnnotationBbox, DrawingArea
from matplotlib.patches import Ellipse, Patch, Wedge
from matplotlib.ticker import MaxNLocator
from .spatial_range import spatial_range

MAP_SERVICE = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/"
    "World_Street_Map/MapServer"
)

### PUBLIC FUNCTION(S) ###

def type_to_map(data, type_column, datetime_column, locations, types,
    closure="2024-01-04", years=2, radius=0.00504, radius_scale=1.0, count_label="Records"
):
    """
    Maps selected categories before and after a closure date, with one
    side-by-side figure per location. Each input row counts once; no event IDs are deduplicated.
    Bubble area represents row count, and colored slices show category shares. 
    Missing/unparseable dates and unusable coordinates are excluded. The input DataFrame is unchanged. 

    Inputs:
        data::DataFrame with type_column, datetime_column, Latitude, Longitude.
        datetime_column values must include UTC offsets or be timezone-aware.
        locations::dict containing {location name: (latitude, longitude)}.
        types::list of category values in the desired legend order.
        closure::date interpreted at midnight in America/Los_Angeles.
        years::positive integer giving calendar years on each side of closure,
            or None to use the full local-calendar-date coverage of the input.
        radius::latitude-equivalent degrees, using the spatial_range convention.
            The default radius is approximately 561 meters around Berkeley.
        radius_scale::positive multiplier for bubble radii.
        count_label::string describing the input rows, e.g. "Offense records".

    Returns:
        dict containing {location name: matplotlib Figure}.
        Figures are returned for explicit display in the notebook.
    """
    # checks on the input data
    if not isinstance(data, pd.DataFrame): raise TypeError("data must be a pandas DataFrame")
    required = [type_column, datetime_column, "Latitude", "Longitude"]
    missing = [column for column in required if column not in data.columns]
    if missing: raise ValueError(f"Missing required columns: {missing}")
    if years is not None and (not isinstance(years, int) or years < 1):
        raise ValueError("years must be a positive integer or None")
    if not math.isfinite(radius) or radius <= 0: raise ValueError("radius must be finite and positive")
    if not math.isfinite(radius_scale) or radius_scale <= 0: raise ValueError("radius_scale must be finite and positive")
    if not locations: raise ValueError("Supply at least one location")

    # define the type you want to count/map
    types = list(dict.fromkeys(str(value) for value in types))
    if not types: raise ValueError("Supply at least one category")

    # define the comparison windows using Pacific calendar dates
    closure = pd.Timestamp(closure)
    if pd.isna(closure): raise ValueError("closure must be a valid date")

    closure = (
        closure.tz_localize("America/Los_Angeles")
        if closure.tzinfo is None
        else closure.tz_convert("America/Los_Angeles")
    ).normalize()

    if years is not None:
        start = closure - pd.DateOffset(years=years)
        end = closure + pd.DateOffset(years=years)

    # work on a copy so the original cleaned dataset remains unchanged
    df = data.copy()

    df[datetime_column] = pd.to_datetime(
        df[datetime_column].map(local_datetime), utc=True
    ).dt.tz_convert("America/Los_Angeles")

    if years is None:
        dates = df[datetime_column].dropna()
        if dates.empty: raise ValueError("No usable timestamps supplied")
        start = dates.min().normalize()
        end = dates.max().normalize() + pd.DateOffset(days=1)
        if not start < closure < end:
            raise ValueError("Full-data mode requires dates before and after closure")

    df[type_column] = df[type_column].astype("string").fillna("Unknown")

    for column in ["Latitude", "Longitude"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # checks: retain selected types, usable coordinates, and dates within the windows
    valid = (
        df["Latitude"].between(-90, 90)
        & df["Longitude"].between(-180, 180)
        & ~(df["Latitude"].eq(0) & df["Longitude"].eq(0))
        & df[datetime_column].ge(start)
        & df[datetime_column].lt(end)
        & df[type_column].isin(types)
    )

    df = df.loc[valid.fillna(False)].copy()

    if df.empty: raise ValueError("No rows match the selected types, dates, and coordinates")

    # use the same category colors across every location and period
    if len(types) <= 10:
        colors = dict(zip(types, plt.get_cmap("tab10").colors))
    else:
        colors = {
            value: plt.get_cmap("hsv")(i / len(types))
            for i, value in enumerate(types)
        }

    # query map service
    response = requests.get(MAP_SERVICE, params={"f": "json"}, timeout=30)
    response.raise_for_status()
    service_info = response.json()
    if "error" in service_info: raise RuntimeError(service_info["error"])

    attribution = service_info["copyrightText"]
    figures = {}

    for location, center in locations.items():
        latitude, longitude = [float(value) for value in center]

        if not (
            math.isfinite(latitude)
            and math.isfinite(longitude)
            and -90 < latitude < 90
            and -180 <= longitude <= 180
        ):
            raise ValueError(f"Invalid center for {location}")

        # select rows within the same radius used to draw the boundary
        subset = spatial_range(
            df, latitude=latitude, longitude=longitude, radius=radius
        )

        correction = math.cos(math.radians(latitude))
        latitude_padding = 1.2 * radius
        longitude_padding = latitude_padding / correction

        west = longitude - longitude_padding
        east = longitude + longitude_padding
        south = latitude - latitude_padding
        north = latitude + latitude_padding

        # reuse one street background for the before and after panels
        background, extent = get_background([west, south, east, north])

        fig, axes = plt.subplots(1, 2, figsize=(13, 8))
        fig.suptitle(f"{location}: {count_label}", fontsize=15, y=0.985)

        before_end = closure - pd.DateOffset(days=1)
        after_end = end - pd.DateOffset(days=1)

        fig.text(
            0.5, 0.94,
            f"Before: {start:%b %d, %Y}-{before_end:%b %d, %Y} | "
            f"After: {closure:%b %d, %Y}-{after_end:%b %d, %Y}",
            ha="center", fontsize=10
        )

        for ax, period, lower, upper in zip(axes, ["Before", "After"], [start, closure], [closure, end]):
            rows = subset.loc[
                subset[datetime_column].ge(lower)
                & subset[datetime_column].lt(upper)
            ]

            # count rows sharing the same coordinate and category
            counts_at_points = (
                rows.groupby(["Latitude", "Longitude", type_column])
                .size()
                .unstack(type_column, fill_value=0)
                .reindex(columns=types, fill_value=0)
            )

            ax.imshow(background, extent=extent, origin="upper", alpha=0.7, zorder=0)

            for point, counts in counts_at_points.iterrows():
                point_latitude, point_longitude = point

                draw_bubble(ax, point_longitude, point_latitude, counts, colors, radius_scale)

            # adjust longitude degrees so the boundary represents a ground circle
            ax.add_patch(Ellipse(
                (longitude, latitude),
                width=2 * radius / correction, height=2 * radius,
                fill=False, edgecolor="black", linestyle="--", linewidth=1.2, zorder=4
            ))

            ax.scatter(
                [longitude], [latitude],
                marker="*", s=90, color="black", edgecolor="white", linewidth=0.5, zorder=5
            )

            ax.set_xlim(west, east)
            ax.set_ylim(south, north)
            ax.set_aspect(1 / correction)
            ax.set_title(f"{period}: {len(rows):,} {count_label}", fontsize=11)

            ax.set_xlabel("Longitude")
            ax.set_ylabel("Latitude")
            ax.ticklabel_format(useOffset=False, style="plain")
            ax.xaxis.set_major_locator(MaxNLocator(3))
            ax.yaxis.set_major_locator(MaxNLocator(4))
            ax.tick_params(labelsize=8)

        # explain the category colors and the count represented by bubble sizes
        color_handles = [
            Patch(facecolor=colors[value], label=value)
            for value in types
        ]

        fig.legend(
            handles=color_handles,
            loc="lower center",
            bbox_to_anchor=(0.5, 0.08),
            ncol=2, fontsize=9, frameon=False
        )

        size_handles = [
            Line2D(
                [], [], linestyle="none", marker="o",
                markersize=2 * radius_scale * math.sqrt(count),
                markerfacecolor="gray", markeredgecolor="white",
                label=str(count)
            )
            for count in [10, 50, 100]
        ]

        fig.legend(
            handles=size_handles, title=f"{count_label} per bubble",
            loc="lower center", bbox_to_anchor=(0.5, 0.21), ncol=3, 
            fontsize=9, title_fontsize=9, frameon=False, handleheight=2.5
        )

        fig.text(
            0.5, 0.045,
            f"Selected categories only. Dashed boundary = approximately "f"{radius * 111320:.0f} m.\n"
            "Star = selected center; bubble area = row count; "
            "colors = category shares.",
            ha="center", fontsize=8
        )

        fig.text(0.5, 0.012, attribution, ha="center", fontsize=6)

        fig.subplots_adjust(left=0.07, right=0.98, top=0.86, bottom=0.35, wspace=0.22)

        # return each figure for explicit display without duplicate notebook output
        figures[location] = fig
        plt.close(fig)

    return figures


### HELPER FUNCTIONS ###

def local_datetime(value):
    """
    Converts a supplied timestamp to Pacific time.
    Returns: timezone-aware timestamp, or NaT for an unusable value.
    """
    if pd.isna(value): return pd.NaT

    try:
        timestamp = pd.Timestamp(value)
    except (TypeError, ValueError):
        return pd.NaT

    if pd.isna(timestamp): return pd.NaT

    if timestamp.tzinfo is None: raise ValueError("Datetime values must include UTC offsets or timezones")

    return timestamp.tz_convert("America/Los_Angeles")


def get_background(bounds):
    """
    Retrieves a street-map background for the supplied geographic bounds.
    Returns: image array and its longitude/latitude extent.
    """
    response = requests.get(
        MAP_SERVICE + "/export",
        params={
            "bbox": ",".join(str(value) for value in bounds),
            "bboxSR": 4326, "imageSR": 4326, "size": "600,600",
            "format": "png", "f": "json"
        },
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    if "error" in result: raise RuntimeError(result["error"])

    # use the returned extent because the service can adjust the requested bounds
    extent = result["extent"]
    reference = extent["spatialReference"]

    if reference.get("latestWkid", reference.get("wkid")) != 4326:
        raise ValueError("The background must use latitude and longitude")

    image_response = requests.get(result["href"], timeout=30)
    image_response.raise_for_status()

    background = plt.imread(BytesIO(image_response.content), format="png")

    return background, [
        extent["xmin"], extent["xmax"],
        extent["ymin"], extent["ymax"]
    ]


def draw_bubble(ax, longitude, latitude, counts, colors, radius_scale):
    """
    Draws one count-sized bubble at a coordinate, with slices by category.
    """
    total = counts.sum()

    # square-root scaling makes bubble area proportional to the number of rows
    marker_radius = radius_scale * math.sqrt(total)
    drawing = DrawingArea(2 * marker_radius, 2 * marker_radius, 0, 0)
    angle = 0

    for category, count in counts.items():
        if count == 0: continue

        next_angle = angle + 360 * count / total

        drawing.add_artist(Wedge(
            (marker_radius, marker_radius),
            marker_radius, angle, next_angle, facecolor=colors[category], edgecolor="white",
            linewidth=0.2, alpha=0.9
        ))

        angle = next_angle

    ax.add_artist(AnnotationBbox(
        drawing, (longitude, latitude), frameon=False, pad=0,
        box_alignment=(0.5, 0.5), zorder=3
    ))
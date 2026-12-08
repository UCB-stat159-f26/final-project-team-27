import pandas as pd
import pytest

from scripts.utils.spatial_range import spatial_range

# This checks that the circular radius filter keeps the correct rows,
# accounts for longitude scaling, and leaves the original dataframe unchanged.


def test_spatial_range_keeps_rows_within_radius():
    """
    Checks circular filtering, longitude correction, missing coordinates,
    numeric strings, original row indices, and input preservation.
    """
    center = (37.8658, -122.2570)
    radius = 0.00504

    # include inside, outside, missing, and nonnumeric coordinate pairs
    data = pd.DataFrame({
        "Latitude": [
            str(center[0]),
            center[0] + 0.5 * radius,
            center[0],
            center[0] + 1.1 * radius,
            center[0] + 0.8 * radius,
            None,
            center[0]
        ],
        "Longitude": [
            str(center[1]),
            center[1],
            center[1] + 1.1 * radius,
            center[1],
            center[1] + 0.9 * radius,
            center[1],
            "bad"
        ],
        "Incident_Type": [
            "Theft", "Robbery", "Theft", "Robbery",
            "Theft", "Robbery", "Theft"
        ]
    }, index=[7, 4, 4, 2, 9, 8, 5])

    original = data.copy(deep=True)

    result = spatial_range(
        data, latitude=center[0], longitude=center[1], radius=radius
    )

    # only the center, northern inside point, and eastern inside point should stay
    # the eastern point is inside because longitude degrees are scaled at Berkeley
    pd.testing.assert_frame_equal(result, original.iloc[[0, 1, 2]])

    # keep the original row order, duplicate indices, columns, and values
    assert result.index.tolist() == [7, 4, 4]
    pd.testing.assert_frame_equal(data, original)

    # changing the returned subset should not change the original dataframe
    result.loc[7, "Incident_Type"] = "Changed"
    pd.testing.assert_frame_equal(data, original)


@pytest.mark.parametrize("latitude, longitude, radius", [
    (91, -122.2570, 0.00504),
    (37.8658, 181, 0.00504),
    (37.8658, -122.2570, -0.00504),
    (37.8658, -122.2570, float("inf")),
    (37.8658, -122.2570, float("nan"))
])
def test_spatial_range_rejects_invalid_inputs(latitude, longitude, radius):
    """
    Checks that invalid centers and negative or nonfinite radii are rejected.
    """
    data = pd.DataFrame({
        "Latitude": [37.8658],
        "Longitude": [-122.2570]
    })

    # each invalid input combination should raise an error
    with pytest.raises(ValueError):
        spatial_range(
            data, latitude=latitude, longitude=longitude, radius=radius
        )
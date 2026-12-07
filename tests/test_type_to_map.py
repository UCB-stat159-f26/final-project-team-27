import matplotlib
matplotlib.use("Agg")
import pandas as pd
import pytest
from unittest.mock import Mock, patch

from scripts.utils import type_to_map as mapping

# This checks the type of input data is correctly supplied to the function.
# The input deliberately contains duplicate case identifiers, an unselected type, 
# an outside location, and timestamps on either side of the date boundaries. 
# Expected counts are 3 before/1 after for two years, or 4 before/2 after for all dates.

@pytest.mark.parametrize("years, expected", [
    (2, [{"Theft": 2, "Robbery": 1}, {"Theft": 0, "Robbery": 1}]),
    (None, [{"Theft": 3, "Robbery": 1}, {"Theft": 1, "Robbery": 1}])
])
def test_type_to_map_counts_rows_and_applies_filters(years, expected):
    """
    Checks Pacific date boundaries, selected types, radius filtering,
    repeated-row counts, shared-coordinate aggregation, and input preservation.
    """
    center = (37.8658, -122.2570)

    # include date boundaries, an unselected type, and a point outside the radius
    data = pd.DataFrame({
        "Type": [
            "Robbery", "Theft", "Theft", "Robbery",
            "Other", "Theft", "Theft", "Theft"
        ],
        "Datetime": [
            "2022-01-04T08:00:00Z",
            "2024-01-04T07:59:59Z",
            "2024-01-04T07:59:59Z",
            "2024-01-04T08:00:00Z",
            "2024-01-04T08:00:00Z",
            "2024-01-04T08:00:00Z",
            "2026-01-04T08:00:00Z",
            "2022-01-04T07:59:59Z"
        ],
        "Latitude": (
            [center[0]] * 5
            + [center[0] + 0.02]
            + [center[0]] * 2
        ),
        "Longitude": [center[1]] * 8,
        "Case_Number": ["1", "same", "same", "2", "3", "4", "5", "6"]
    })

    original = data.copy(deep=True)

    # replace the map service response and image with known test values
    response = Mock()
    response.json.return_value = {"copyrightText": "Test background"}

    def fake_background(bounds):
        return (
            [[[1.0, 1.0, 1.0]]],
            [bounds[0], bounds[2], bounds[1], bounds[3]]
        )

    # keep the real bubble drawing while recording the counts passed to it
    with (
        patch.object(mapping.requests, "get", return_value=response),
        patch.object(mapping, "get_background", side_effect=fake_background),
        patch.object(mapping, "draw_bubble", wraps=mapping.draw_bubble)
        as draw
    ):
        figures = mapping.type_to_map(
            data=data, type_column="Type", datetime_column="Datetime",
            locations={"Park": center}, types=["Theft", "Robbery"],
            years=years, count_label="Offense records"
        )

    assert list(figures) == ["Park"]
    figure = figures["Park"]

    # count every selected row, including repeated case numbers and all requested dates
    assert [ax.get_title() for ax in figure.axes] == [
        f"Before: {sum(expected[0].values())} Offense records",
        f"After: {sum(expected[1].values())} Offense records"
    ]

    # matching coordinates should be combined into one bubble for each period
    assert [call.args[3].to_dict() for call in draw.call_args_list] == expected

    # check that the figure renders and the original dataframe stays unchanged
    figure.canvas.draw()
    pd.testing.assert_frame_equal(data, original)
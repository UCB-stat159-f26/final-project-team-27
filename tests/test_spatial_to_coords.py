import pandas as pd
from unittest.mock import patch

from scripts.utils import spatial_to_coords as spatial

# This checks that supplied coordinates take priority, (0, 0) triggers geocoding, 
# missing locations remain missing, and row indices are preserved. 
# It checks both matched (M) and tied (T) geocoder statuses.
# It uses small, invented datasets and replaces remote requests with known responses 
# so the tests run without internet access.

def test_convert_to_coords_keeps_and_resolves_locations():
    """
    Checks supplied-coordinate priority, geocoding fallback, missing rows,
    duplicate index preservation, and accepted matched/tied results.
    """
    # include supplied coordinates, a zero placeholder, and a missing location
    data = pd.DataFrame({
        "City": [" berkeley ", "BERKELEY", "Berkeley"],
        "Block_Address": ["37.80;-122.40", "2100 shattuck ave", None],
        "Latitude": [37.87, 0, None], "Longitude": [-122.27, 0, None]
    }, index=[7, 7, 2])

    original = data.copy(deep=True)

    # check that both matched and tied geocoder results can provide coordinates
    for status in ["M", "T"]:
        def fake_fetch(queries, location_type):
            assert queries == ["2100 BLOCK OF SHATTUCK AVE, BERKELEY, CA"]
            assert location_type == "block"

            return [{
                "attributes": {"ResultID": 0, "Status": status, "Addr_type": "StreetMidBlock", "City": "Berkeley"},
                "location": {"x": -122.268, "y": 37.8703},
                "score": 100
            }]
        
        # supply a known response instead of querying the actual geocoder
        with patch.object(
            spatial, "fetch_candidates", side_effect=fake_fetch
        ):
            result = spatial.convert_to_coords(data)

        # check that rows keep their original order and duplicate indices
        assert result.index.equals(data.index)
        assert result.columns.tolist() == spatial.OUTPUT_COLUMNS
        # supplied coordinates should take priority over coordinates in the text
        assert result.iloc[0][["Latitude", "Longitude"]].tolist() == [37.87, -122.27]
        # the zero placeholder should be replaced by the geocoder response
        assert result.iloc[1][["Latitude", "Longitude"]].tolist() == [37.8703, -122.268]
        # only the row without usable location information should stay unresolved
        assert spatial.rejected_mask(result).tolist() == [False, False, True]

        pd.testing.assert_frame_equal(data, original)
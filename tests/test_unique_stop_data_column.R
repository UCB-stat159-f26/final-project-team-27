source("../scripts/utils/unique_stop_data_column.R")
library(testthat)
library(dplyr)

test_that("unique values separated by | are extracted correctly", {
    # this test checks whether the function properly extracts various different ways data is provided in the raw stop data, including:
    # if NA values are stripped
    # if all whitespaces are stripped
    # if 3 or more values in one row are extracted
    # if unique values are correctly extracted
    test_df = tibble(
        id = c(1, 2, 3, 4),
        property_seized = c("Alcohol", "Alcohol|Drug paraphernalia", NA, "Drugs/narcotics  | Suspected stolen property | Drug paraphernalia ")
    )
    expected_unique = sort(c("Alcohol", "Drug paraphernalia", "Drugs/narcotics", "Suspected stolen property"))

    unique_vals = unique_stop_data_column(test_df, "property_seized")
    expect_equal(sort(unique_vals), expected_unique)
})
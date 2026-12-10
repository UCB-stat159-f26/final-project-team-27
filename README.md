# Final Project: Exploratory Analysis of Berkeley Police Data Pre- and Post-Closure of People's Park

**Authors**: Urwa Irfan, Anh Tran, Melanie T. Huynh

**Team:** 27

**Course:** STAT159/259 Fall 2026

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/UCB-stat159-f26/final-project-team-27/main?urlpath=%2Fdoc%2Ftree%2FREADME.md)  [![MyST](https://img.shields.io/badge/launch-MyST-orange)](https://ucb-stat159-f26.github.io/final-project-team-27/)

## Description
This project examines reported offenses, police stops, and use of force in Berkeley pre- and post-closure of People's Park on January 4, 2024. 
Using Berkeley Police Department datasets, we compare spatial and temporal patterns around People's Park, Downtown Berkeley BART, and Target at University Avenue and Sacramento Street. 
We explain the assumptions behind the selected locations and spatial range, then present analyses of each dataset. 
We duly note that this project is observational and exploratory. 
We use the closure of People's Park as a reference date for comparing patterns, without attributing observed trends or differences uniquely to the closure. 
This project was completed for a final assignment for STAT 159/259 at UC Berkeley in Fall 2026.

### Source Data
All source data is taken from the Berkeley Police Department Transparency Hub. 
- [Arrests Data](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search?q=pd%20cases)
- [Use of Force Data](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/datasets/589c81d7e33f49748525c9c9df751ab7/explore )
- [Stop Data (2020 - 2023)](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/datasets/35cc0ccb17ba400b93cba5db5a37b140/about )
- [Stop Data (2024 - Current)](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/datasets/078f7d987228453ca30cf7a99311d8de/about)

## Dependencies

### Environment and packages 
This repository uses a mixed language environment of Python and R. 
The provided `environment.yml` contains the dependencies needed to replicate the analyses. 

Use GNU Make from the project's root:
```bash
make env
make test
make all
make site
make clean
```

**Makefile Targets**

1. `make env`: Creates the stat159-259-team27-final Conda environment using `environment.yml` (or updates it if it already exists) and registers the R kernel (IRkernel) with Jupyter

2. `make test`: Runs the unit tests in `tests/` to verify the standalone spatial and data-processing helper functions before executing the notebooks

3. `make all`: Executes the entire pipeline from cleaning to analysis to reports
   * `process` - Runs the initial data cleaning notebooks (`arrests_data_processing.ipynb`, `force_data_processing.ipynb`, `stop_data_processing.ipynb`)
   * `spatial` - Runs `scripts/spatial_data_processing.py` to append coordinates and standardized location columns to the cleaned datasets
   * `analyze` - Runs the analysis notebooks (`arrests_analysis.ipynb`, `force_analysis.ipynb`, `stops_analysis.ipynb`) to generate all figures and summary tables in `outputs/`
   * `report` - Executes main.ipynb and author_contribs.ipynb to update the final narrative and contribution notebooks

4. `make site`: Renders the static MyST HTML website locally

5. `make clean`: Removes generated cleaned CSVs, output figures/tables, and temporary build caches to be able to run a clean rebuild


## File Structure
```{code} python
final-project-team-27/
    .gitignore
    README.md
    LICENSE.md # GPL v3 license for code
    environment.yml # conda environment file
    main.ipynb # website notebook, main page landed
    author_contribs.ipynb # notebook for author contributions
    Makefile 
    ai-documentation.txt # Use of AI statement
    instructions.md # final project instructions
    data/
        raw/ # Original datasets downloaded from Berkeley PD Transparency Hub
            arrest_2016_current.csv
            use_of_force.csv
            stop_data_2020_2023.csv
            stop_data_2024_current.csv
        clean/ # Processed datasets for analysis with respective codebooks
            arrests_data.csv 
            arrests_data_codebook.md 
            use_of_force_data.csv
            use_of_force_codebook.md
            stop_data.csv 
            stop_data_codebook.md 
    scripts/
        arrests_data_processing.ipynb # preprocess arrests/cases dataset for analysis
        force_data_processing.ipynb # preprocess force dataset for analysis	
        stop_data_processing.ipynb # preprocess stops dataset for analysis
        spatial_data_processing.py # spatial preprocess for all clean datasets
        arrests_analysis.ipynb # notebook for arrests data analysis
        force_analysis.ipynb # notebook for force data analysis
        stops_analysis.ipynb # notebook for stops data analysis
        utils/ 
            spatial_range.py # python script constraining rows of dataset to a spatial range 
            spatial_range.R # R script constraining rows of dataset to a spatial range 
            spatial_to_coords.py # finds latitude/longitude coordinates for all datasets
            type_to_map.py # plots data on spatial map of Berkeley
            unique_stop_data_column.R # extracts individual values where condensed into one row in the stops dataset
    outputs/
        arrests/
            downtown_bart_map.png # map of incidents around downtown BART
            incident_type_share_changes.png # top 8 incidents pre-/post- People's Park closure
            monthly_trends.png # trend of monthly volume of cases and offenses in 3 locations
            peoples_park_map.png # map of incidents around People's Park
            target_map.png # map of incidents around Target on University Ave.
            volume_before_after.png # volume of cases and offenses in 3 locations
        force/
            fig_a_force_before_after_closure.png # avg. and percentage of force usage pre-/post-closure
            fig_b_force_severity_dist.png # level severity breakdown pre-/post-closure
            fig_c_force_severity_reason.png # spread of force severity by reason 
            fig_d_montly_rate_force_reason.png # monthly rate of force reasons by location pre-/post-closure
            normalized_summary_avgactions_forcelevels.csv # table of pre-/post-closure force summary by location
            reason_summary.csv # table of use-of-force reason
            reason_with_closure_summary.csv # table for pre-/post-closure monthly volume summary 
        stops/
            quantity_total_property_seized.png # quantity of top 5 stops with property seized
            quantity_total_stop_results.png # quantity of top 5 stop results
            quantity_total_stops.png # quantity of stops and by type of stop across 3 locations
            relative_change_stop_results.png # relative change in top 5 stop results 
            relative_change_total_stops.csv # table of change in total stops by location
            share_total_property_seized.png # percentage of location's stops with property seized
            share_total_stops.png # percentage of citywide stops by location
    tests/ # testing scripts for utility functions 
        test_spatial_to_coords.py # test for spatial_to_coords.py
        test_type_to_map.py # test for type_to_map.py
        test_spatial_range.py # python test for spatial_range.py
        test_unique_stop_data_column.R # R test for unique_stop_data_column.R
```

## Licensing

The assets in this repository are split under different licenses to ensure maximum reproducibility of this work and any work derived from it:

- **Code:** All source code (`.py`, `.R`, `.ipynb`) is licensed under the [GNU GPL v3 License](LICENSE).

- **Data:** All datasets in the `/data` directory are dedicated to the public domain under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/).

- **Narrative & Visuals:** All documentation, text, and figures (`/outputs`, `.ipynb`) are licensed under [CC BY-SA 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/).

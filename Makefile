ENV_NAME = stat159-259-team27-final
RUN = conda run -n $(ENV_NAME)

.PHONY: env all process spatial analyze report test site clean

# Create the conda environment, or update it if it already exists
env:
	conda env create -f environment.yml || conda env update -f environment.yml --prune
	$(RUN) Rscript -e "IRkernel::installspec(user = FALSE)"

# Run the entire pipeline from start to finish
all: process spatial analyze report
	@echo "Full pipeline completed!"

# 1. Run initial data-cleaning notebooks
process:
	@echo "Step 1 out of 4: Running data processing notebooks"
	@echo "-> Running arrests_data_processing.ipynb..."
	$(RUN) jupyter nbconvert --to notebook --execute --inplace scripts/arrests_data_processing.ipynb
	@echo "-> Running force_data_processing.ipynb..."
	$(RUN) jupyter nbconvert --to notebook --execute --inplace scripts/force_data_processing.ipynb
	@echo "-> Running stop_data_processing.ipynb..."
	$(RUN) jupyter nbconvert --to notebook --execute --inplace scripts/stop_data_processing.ipynb

# 2. Add latitude/longitude and location columns to the cleaned CSVs
spatial:
	@echo "Step 2 out of 4: Adding spatial coordinates to cleaned datasets"
	$(RUN) python scripts/spatial_data_processing.py

# 3. Run analysis notebooks (Python and R) to generate plots and tables
analyze:
	@echo "Step 3 out of 4: Running analysis notebooks"
	@echo "-> Running arrests_analysis.ipynb..."
	$(RUN) jupyter nbconvert --to notebook --execute --inplace scripts/arrests_analysis.ipynb
	@echo "-> Running force_analysis.ipynb..."
	$(RUN) jupyter nbconvert --to notebook --execute --inplace scripts/force_analysis.ipynb
	@echo "-> Running stops_analysis.ipynb..."
	$(RUN) jupyter nbconvert --to notebook --execute --inplace scripts/stops_analysis.ipynb

# 4. Run main narrative and author contributions notebooks
report:
	@echo "Step 4 out of 4: Running report and author contribution notebooks"
	@echo "-> Running main.ipynb..."
	$(RUN) jupyter nbconvert --to notebook --execute --inplace main.ipynb
	@echo "-> Running author_contribs.ipynb..."
	$(RUN) jupyter nbconvert --to notebook --execute --inplace author_contribs.ipynb

# Run unit tests
test:
	@echo "Running unit tests"
	$(RUN) python -m pytest
	$(RUN) Rscript -e "testthat::test_file('tests/test_unique_stop_data_column.R')"

# Build the MyST website locally
site:
	@echo "Building MyST HTML website"
	myst build --html

# Remove generated data, plots, and build files
clean:
	@echo "Cleaning generated data, outputs, and build files"
	rm -rf _build .pytest_cache
	rm -f data/clean/*.csv
	rm -f outputs/*/*.png outputs/*/*.csv
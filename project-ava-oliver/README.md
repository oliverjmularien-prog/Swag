
# Agritrend


## Overview
This is where the conflict would be.
Agritrend analyzes agriculture data from Maine, Vermont, and New Hampshire to help farmers and investors understand trends in the agricultural sector. The tool processes crop and livestock data aggregated from farmers.gov and combines data across all three states to show regional trends.

## Features

- **Regional Analysis**: Combines data from ME, VT, and NH into unified regional trends
- **Year Range Filtering**: Filter analysis to specific year ranges (e.g., 2020-2023)
- **Trend Analysis**: Identify growing, declining, and stable commodities
- **Visualization**: ASCII charts and comparison tables
- **Reporting**: Generate HTML reports with trend summaries
- **Interactive Mode**: Explore data through a command-line interface

## Project Structure

```
agritrend/
├── src/
│   ├── main.py              # Entry point - run this file
│   ├── agritrend.py         # Main application class
│   ├── data_loader.py       # CSV loading and parsing
│   ├── data_analyzer.py     # Trend analysis logic
│   ├── data_visualizer.py   # Visualization coordinator
│   ├── agriculture_record.py # Data record class
│   ├── trend.py             # Trend data class
│   ├── metric.py            # Metric data class
│   ├── data_point.py        # Year/value pairs
│   ├── trend_chart.py       # ASCII trend charts
│   ├── comparison_chart.py  # Comparison tables
│   └── report.py            # Report generation
├── data/
│   └── *.csv                # Place your CSV data file here
├── output/
│   └── *.html               # Generated reports saved here
├── tests/
│   ├── conftest.py          # Pytest configuration and fixtures
│   ├── test_functionality.py # Exhaustive functionality tests
│   └── test_data_accuracy.py # Data verification tests
└── README.md
```

## Usage
### Setup

1. Clone the repository
2. Place your agriculture CSV file in the `data/` folder
   - The application will automatically detect any `.csv` file in that folder

### Create and activate a virtual environment**:
   
   **macOS/Linux:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   
   **Windows:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

4. **Install dependencies from `requirements.txt`**:
   ```bash
   pip install -r requirements.txt
   ```
### Running

From the project root directory:

```bash
cd agritrend/src
python main.py
```

Or from anywhere, specify the full path:

```bash
python /path/to/agritrend/src/main.py
```

The application will automatically find and load the CSV file from the `data/` folder.

### With Specific Data File

```bash
python main.py /path/to/your/data.csv
```

### Interactive Mode Features

After running the initial analysis, enter interactive mode to:
- View summary of all regional trends
- Find top growing/declining commodities
- View specific commodity trends with charts
- Compare multiple commodities side-by-side
- **Set year range filter** (e.g., analyze only 2020-2023)
- **Set state filter** (e.g., analyze only MAINE)
- Clear all filters
- Generate HTML reports
- List all available commodities/states/years

## Example Output

```
============================================================
  AGRITREND SUMMARY - ME/VT/NH Region
============================================================

  📈 Growing: CATTLE, CORN, MAPLE SYRUP, MILK, SHEEP

  📉 Declining: BARLEY, DAIRY PRODUCT TOTALS, HAY

  ➡️  Stable: POTATOES

============================================================
```

## Filtering

You can filter the analysis by year range and/or state(s) in interactive mode:

**Year Range (Option 6):**
```
Enter year range (leave blank for no limit):
  Start year: 2020
  End year: 2023
```

**State Filter (Option 7):**
```
Available States:
  - MAINE
  - NEW HAMPSHIRE
  - VERMONT

Enter state name(s) separated by spaces
Example: MAINE VERMONT  or  NEW HAMPSHIRE MAINE

Enter state(s) (or blank for all): MAINE VERMONT
✓ State filter set: MAINE, VERMONT
```

You can filter by one or multiple states. Invalid state names are caught and reported:
```
Enter state(s): MAINE CALIFORNIA
⚠ Invalid state(s) ignored: CALIFORNIA
✓ State filter set: MAINE
```

Filters can be combined - for example, analyze only MAINE and VERMONT from 2020-2022. Use Option 9 to clear all filters at once.

## Trend Mode Toggle

Switch between two calculation modes (Option 8):

**Overall Mode (default):**
Shows percent change from the first year to the last year in your data range.
```
Top 5 Growing Commodities
  1. CATTLE: +90.9%
  2. BLUEBERRIES: +80.4%
```

**Year-over-Year Mode:**
Shows the average annual percent change across all year transitions.
```
Top 5 Growing Commodities (YoY avg)
  1. HEMP: +353.9%
  2. POTATOES: +106.1%
```

When viewing a specific commodity trend (Option 4), you'll also see the YoY breakdown:
```
Year-over-Year Changes:
  2018 → 2019: -8.4% ↓
  2019 → 2020: +8.2% ↑
  2020 → 2021: -2.4% ↓
```

## Data Source

Maine / Vermont / New Hampshire Crops and Livestock Data
- Aggregated by farmers.gov
- Public domain data
- Years: 2018-2025

## Testing

The project includes a comprehensive test suite in the `tests/` directory:

```bash
# Install pytest
pip install pytest

# Run all tests
cd agritrend
pytest tests/ -v

# Run only functionality tests
pytest tests/test_functionality.py -v

# Run only data accuracy tests
pytest tests/test_data_accuracy.py -v
```

### Test Files

**`tests/test_functionality.py`** (95 tests)
Exhaustively tests all functionality including:
- DataPoint, AgricultureRecord, Metric, Trend classes
- DataLoader CSV parsing and validation
- DataAnalyzer filtering, trend analysis, YoY calculations
- DataVisualizer report generation
- Agritrend integration tests
- Edge cases and error handling

**`tests/test_data_accuracy.py`** (22 tests)
Verifies trend calculations against actual CSV data:
- Data loading accuracy (record counts, years, states, commodities)
- Overall trend calculations (percent change from first to last year)
- Year-over-year trend calculations
- Filtering accuracy (state, year, combined)
- Ranking accuracy (top growing, declining)
- Data integrity verification

**`tests/conftest.py`**
Pytest configuration with shared fixtures for sample data and test setup.

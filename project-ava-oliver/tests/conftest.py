"""
Pytest configuration and fixtures for Agritrend tests.
"""

import sys
import os
import pytest

# Add src directory to path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_point import DataPoint
from agriculture_record import AgricultureRecord
from metric import Metric
from trend import Trend
from data_loader import DataLoader
from data_analyzer import DataAnalyzer
from data_visualizer import DataVisualizer
from agritrend import Agritrend


@pytest.fixture
def sample_data_point():
    """Create a sample DataPoint."""
    return DataPoint(year=2020, value=1000.0)


@pytest.fixture
def sample_data_points():
    """Create a list of sample DataPoints."""
    return [
        DataPoint(year=2018, value=100.0),
        DataPoint(year=2019, value=110.0),
        DataPoint(year=2020, value=105.0),
        DataPoint(year=2021, value=120.0),
        DataPoint(year=2022, value=130.0),
    ]


@pytest.fixture
def sample_record():
    """Create a sample AgricultureRecord."""
    return AgricultureRecord(
        program="SURVEY",
        year=2020,
        state="MAINE",
        county="",
        commodity="CORN",
        data_item="CORN - PRODUCTION, MEASURED IN BU",
        value=50000.0,
        unit="BU"
    )


@pytest.fixture
def sample_records():
    """Create a list of sample AgricultureRecords for testing."""
    records = []
    
    # CORN data for MAINE
    for year, value in [(2018, 100), (2019, 110), (2020, 120), (2021, 130), (2022, 150)]:
        records.append(AgricultureRecord(
            program="SURVEY", year=year, state="MAINE", county="",
            commodity="CORN", data_item="CORN - PRODUCTION, MEASURED IN BU",
            value=value, unit="BU"
        ))
    
    # CORN data for VERMONT
    for year, value in [(2018, 200), (2019, 190), (2020, 180), (2021, 170), (2022, 160)]:
        records.append(AgricultureRecord(
            program="SURVEY", year=year, state="VERMONT", county="",
            commodity="CORN", data_item="CORN - PRODUCTION, MEASURED IN BU",
            value=value, unit="BU"
        ))
    
    # HAY data for MAINE
    for year, value in [(2018, 500), (2019, 500), (2020, 500), (2021, 500), (2022, 500)]:
        records.append(AgricultureRecord(
            program="SURVEY", year=year, state="MAINE", county="",
            commodity="HAY", data_item="HAY - PRODUCTION, MEASURED IN TONS",
            value=value, unit="TONS"
        ))
    
    # POTATOES data for NEW HAMPSHIRE
    for year, value in [(2018, 1000), (2019, 800), (2020, 600), (2021, 400), (2022, 200)]:
        records.append(AgricultureRecord(
            program="SURVEY", year=year, state="NEW HAMPSHIRE", county="",
            commodity="POTATOES", data_item="POTATOES - PRODUCTION, MEASURED IN CWT",
            value=value, unit="CWT"
        ))
    
    return records


@pytest.fixture
def sample_metric(sample_data_points):
    """Create a sample Metric with data points."""
    return Metric(
        data_item="TEST - PRODUCTION",
        unit="UNITS",
        data_points=sample_data_points
    )


@pytest.fixture
def sample_trend():
    """Create a sample Trend."""
    data_points = [
        DataPoint(year=2018, value=100.0),
        DataPoint(year=2019, value=120.0),
        DataPoint(year=2020, value=150.0),
    ]
    metric = Metric(
        data_item="TEST - PRODUCTION",
        unit="UNITS",
        data_points=data_points
    )
    trend = Trend(
        commodity="TEST COMMODITY",
        state="TEST STATE",
        start_year=2018,
        end_year=2020
    )
    trend.add_metric(metric)
    return trend


@pytest.fixture
def data_loader():
    """Create a DataLoader instance."""
    return DataLoader()


@pytest.fixture
def data_analyzer(sample_records):
    """Create a DataAnalyzer with sample records."""
    analyzer = DataAnalyzer(sample_records)
    return analyzer


@pytest.fixture
def data_visualizer(sample_trend):
    """Create a DataVisualizer with a sample trend."""
    visualizer = DataVisualizer([sample_trend])
    return visualizer


@pytest.fixture
def csv_data_path():
    """Get path to the CSV data file in the data directory."""
    import glob
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    csv_files = glob.glob(os.path.join(data_dir, '*.csv'))
    if csv_files:
        return csv_files[0]
    return None

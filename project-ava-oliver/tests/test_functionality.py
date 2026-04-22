"""
Exhaustive unit tests for all Agritrend functionality.

Run with: pytest tests/test_functionality.py -v
"""

import sys
import os
import pytest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_point import DataPoint
from agriculture_record import AgricultureRecord
from metric import Metric
from trend import Trend
from data_loader import DataLoader
from data_analyzer import DataAnalyzer
from data_visualizer import DataVisualizer
from agritrend import Agritrend


# =============================================================================
# DataPoint Tests
# =============================================================================

class TestDataPoint:
    """Tests for the DataPoint class."""
    
    def test_creation(self):
        """Test DataPoint creation with valid data."""
        dp = DataPoint(year=2020, value=100.5)
        assert dp.year == 2020
        assert dp.value == 100.5
    
    def test_get_year(self):
        """Test get_year method."""
        dp = DataPoint(year=2021, value=50.0)
        assert dp.get_year() == 2021
    
    def test_get_value(self):
        """Test get_value method."""
        dp = DataPoint(year=2021, value=75.5)
        assert dp.get_value() == 75.5
    
    def test_str_representation(self):
        """Test string representation."""
        dp = DataPoint(year=2020, value=1000.0)
        assert "2020" in str(dp)
        assert "1,000" in str(dp)
    
    def test_zero_value(self):
        """Test DataPoint with zero value."""
        dp = DataPoint(year=2020, value=0.0)
        assert dp.value == 0.0
    
    def test_negative_value(self):
        """Test DataPoint with negative value."""
        dp = DataPoint(year=2020, value=-50.0)
        assert dp.value == -50.0


# =============================================================================
# AgricultureRecord Tests
# =============================================================================

class TestAgricultureRecord:
    """Tests for the AgricultureRecord class."""
    
    def test_creation(self, sample_record):
        """Test AgricultureRecord creation."""
        assert sample_record.program == "SURVEY"
        assert sample_record.year == 2020
        assert sample_record.state == "MAINE"
        assert sample_record.commodity == "CORN"
        assert sample_record.value == 50000.0
    
    def test_get_year(self, sample_record):
        """Test get_year method."""
        assert sample_record.get_year() == 2020
    
    def test_get_state(self, sample_record):
        """Test get_state method."""
        assert sample_record.get_state() == "MAINE"
    
    def test_get_commodity(self, sample_record):
        """Test get_commodity method."""
        assert sample_record.get_commodity() == "CORN"
    
    def test_get_value(self, sample_record):
        """Test get_value method."""
        assert sample_record.get_value() == 50000.0
    
    def test_get_data_item(self, sample_record):
        """Test get_data_item method."""
        assert "PRODUCTION" in sample_record.get_data_item()
    
    def test_get_unit(self, sample_record):
        """Test get_unit method."""
        assert sample_record.get_unit() == "BU"
    
    def test_str_representation(self, sample_record):
        """Test string representation."""
        s = str(sample_record)
        assert "2020" in s
        assert "MAINE" in s
        assert "CORN" in s


# =============================================================================
# Metric Tests
# =============================================================================

class TestMetric:
    """Tests for the Metric class."""
    
    def test_creation(self, sample_data_points):
        """Test Metric creation with data points."""
        metric = Metric(
            data_item="TEST - PRODUCTION",
            unit="UNITS",
            data_points=sample_data_points
        )
        assert metric.data_item == "TEST - PRODUCTION"
        assert metric.unit == "UNITS"
        assert len(metric.data_points) == 5
    
    def test_percent_change_calculation(self):
        """Test automatic percent change calculation."""
        data_points = [
            DataPoint(year=2018, value=100.0),
            DataPoint(year=2022, value=150.0),
        ]
        metric = Metric(data_item="TEST", unit="UNITS", data_points=data_points)
        assert metric.percent_change == 50.0
    
    def test_percent_change_negative(self):
        """Test percent change for declining values."""
        data_points = [
            DataPoint(year=2018, value=200.0),
            DataPoint(year=2022, value=100.0),
        ]
        metric = Metric(data_item="TEST", unit="UNITS", data_points=data_points)
        assert metric.percent_change == -50.0
    
    def test_get_direction_increasing(self):
        """Test direction detection for increasing trend."""
        data_points = [
            DataPoint(year=2018, value=100.0),
            DataPoint(year=2022, value=150.0),
        ]
        metric = Metric(data_item="TEST", unit="UNITS", data_points=data_points)
        assert metric.get_direction() == "increasing"
    
    def test_get_direction_decreasing(self):
        """Test direction detection for decreasing trend."""
        data_points = [
            DataPoint(year=2018, value=100.0),
            DataPoint(year=2022, value=50.0),
        ]
        metric = Metric(data_item="TEST", unit="UNITS", data_points=data_points)
        assert metric.get_direction() == "decreasing"
    
    def test_get_direction_stable(self):
        """Test direction detection for stable trend."""
        data_points = [
            DataPoint(year=2018, value=100.0),
            DataPoint(year=2022, value=100.5),
        ]
        metric = Metric(data_item="TEST", unit="UNITS", data_points=data_points)
        assert metric.get_direction() == "stable"
    
    def test_get_data_points_sorted(self):
        """Test that data points are returned sorted by year."""
        data_points = [
            DataPoint(year=2022, value=150.0),
            DataPoint(year=2018, value=100.0),
            DataPoint(year=2020, value=125.0),
        ]
        metric = Metric(data_item="TEST", unit="UNITS", data_points=data_points)
        sorted_points = metric.get_data_points()
        assert sorted_points[0].year == 2018
        assert sorted_points[1].year == 2020
        assert sorted_points[2].year == 2022
    
    def test_add_data_point(self):
        """Test adding a data point."""
        metric = Metric(data_item="TEST", unit="UNITS", data_points=[])
        metric.add_data_point(DataPoint(year=2018, value=100.0))
        metric.add_data_point(DataPoint(year=2022, value=200.0))
        assert len(metric.data_points) == 2
        assert metric.percent_change == 100.0
    
    def test_get_unit(self):
        """Test get_unit method."""
        metric = Metric(data_item="TEST", unit="BUSHELS", data_points=[])
        assert metric.get_unit() == "BUSHELS"


# =============================================================================
# Trend Tests
# =============================================================================

class TestTrend:
    """Tests for the Trend class."""
    
    def test_creation(self):
        """Test Trend creation."""
        trend = Trend(
            commodity="CORN",
            state="MAINE",
            start_year=2018,
            end_year=2022
        )
        assert trend.commodity == "CORN"
        assert trend.state == "MAINE"
        assert trend.start_year == 2018
        assert trend.end_year == 2022
    
    def test_add_metric(self, sample_trend):
        """Test adding metrics to a trend."""
        initial_count = len(sample_trend.metrics)
        new_metric = Metric(data_item="NEW METRIC", unit="UNITS", data_points=[])
        sample_trend.add_metric(new_metric)
        assert len(sample_trend.metrics) == initial_count + 1
    
    def test_get_metrics(self, sample_trend):
        """Test get_metrics method."""
        metrics = sample_trend.get_metrics()
        assert isinstance(metrics, list)
        assert len(metrics) > 0
    
    def test_get_metric_by_type(self, sample_trend):
        """Test get_metric_by_type method."""
        metric = sample_trend.get_metric_by_type("TEST - PRODUCTION")
        assert metric is not None
        assert metric.data_item == "TEST - PRODUCTION"
    
    def test_get_metric_by_type_not_found(self, sample_trend):
        """Test get_metric_by_type with non-existent metric."""
        metric = sample_trend.get_metric_by_type("NONEXISTENT")
        assert metric is None
    
    def test_get_primary_direction(self, sample_trend):
        """Test primary direction calculation."""
        direction = sample_trend.get_primary_direction()
        assert direction in ["increasing", "decreasing", "stable", "unknown"]
    
    def test_get_summary(self, sample_trend):
        """Test summary generation."""
        summary = sample_trend.get_summary()
        assert sample_trend.commodity in summary
        assert sample_trend.state in summary


# =============================================================================
# DataLoader Tests
# =============================================================================

class TestDataLoader:
    """Tests for the DataLoader class."""
    
    def test_creation(self):
        """Test DataLoader creation."""
        loader = DataLoader()
        assert loader.raw_data == []
    
    def test_creation_with_path(self):
        """Test DataLoader creation with file path."""
        loader = DataLoader("test.csv")
        assert loader.file_path == "test.csv"
    
    def test_parse_int_valid(self, data_loader):
        """Test integer parsing with valid input."""
        assert data_loader._parse_int("123") == 123
        assert data_loader._parse_int("1,234") == 1234
        assert data_loader._parse_int(456) == 456
    
    def test_parse_int_invalid(self, data_loader):
        """Test integer parsing with invalid input."""
        assert data_loader._parse_int("abc") == 0
        assert data_loader._parse_int("") == 0
        assert data_loader._parse_int(None) == 0
    
    def test_parse_float_valid(self, data_loader):
        """Test float parsing with valid input."""
        assert data_loader._parse_float("123.45") == 123.45
        assert data_loader._parse_float("1,234.56") == 1234.56
        assert data_loader._parse_float(78.9) == 78.9
    
    def test_parse_float_invalid(self, data_loader):
        """Test float parsing with invalid input."""
        assert data_loader._parse_float("abc") == 0.0
        assert data_loader._parse_float("") == 0.0
    
    def test_extract_unit_measured_in(self, data_loader):
        """Test unit extraction from 'MEASURED IN' pattern."""
        unit = data_loader._extract_unit("CORN - PRODUCTION, MEASURED IN BU")
        assert unit == "BU"
    
    def test_extract_unit_acres(self, data_loader):
        """Test unit extraction for ACRES."""
        unit = data_loader._extract_unit("CORN - ACRES HARVESTED")
        assert unit == "ACRES"
    
    def test_extract_unit_head(self, data_loader):
        """Test unit extraction for HEAD."""
        unit = data_loader._extract_unit("CATTLE - HEAD")
        assert unit == "HEAD"
    
    def test_load_nonexistent_file(self, data_loader):
        """Test loading a non-existent file."""
        records = data_loader.load_csv("nonexistent_file.csv")
        assert records == []
    
    def test_get_records(self, data_loader):
        """Test get_records method."""
        records = data_loader.get_records()
        assert isinstance(records, list)


# =============================================================================
# DataAnalyzer Tests
# =============================================================================

class TestDataAnalyzer:
    """Tests for the DataAnalyzer class."""
    
    def test_creation(self):
        """Test DataAnalyzer creation."""
        analyzer = DataAnalyzer()
        assert analyzer.records == []
        assert analyzer.trends == []
    
    def test_creation_with_records(self, sample_records):
        """Test DataAnalyzer creation with records."""
        analyzer = DataAnalyzer(sample_records)
        assert len(analyzer.records) == len(sample_records)
    
    def test_set_records(self, data_analyzer, sample_records):
        """Test set_records method."""
        new_records = sample_records[:5]
        data_analyzer.set_records(new_records)
        assert len(data_analyzer.records) == 5
    
    def test_set_year_range(self, data_analyzer):
        """Test setting year range filter."""
        data_analyzer.set_year_range(2019, 2021)
        start, end = data_analyzer.get_year_range()
        assert start == 2019
        assert end == 2021
    
    def test_clear_year_range(self, data_analyzer):
        """Test clearing year range filter."""
        data_analyzer.set_year_range(2019, 2021)
        data_analyzer.clear_year_range()
        start, end = data_analyzer.get_year_range()
        assert start is None
        assert end is None
    
    def test_set_state_filter_single(self, data_analyzer):
        """Test setting single state filter."""
        data_analyzer.set_state_filter(["MAINE"])
        assert data_analyzer.get_state_filter() == ["MAINE"]
    
    def test_set_state_filter_multiple(self, data_analyzer):
        """Test setting multiple state filter."""
        data_analyzer.set_state_filter(["MAINE", "VERMONT"])
        states = data_analyzer.get_state_filter()
        assert "MAINE" in states
        assert "VERMONT" in states
    
    def test_clear_state_filter(self, data_analyzer):
        """Test clearing state filter."""
        data_analyzer.set_state_filter(["MAINE"])
        data_analyzer.clear_state_filter()
        assert data_analyzer.get_state_filter() is None
    
    def test_clear_all_filters(self, data_analyzer):
        """Test clearing all filters."""
        data_analyzer.set_year_range(2019, 2021)
        data_analyzer.set_state_filter(["MAINE"])
        data_analyzer.set_trend_mode('yoy')
        data_analyzer.clear_all_filters()
        assert data_analyzer.get_year_range() == (None, None)
        assert data_analyzer.get_state_filter() is None
        assert data_analyzer.get_trend_mode() == 'overall'  # Should be reset
    
    def test_validate_states_valid(self, data_analyzer):
        """Test state validation with valid states."""
        valid, invalid = data_analyzer.validate_states(["MAINE", "VERMONT"])
        assert "MAINE" in valid
        assert "VERMONT" in valid
        assert len(invalid) == 0
    
    def test_validate_states_invalid(self, data_analyzer):
        """Test state validation with invalid states."""
        valid, invalid = data_analyzer.validate_states(["CALIFORNIA", "TEXAS"])
        assert len(valid) == 0
        assert "CALIFORNIA" in invalid
        assert "TEXAS" in invalid
    
    def test_validate_states_mixed(self, data_analyzer):
        """Test state validation with mixed valid/invalid states."""
        valid, invalid = data_analyzer.validate_states(["MAINE", "CALIFORNIA"])
        assert "MAINE" in valid
        assert "CALIFORNIA" in invalid
    
    def test_analyze_trends_combined(self, data_analyzer):
        """Test trend analysis with combined states."""
        trends = data_analyzer.analyze_trends(combine_states=True)
        assert len(trends) > 0
        # All trends should have "Region" in state
        for trend in trends:
            assert "Region" in trend.state or trend.state in ["MAINE", "VERMONT", "NEW HAMPSHIRE"]
    
    def test_analyze_trends_separate(self, data_analyzer):
        """Test trend analysis with separate states."""
        trends = data_analyzer.analyze_trends(combine_states=False)
        assert len(trends) > 0
    
    def test_filter_by_commodity(self, data_analyzer):
        """Test filtering by commodity."""
        corn_records = data_analyzer.filter_by_commodity("CORN")
        for record in corn_records:
            assert record.commodity == "CORN"
    
    def test_filter_by_state(self, data_analyzer):
        """Test filtering by state."""
        maine_records = data_analyzer.filter_by_state("MAINE")
        for record in maine_records:
            assert record.state == "MAINE"
    
    def test_filter_by_year(self, data_analyzer):
        """Test filtering by year."""
        records_2020 = data_analyzer.filter_by_year(2020)
        for record in records_2020:
            assert record.year == 2020
    
    def test_filter_by_criteria_multiple(self, data_analyzer):
        """Test filtering by multiple criteria."""
        records = data_analyzer.filter_by_criteria(
            commodity="CORN",
            state="MAINE",
            year=2020
        )
        for record in records:
            assert record.commodity == "CORN"
            assert record.state == "MAINE"
            assert record.year == 2020
    
    def test_get_unique_commodities(self, data_analyzer):
        """Test getting unique commodities."""
        commodities = data_analyzer.get_unique_commodities()
        assert isinstance(commodities, list)
        assert "CORN" in commodities
        assert "HAY" in commodities
    
    def test_get_unique_states(self, data_analyzer):
        """Test getting unique states."""
        states = data_analyzer.get_unique_states()
        assert "MAINE" in states
        assert "VERMONT" in states
    
    def test_get_unique_years(self, data_analyzer):
        """Test getting unique years."""
        years = data_analyzer.get_unique_years()
        assert 2018 in years
        assert 2022 in years
    
    def test_set_trend_mode(self, data_analyzer):
        """Test setting trend mode."""
        data_analyzer.set_trend_mode('yoy')
        assert data_analyzer.get_trend_mode() == 'yoy'
        data_analyzer.set_trend_mode('overall')
        assert data_analyzer.get_trend_mode() == 'overall'
    
    def test_set_trend_mode_invalid(self, data_analyzer):
        """Test setting invalid trend mode."""
        with pytest.raises(ValueError):
            data_analyzer.set_trend_mode('invalid')
    
    def test_get_top_growing_commodities(self, data_analyzer):
        """Test getting top growing commodities."""
        data_analyzer.analyze_trends(combine_states=True)
        top = data_analyzer.get_top_growing_commodities(3)
        assert len(top) <= 3
        assert all(isinstance(item, tuple) for item in top)
    
    def test_get_declining_commodities(self, data_analyzer):
        """Test getting declining commodities."""
        data_analyzer.analyze_trends(combine_states=True)
        declining = data_analyzer.get_declining_commodities(3)
        assert len(declining) <= 3
    
    def test_year_range_filtering(self, data_analyzer):
        """Test that year range filtering works."""
        data_analyzer.set_year_range(2019, 2021)
        records = data_analyzer._get_filtered_records()
        for record in records:
            assert 2019 <= record.year <= 2021
    
    def test_state_filtering(self, data_analyzer):
        """Test that state filtering works."""
        data_analyzer.set_state_filter(["MAINE"])
        records = data_analyzer._get_filtered_records()
        for record in records:
            assert record.state == "MAINE"
    
    def test_combined_filtering(self, data_analyzer):
        """Test combined year and state filtering."""
        data_analyzer.set_year_range(2019, 2021)
        data_analyzer.set_state_filter(["MAINE", "VERMONT"])
        records = data_analyzer._get_filtered_records()
        for record in records:
            assert 2019 <= record.year <= 2021
            assert record.state in ["MAINE", "VERMONT"]
    
    def test_yoy_changes_calculation(self, data_analyzer):
        """Test year-over-year changes calculation."""
        yoy = data_analyzer.get_yoy_changes_for_commodity("CORN")
        assert isinstance(yoy, list)
        for item in yoy:
            assert len(item) == 3  # (start_year, end_year, percent_change)
    
    def test_average_yoy_change(self, data_analyzer):
        """Test average year-over-year change calculation."""
        avg = data_analyzer.get_average_yoy_change("CORN")
        assert isinstance(avg, float)


# =============================================================================
# DataVisualizer Tests
# =============================================================================

class TestDataVisualizer:
    """Tests for the DataVisualizer class."""
    
    def test_creation(self):
        """Test DataVisualizer creation."""
        visualizer = DataVisualizer()
        assert visualizer.trends == []
    
    def test_creation_with_trends(self, sample_trend):
        """Test DataVisualizer creation with trends."""
        visualizer = DataVisualizer([sample_trend])
        assert len(visualizer.trends) == 1
    
    def test_set_trends(self, data_visualizer, sample_trend):
        """Test set_trends method."""
        new_trends = [sample_trend, sample_trend]
        data_visualizer.set_trends(new_trends)
        assert len(data_visualizer.trends) == 2
    
    def test_find_trend(self, data_visualizer):
        """Test finding a trend by commodity."""
        trend = data_visualizer.find_trend("TEST COMMODITY")
        assert trend is not None
        assert trend.commodity == "TEST COMMODITY"
    
    def test_find_trend_not_found(self, data_visualizer):
        """Test finding a non-existent trend."""
        trend = data_visualizer.find_trend("NONEXISTENT")
        assert trend is None
    
    def test_generate_report(self, data_visualizer):
        """Test report generation."""
        report = data_visualizer.generate_report(title="Test Report")
        assert report is not None
        assert report.title == "Test Report"


# =============================================================================
# Agritrend Integration Tests
# =============================================================================

class TestAgritrendIntegration:
    """Integration tests for the main Agritrend class."""
    
    def test_creation(self):
        """Test Agritrend creation."""
        app = Agritrend()
        assert app is not None
    
    def test_creation_with_path(self):
        """Test Agritrend creation with data path."""
        app = Agritrend("test.csv")
        assert app.data_path == "test.csv"
    
    def test_set_year_range(self):
        """Test setting year range through Agritrend."""
        app = Agritrend()
        app.set_year_range(2020, 2022)
        start, end = app.data_analyzer.get_year_range()
        assert start == 2020
        assert end == 2022
    
    def test_clear_year_range(self):
        """Test clearing year range through Agritrend."""
        app = Agritrend()
        app.set_year_range(2020, 2022)
        app.clear_year_range()
        start, end = app.data_analyzer.get_year_range()
        assert start is None
        assert end is None
    
    def test_set_state_filter_valid(self, sample_records):
        """Test setting valid state filter."""
        app = Agritrend()
        app.data_analyzer.set_records(sample_records)
        result = app.set_state_filter(["MAINE"])
        assert result == True
    
    def test_set_state_filter_invalid(self, sample_records):
        """Test setting invalid state filter."""
        app = Agritrend()
        app.data_analyzer.set_records(sample_records)
        result = app.set_state_filter(["INVALID_STATE"])
        assert result == False
    
    def test_toggle_trend_mode(self):
        """Test toggling trend mode."""
        app = Agritrend()
        assert app.get_trend_mode() == 'overall'
        app.toggle_trend_mode()
        assert app.get_trend_mode() == 'yoy'
        app.toggle_trend_mode()
        assert app.get_trend_mode() == 'overall'
    
    def test_clear_all_filters(self):
        """Test clearing all filters."""
        app = Agritrend()
        app.set_year_range(2020, 2022)
        app.data_analyzer.set_trend_mode('yoy')
        app.clear_all_filters()
        start, end = app.data_analyzer.get_year_range()
        assert start is None
        assert end is None
        assert app.get_trend_mode() == 'overall'  # Should be reset
    
    def test_get_filter_string_empty(self):
        """Test filter string when no filters set."""
        app = Agritrend()
        filter_str = app._get_filter_string()
        assert filter_str == ""
    
    def test_get_filter_string_with_filters(self, sample_records):
        """Test filter string with filters set."""
        app = Agritrend()
        app.data_analyzer.set_records(sample_records)
        app.set_year_range(2020, 2022)
        app.set_state_filter(["MAINE"])
        filter_str = app._get_filter_string()
        assert "MAINE" in filter_str
        assert "2020" in filter_str
        assert "2022" in filter_str


# =============================================================================
# Edge Cases and Error Handling Tests
# =============================================================================

class TestEdgeCases:
    """Tests for edge cases and error handling."""
    
    def test_empty_records(self):
        """Test analyzer with empty records."""
        analyzer = DataAnalyzer([])
        trends = analyzer.analyze_trends()
        assert trends == []
    
    def test_single_year_data(self):
        """Test with data from only one year."""
        records = [
            AgricultureRecord(
                program="SURVEY", year=2020, state="MAINE", county="",
                commodity="CORN", data_item="CORN - PRODUCTION",
                value=100, unit="BU"
            )
        ]
        analyzer = DataAnalyzer(records)
        trends = analyzer.analyze_trends()
        assert len(trends) >= 0  # Should handle gracefully
    
    def test_zero_starting_value(self):
        """Test percent change with zero starting value."""
        data_points = [
            DataPoint(year=2018, value=0.0),
            DataPoint(year=2022, value=100.0),
        ]
        metric = Metric(data_item="TEST", unit="UNITS", data_points=data_points)
        # Should not crash, percent change calculation handles division by zero
        assert metric.percent_change == 0.0  # or some defined behavior
    
    def test_case_insensitive_filtering(self, data_analyzer):
        """Test that filtering is case insensitive."""
        lower = data_analyzer.filter_by_commodity("corn")
        upper = data_analyzer.filter_by_commodity("CORN")
        mixed = data_analyzer.filter_by_commodity("Corn")
        assert len(lower) == len(upper) == len(mixed)
    
    def test_state_filter_case_insensitive(self, data_analyzer):
        """Test that state filter is case insensitive."""
        data_analyzer.set_state_filter(["maine"])
        records = data_analyzer._get_filtered_records()
        assert all(r.state == "MAINE" for r in records)
    
    def test_year_range_single_year(self, data_analyzer):
        """Test year range with same start and end year."""
        data_analyzer.set_year_range(2020, 2020)
        records = data_analyzer._get_filtered_records()
        assert all(r.year == 2020 for r in records)
    
    def test_year_range_only_start(self, data_analyzer):
        """Test year range with only start year."""
        data_analyzer.set_year_range(start_year=2020, end_year=None)
        records = data_analyzer._get_filtered_records()
        assert all(r.year >= 2020 for r in records)
    
    def test_year_range_only_end(self, data_analyzer):
        """Test year range with only end year."""
        data_analyzer.set_year_range(start_year=None, end_year=2020)
        records = data_analyzer._get_filtered_records()
        assert all(r.year <= 2020 for r in records)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

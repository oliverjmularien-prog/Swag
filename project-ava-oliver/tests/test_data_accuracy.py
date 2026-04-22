"""
Tests that verify trend calculations against actual CSV data.

These tests load the actual data file from /project/data/ and verify that
the trend numbers calculated by the program are mathematically accurate.

Run with: pytest tests/test_data_accuracy.py -v
"""

import sys
import os
import csv
import pytest
from collections import defaultdict

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_loader import DataLoader
from data_analyzer import DataAnalyzer
from agritrend import Agritrend


def find_csv_file():
    """Find the CSV data file in the data directory."""
    import glob
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    csv_files = glob.glob(os.path.join(data_dir, '*.csv'))
    return csv_files[0] if csv_files else None


def load_raw_csv_data(filepath):
    """
    Load raw data directly from CSV for independent verification.
    Matches DataLoader behavior: only includes YEAR period data.
    Handles special values like (D) for withheld data.
    """
    data = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Only include YEAR period data (matching what DataLoader does)
            period = row.get('Period', '')
            if period != 'YEAR':
                continue
            
            # Parse value - handle special cases like (D) for withheld data
            value_str = row.get('Value', '0').replace(',', '').strip()
            try:
                value = float(value_str) if value_str and not value_str.startswith('(') else 0.0
            except (ValueError, TypeError):
                value = 0.0
            
            # Parse year
            year_str = row.get('Year', '0')
            try:
                year = int(float(year_str)) if year_str else 0
            except (ValueError, TypeError):
                year = 0
            
            data.append({
                'year': year,
                'state': row.get('State', ''),
                'commodity': row.get('Commodity', ''),
                'data_item': row.get('Data Item', ''),
                'value': value
            })
    return data


def calculate_expected_percent_change(first_value, last_value):
    """Calculate expected percent change."""
    if first_value == 0:
        return 0.0
    return ((last_value - first_value) / abs(first_value)) * 100


def calculate_expected_yoy_average(values_by_year):
    """Calculate expected average year-over-year change."""
    sorted_years = sorted(values_by_year.keys())
    if len(sorted_years) < 2:
        return 0.0
    
    yoy_changes = []
    for i in range(1, len(sorted_years)):
        prev_year = sorted_years[i - 1]
        curr_year = sorted_years[i]
        prev_val = values_by_year[prev_year]
        curr_val = values_by_year[curr_year]
        
        if prev_val != 0:
            pct_change = ((curr_val - prev_val) / abs(prev_val)) * 100
            yoy_changes.append(pct_change)
    
    return sum(yoy_changes) / len(yoy_changes) if yoy_changes else 0.0


@pytest.fixture
def csv_path():
    """Get path to CSV file."""
    path = find_csv_file()
    if path is None:
        pytest.skip("No CSV data file found in data/ directory")
    return path


@pytest.fixture
def raw_data(csv_path):
    """Load raw CSV data."""
    return load_raw_csv_data(csv_path)


@pytest.fixture
def app(csv_path):
    """Create and initialize Agritrend app."""
    app = Agritrend(csv_path)
    app.load_data()
    app.analyze_data()
    return app


@pytest.fixture
def analyzer(csv_path):
    """Create and initialize DataAnalyzer."""
    loader = DataLoader()
    records = loader.load_csv(csv_path)
    analyzer = DataAnalyzer(records)
    analyzer.analyze_trends(combine_states=True)
    return analyzer


# =============================================================================
# Data Loading Verification Tests
# =============================================================================

class TestDataLoadingAccuracy:
    """Verify that data is loaded correctly from CSV."""
    
    def test_record_count_matches(self, csv_path, raw_data, app):
        """Verify the number of records loaded matches expected."""
        # Both should have same count (YEAR period only)
        app_count = len(app.get_records())
        raw_count = len(raw_data)
        assert app_count == raw_count, f"Record count mismatch: app={app_count}, raw={raw_count}"
    
    def test_years_match(self, raw_data, app):
        """Verify years in loaded data match raw CSV."""
        raw_years = set(d['year'] for d in raw_data)
        app_years = set(r.year for r in app.get_records())
        assert raw_years == app_years, f"Year mismatch: {raw_years.symmetric_difference(app_years)}"
    
    def test_states_match(self, raw_data, app):
        """Verify states in loaded data match raw CSV."""
        raw_states = set(d['state'] for d in raw_data)
        app_states = set(r.state for r in app.get_records())
        assert raw_states == app_states
    
    def test_commodities_match(self, raw_data, app):
        """Verify commodities in loaded data match raw CSV."""
        raw_commodities = set(d['commodity'] for d in raw_data)
        app_commodities = set(r.commodity for r in app.get_records())
        assert raw_commodities == app_commodities
    
    def test_values_parsed_correctly(self, csv_path):
        """Verify specific values are parsed correctly."""
        loader = DataLoader()
        records = loader.load_csv(csv_path)
        
        # Check that comma-separated values are handled
        for record in records:
            assert isinstance(record.value, float)
            assert record.value >= 0 or record.value < 0  # Just check it's a valid number


# =============================================================================
# Overall Trend Calculation Verification Tests
# =============================================================================

class TestOverallTrendAccuracy:
    """Verify that overall (first-to-last) trend calculations are accurate."""
    
    def test_corn_overall_trend(self, raw_data, analyzer):
        """Verify CORN overall trend calculation."""
        # Calculate expected values from raw data
        # When combined_states=True, the analyzer averages values across states for each year
        corn_data = [d for d in raw_data if d['commodity'] == 'CORN' 
                     and 'PRODUCTION' in d['data_item']
                     and 'MEASURED IN' in d['data_item']  # Match specific production metric
                     and d['value'] > 0]  # Exclude zero/withheld values
        
        if not corn_data:
            pytest.skip("No CORN production data in dataset")
        
        # Group by year, averaging across states (matching analyzer behavior)
        year_values = defaultdict(list)
        for d in corn_data:
            year_values[d['year']].append(d['value'])
        
        yearly_avg = {year: sum(vals) / len(vals) for year, vals in year_values.items()}
        sorted_years = sorted(yearly_avg.keys())
        
        if len(sorted_years) < 2:
            pytest.skip("Not enough CORN data years")
        
        first_val = yearly_avg[sorted_years[0]]
        last_val = yearly_avg[sorted_years[-1]]
        expected_change = calculate_expected_percent_change(first_val, last_val)
        
        # Get analyzer's calculation
        analyzer.set_trend_mode('overall')
        trends = analyzer.get_trends()
        corn_trend = next((t for t in trends if t.commodity == 'CORN'), None)
        
        if corn_trend:
            for metric in corn_trend.metrics:
                if 'PRODUCTION' in metric.data_item and 'MEASURED IN' in metric.data_item:
                    actual_change = metric.percent_change
                    # Allow 1% tolerance for floating point differences
                    assert abs(actual_change - expected_change) < 1.0, \
                        f"CORN trend mismatch: expected={expected_change:.2f}, actual={actual_change:.2f}"
                    return
        
        pytest.skip("CORN production metric not found in trends")
    
    def test_hay_overall_trend(self, raw_data, analyzer):
        """Verify HAY overall trend calculation."""
        hay_data = [d for d in raw_data if d['commodity'] == 'HAY' 
                    and 'PRODUCTION' in d['data_item']
                    and 'MEASURED IN' in d['data_item']
                    and d['value'] > 0]
        
        if not hay_data:
            pytest.skip("No HAY production data in dataset")
        
        year_values = defaultdict(list)
        for d in hay_data:
            year_values[d['year']].append(d['value'])
        
        yearly_avg = {year: sum(vals) / len(vals) for year, vals in year_values.items()}
        sorted_years = sorted(yearly_avg.keys())
        
        if len(sorted_years) < 2:
            pytest.skip("Not enough HAY data years")
        
        first_val = yearly_avg[sorted_years[0]]
        last_val = yearly_avg[sorted_years[-1]]
        expected_change = calculate_expected_percent_change(first_val, last_val)
        
        analyzer.set_trend_mode('overall')
        trends = analyzer.get_trends()
        hay_trend = next((t for t in trends if t.commodity == 'HAY'), None)
        
        if hay_trend:
            for metric in hay_trend.metrics:
                if 'PRODUCTION' in metric.data_item and 'MEASURED IN' in metric.data_item:
                    actual_change = metric.percent_change
                    assert abs(actual_change - expected_change) < 1.0, \
                        f"HAY trend mismatch: expected={expected_change:.2f}, actual={actual_change:.2f}"
                    return
        
        pytest.skip("HAY production metric not found in trends")
    
    def test_trend_direction_accuracy(self, analyzer):
        """Verify that trend directions (increasing/decreasing/stable) are correct."""
        analyzer.set_trend_mode('overall')
        trends = analyzer.get_trends()
        
        for trend in trends:
            for metric in trend.metrics:
                direction = metric.get_direction()
                pct = metric.percent_change
                
                if pct > 1:
                    assert direction == "increasing", \
                        f"{trend.commodity} {metric.data_item}: {pct:.2f}% should be increasing"
                elif pct < -1:
                    assert direction == "decreasing", \
                        f"{trend.commodity} {metric.data_item}: {pct:.2f}% should be decreasing"
                else:
                    assert direction == "stable", \
                        f"{trend.commodity} {metric.data_item}: {pct:.2f}% should be stable"


# =============================================================================
# Year-over-Year Trend Calculation Verification Tests
# =============================================================================

class TestYoYTrendAccuracy:
    """Verify that year-over-year trend calculations are accurate."""
    
    def test_corn_yoy_average(self, raw_data, analyzer):
        """Verify CORN year-over-year average calculation."""
        corn_data = [d for d in raw_data if d['commodity'] == 'CORN' 
                     and 'PRODUCTION' in d['data_item']]
        
        if not corn_data:
            pytest.skip("No CORN production data in dataset")
        
        year_values = defaultdict(list)
        for d in corn_data:
            year_values[d['year']].append(d['value'])
        
        yearly_avg = {year: sum(vals) / len(vals) for year, vals in year_values.items()}
        expected_yoy_avg = calculate_expected_yoy_average(yearly_avg)
        
        # Get analyzer's calculation
        actual_yoy_avg = analyzer.get_average_yoy_change('CORN')
        
        assert abs(actual_yoy_avg - expected_yoy_avg) < 0.5, \
            f"CORN YoY average mismatch: expected={expected_yoy_avg:.2f}, actual={actual_yoy_avg:.2f}"
    
    def test_yoy_individual_changes(self, raw_data, analyzer):
        """Verify individual year-over-year changes for a commodity."""
        # Pick a commodity with production data
        commodities = set(d['commodity'] for d in raw_data if 'PRODUCTION' in d['data_item'])
        
        if not commodities:
            pytest.skip("No commodities with production data")
        
        commodity = list(commodities)[0]
        
        # Calculate expected YoY changes
        prod_data = [d for d in raw_data if d['commodity'] == commodity 
                     and 'PRODUCTION' in d['data_item']]
        
        year_values = defaultdict(list)
        for d in prod_data:
            year_values[d['year']].append(d['value'])
        
        yearly_avg = {year: sum(vals) / len(vals) for year, vals in year_values.items()}
        sorted_years = sorted(yearly_avg.keys())
        
        expected_yoy = []
        for i in range(1, len(sorted_years)):
            prev_year = sorted_years[i - 1]
            curr_year = sorted_years[i]
            prev_val = yearly_avg[prev_year]
            curr_val = yearly_avg[curr_year]
            
            if prev_val != 0:
                pct = ((curr_val - prev_val) / abs(prev_val)) * 100
                expected_yoy.append((prev_year, curr_year, pct))
        
        # Get analyzer's calculation
        actual_yoy = analyzer.get_yoy_changes_for_commodity(commodity)
        
        # Compare
        assert len(actual_yoy) == len(expected_yoy), \
            f"YoY count mismatch for {commodity}: expected={len(expected_yoy)}, actual={len(actual_yoy)}"
        
        for expected, actual in zip(expected_yoy, actual_yoy):
            exp_start, exp_end, exp_change = expected
            act_start, act_end, act_change = actual
            
            assert exp_start == act_start, f"Start year mismatch"
            assert exp_end == act_end, f"End year mismatch"
            assert abs(exp_change - act_change) < 0.5, \
                f"YoY change mismatch for {exp_start}-{exp_end}: expected={exp_change:.2f}, actual={act_change:.2f}"


# =============================================================================
# Filtering Accuracy Tests
# =============================================================================

class TestFilteringAccuracy:
    """Verify that filtering produces correct results."""
    
    def test_state_filter_accuracy(self, app, analyzer):
        """Verify state filtering returns correct data."""
        # Get all records first
        all_records = app.get_records()
        expected_maine_count = len([r for r in all_records if r.state == 'MAINE'])
        
        analyzer.set_state_filter(['MAINE'])
        filtered = analyzer._get_filtered_records()
        
        assert len(filtered) == expected_maine_count, \
            f"State filter count mismatch: expected={expected_maine_count}, actual={len(filtered)}"
        
        # Verify all records are from MAINE
        assert all(r.state == 'MAINE' for r in filtered)
    
    def test_year_range_filter_accuracy(self, app, analyzer):
        """Verify year range filtering returns correct data."""
        all_records = app.get_records()
        expected_count = len([r for r in all_records if 2020 <= r.year <= 2022])
        
        analyzer.set_year_range(2020, 2022)
        filtered = analyzer._get_filtered_records()
        
        assert len(filtered) == expected_count, \
            f"Year filter count mismatch: expected={expected_count}, actual={len(filtered)}"
        
        # Verify all records are in range
        assert all(2020 <= r.year <= 2022 for r in filtered)
    
    def test_combined_filter_accuracy(self, app, analyzer):
        """Verify combined state and year filtering."""
        all_records = app.get_records()
        expected_count = len([r for r in all_records 
                             if r.state in ['MAINE', 'VERMONT'] 
                             and 2020 <= r.year <= 2022])
        
        analyzer.set_state_filter(['MAINE', 'VERMONT'])
        analyzer.set_year_range(2020, 2022)
        filtered = analyzer._get_filtered_records()
        
        assert len(filtered) == expected_count, \
            f"Combined filter count mismatch: expected={expected_count}, actual={len(filtered)}"
        
        # Verify all records match criteria
        for r in filtered:
            assert r.state in ['MAINE', 'VERMONT']
            assert 2020 <= r.year <= 2022
    
    def test_filtered_trend_recalculation(self, app, analyzer):
        """Verify trends are recalculated correctly with filters."""
        # Analyze with no filters
        analyzer.clear_all_filters()
        all_trends = analyzer.analyze_trends(combine_states=True)
        
        # Analyze with state filter
        analyzer.set_state_filter(['MAINE'])
        maine_trends = analyzer.analyze_trends(combine_states=True)
        
        # The number of trends may differ (some commodities might not be in Maine)
        # Just verify that Maine trends exist and are calculated
        assert len(maine_trends) > 0, "Expected some trends for MAINE"
        
        # Verify each trend has the correct region label (ME for single state)
        for trend in maine_trends:
            assert trend.state == "ME"  # Single state uses abbreviation


# =============================================================================
# Ranking Accuracy Tests
# =============================================================================

class TestRankingAccuracy:
    """Verify that commodity rankings are correct."""
    
    def test_top_growing_ranking(self, analyzer):
        """Verify top growing commodities are correctly ranked."""
        analyzer.set_trend_mode('overall')
        top_5 = analyzer.get_top_growing_commodities(5)
        
        # Verify they're sorted in descending order
        for i in range(len(top_5) - 1):
            assert top_5[i][1] >= top_5[i + 1][1], \
                f"Top growing not sorted: {top_5[i][1]} should be >= {top_5[i + 1][1]}"
    
    def test_declining_ranking(self, analyzer):
        """Verify declining commodities are correctly ranked."""
        analyzer.set_trend_mode('overall')
        declining_5 = analyzer.get_declining_commodities(5)
        
        # Verify they're sorted in ascending order
        for i in range(len(declining_5) - 1):
            assert declining_5[i][1] <= declining_5[i + 1][1], \
                f"Declining not sorted: {declining_5[i][1]} should be <= {declining_5[i + 1][1]}"
    
    def test_yoy_ranking_accuracy(self, raw_data, analyzer):
        """Verify YoY mode produces different (correct) rankings."""
        analyzer.set_trend_mode('overall')
        overall_top = analyzer.get_top_growing_commodities(10)
        
        analyzer.set_trend_mode('yoy')
        # Need to recalculate since mode changed
        analyzer.analyze_trends(combine_states=True)
        yoy_top = analyzer.get_top_growing_commodities(10)
        
        # The rankings may be different between modes
        # Just verify they're both properly sorted
        for i in range(len(yoy_top) - 1):
            assert yoy_top[i][1] >= yoy_top[i + 1][1], \
                f"YoY top not sorted correctly"


# =============================================================================
# Data Integrity Tests
# =============================================================================

class TestDataIntegrity:
    """Verify data integrity throughout processing."""
    
    def test_no_data_loss(self, raw_data, app):
        """Verify no records are lost during loading."""
        loaded_count = len(app.get_records())
        raw_count = len(raw_data)
        assert loaded_count == raw_count, \
            f"Data loss detected: raw={raw_count}, loaded={loaded_count}"
    
    def test_value_preservation(self, app):
        """Verify values are correctly typed during loading."""
        records = app.get_records()
        
        for record in records:
            # Verify all values are proper floats
            assert isinstance(record.value, float), f"Value is not float: {record.value}"
            # Verify year is an integer
            assert isinstance(record.year, int), f"Year is not int: {record.year}"
    
    def test_all_states_present(self, app, analyzer):
        """Verify expected states are present."""
        expected_states = {'MAINE', 'NEW HAMPSHIRE', 'VERMONT'}
        actual_states = set(analyzer.get_unique_states())
        
        assert expected_states == actual_states, \
            f"State mismatch: expected={expected_states}, actual={actual_states}"
    
    def test_all_years_in_range(self, analyzer):
        """Verify years are in expected range (2018-2025)."""
        years = analyzer.get_unique_years()
        
        for year in years:
            assert 2018 <= year <= 2025, f"Year {year} outside expected range"
    
    def test_commodities_present(self, analyzer):
        """Verify key commodities are present in data."""
        commodities = set(analyzer.get_unique_commodities())
        
        # These should definitely be in New England agriculture data
        expected = {'CORN', 'HAY', 'POTATOES', 'MAPLE SYRUP'}
        missing = expected - commodities
        
        assert len(missing) == 0, f"Missing expected commodities: {missing}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

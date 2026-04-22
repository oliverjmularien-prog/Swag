"""
DataAnalyzer class for analyzing agriculture data and identifying trends.
"""

from typing import List, Dict, Optional, Tuple
from collections import defaultdict
from agriculture_record import AgricultureRecord
from trend import Trend
from metric import Metric
from data_point import DataPoint


class DataAnalyzer:
    """Analyzes agriculture records to identify trends and patterns."""

    def __init__(self, records: List[AgricultureRecord] = None):
        self.records: List[AgricultureRecord] = records or []
        self.trends: List[Trend] = []
        self._year_start: Optional[int] = None
        self._year_end: Optional[int] = None
        self._state_filter: Optional[List[str]] = None
        self._trend_mode: str = "overall"  # 'overall' or 'yoy' (year-over-year)

    def set_records(self, records: List[AgricultureRecord]) -> None:
        """Set the records to analyze."""
        self.records = records
        self.trends = []

    def set_year_range(self, start_year: int = None, end_year: int = None) -> None:
        """
        Set the year range filter for analysis.

        Args:
            start_year: Starting year (inclusive), None for no lower bound
            end_year: Ending year (inclusive), None for no upper bound
        """
        self._year_start = start_year
        self._year_end = end_year

    def clear_year_range(self) -> None:
        """Clear the year range filter."""
        self._year_start = None
        self._year_end = None

    def set_state_filter(self, states: List[str] = None) -> None:
        """
        Set the state filter for analysis.

        Args:
            states: List of state names to filter by, None for all states
        """
        if states:
            self._state_filter = [s.upper() for s in states]
        else:
            self._state_filter = None

    def clear_state_filter(self) -> None:
        """Clear the state filter."""
        self._state_filter = None

    def clear_all_filters(self) -> None:
        """Clear all filters (year range, state, and trend mode)."""
        self._year_start = None
        self._year_end = None
        self._state_filter = None
        self._trend_mode = "overall"

    def set_trend_mode(self, mode: str) -> None:
        """
        Set the trend calculation mode.

        Args:
            mode: 'overall' for first-to-last comparison, 'yoy' for year-over-year
        """
        if mode in ("overall", "yoy"):
            self._trend_mode = mode
        else:
            raise ValueError("Mode must be 'overall' or 'yoy'")

    def get_trend_mode(self) -> str:
        """Get the current trend calculation mode."""
        return self._trend_mode

    def get_yoy_changes_for_commodity(
        self, commodity: str
    ) -> List[Tuple[int, int, float]]:
        """
        Get year-over-year changes for a specific commodity.

        Args:
            commodity: The commodity name

        Returns:
            List of (start_year, end_year, percent_change) tuples
        """
        records = self._get_filtered_records()
        filtered = [r for r in records if r.commodity.lower() == commodity.lower()]

        if not filtered:
            return []

        # Group by year, aggregate values (use production if available)
        year_values: Dict[int, List[float]] = defaultdict(list)
        for record in filtered:
            if "PRODUCTION" in record.data_item.upper():
                year_values[record.year].append(record.value)

        # If no production data, use first available metric
        if not year_values:
            for record in filtered:
                year_values[record.year].append(record.value)

        if not year_values:
            return []

        # Calculate average per year
        yearly_avg = {year: sum(vals) / len(vals) for year, vals in year_values.items()}
        sorted_years = sorted(yearly_avg.keys())

        # Calculate YoY changes
        yoy_changes = []
        for i in range(1, len(sorted_years)):
            prev_year = sorted_years[i - 1]
            curr_year = sorted_years[i]
            prev_val = yearly_avg[prev_year]
            curr_val = yearly_avg[curr_year]

            if prev_val != 0:
                pct_change = ((curr_val - prev_val) / abs(prev_val)) * 100
                yoy_changes.append((prev_year, curr_year, pct_change))

        return yoy_changes

    def get_average_yoy_change(self, commodity: str) -> float:
        """
        Get the average year-over-year change for a commodity.

        Args:
            commodity: The commodity name

        Returns:
            Average YoY percent change
        """
        yoy_changes = self.get_yoy_changes_for_commodity(commodity)
        if not yoy_changes:
            return 0.0
        return sum(change for _, _, change in yoy_changes) / len(yoy_changes)

    def get_all_states(self) -> List[str]:
        """Get list of all states in the unfiltered data."""
        return sorted(set(r.state for r in self.records))

    def validate_states(self, states: List[str]) -> tuple:
        """
        Validate that the given states exist in the data.

        Args:
            states: List of state names to validate

        Returns:
            Tuple of (valid_states, invalid_states)
        """
        all_states = [s.upper() for s in self.get_all_states()]
        valid = []
        invalid = []

        for state in states:
            if state.upper() in all_states:
                valid.append(state.upper())
            else:
                invalid.append(state)

        return (valid, invalid)

    def _get_filtered_records(self) -> List[AgricultureRecord]:
        """Get records filtered by the current year range and state filter."""
        records = self.records

        if self._year_start is not None:
            records = [r for r in records if r.year >= self._year_start]
        if self._year_end is not None:
            records = [r for r in records if r.year <= self._year_end]
        if self._state_filter is not None:
            state_filter_upper = [s.upper() for s in self._state_filter]
            records = [r for r in records if r.state.upper() in state_filter_upper]

        return records

    def _get_region_label(self) -> str:
        """Get a label for the current region based on state filter."""
        if self._state_filter is None:
            return "ME/VT/NH Region"

        # Create abbreviation map
        abbrev = {"MAINE": "ME", "VERMONT": "VT", "NEW HAMPSHIRE": "NH"}

        # Get abbreviations for filtered states
        state_abbrevs = [abbrev.get(s.upper(), s) for s in self._state_filter]

        if len(state_abbrevs) == 1:
            return state_abbrevs[0]
        else:
            return "/".join(sorted(state_abbrevs)) + " Region"

    def analyze_trends(
        self, records: List[AgricultureRecord] = None, combine_states: bool = True
    ) -> List[Trend]:
        """
        Analyze records to identify trends by commodity.

        Args:
            records: List of records to analyze (uses stored records if None)
            combine_states: If True, combine data across all states into regional trends.
                          If False, create separate trends for each state.

        Returns:
            List of Trend objects
        """
        if records:
            self.records = records

        if not self.records:
            return []

        # Apply year range filter
        filtered_records = self._get_filtered_records()

        if not filtered_records:
            return []

        self.trends = []

        if combine_states:
            # Group records by commodity only (combine all states)
            grouped: Dict[str, List[AgricultureRecord]] = defaultdict(list)
            for record in filtered_records:
                grouped[record.commodity].append(record)

            # Create a Trend for each commodity (regional)
            region_label = self._get_region_label()
            for commodity, group_records in grouped.items():
                trend = self._create_trend_from_records(
                    commodity, region_label, group_records
                )
                if trend:
                    self.trends.append(trend)
        else:
            # Group records by commodity and state (separate)
            grouped: Dict[Tuple[str, str], List[AgricultureRecord]] = defaultdict(list)
            for record in filtered_records:
                key = (record.commodity, record.state)
                grouped[key].append(record)

            # Create a Trend for each commodity/state combination
            for (commodity, state), group_records in grouped.items():
                trend = self._create_trend_from_records(commodity, state, group_records)
                if trend:
                    self.trends.append(trend)

        return self.trends

    def _create_trend_from_records(
        self, commodity: str, state: str, records: List[AgricultureRecord]
    ) -> Optional[Trend]:
        """Create a Trend object from a group of records."""
        if not records:
            return None

        years = [r.year for r in records]
        start_year = min(years)
        end_year = max(years)

        trend = Trend(
            commodity=commodity, state=state, start_year=start_year, end_year=end_year
        )

        # Group by data_item to create metrics
        data_item_groups: Dict[str, List[AgricultureRecord]] = defaultdict(list)
        for record in records:
            data_item_groups[record.data_item].append(record)

        for data_item, item_records in data_item_groups.items():
            unit = item_records[0].unit if item_records else ""

            # Create data points (aggregate by year if needed)
            year_values: Dict[int, List[float]] = defaultdict(list)
            for record in item_records:
                year_values[record.year].append(record.value)

            data_points = []
            for year, values in sorted(year_values.items()):
                avg_value = sum(values) / len(values)
                data_points.append(DataPoint(year=year, value=avg_value))

            if data_points:
                metric = Metric(data_item=data_item, unit=unit, data_points=data_points)
                trend.add_metric(metric)

        return trend if trend.metrics else None

    def calculate_year_over_year_change(
        self, commodity: str, state: str
    ) -> Dict[str, float]:
        """
        Calculate year-over-year percent change for a commodity in a state.

        Returns:
            Dictionary mapping data_item to percent change
        """
        filtered = [
            r
            for r in self._get_filtered_records()
            if r.commodity.lower() == commodity.lower()
            and r.state.lower() == state.lower()
        ]

        if not filtered:
            return {}

        changes = {}
        data_item_groups: Dict[str, Dict[int, float]] = defaultdict(dict)

        for record in filtered:
            data_item_groups[record.data_item][record.year] = record.value

        for data_item, year_values in data_item_groups.items():
            if len(year_values) >= 2:
                sorted_years = sorted(year_values.keys())
                first_val = year_values[sorted_years[0]]
                last_val = year_values[sorted_years[-1]]
                if first_val != 0:
                    changes[data_item] = ((last_val - first_val) / abs(first_val)) * 100

        return changes

    def get_average_production(self, commodity: str) -> float:
        """
        Calculate average production value for a commodity across all years and states.

        Args:
            commodity: The commodity to calculate average for

        Returns:
            Average value across all records for this commodity
        """
        filtered = [
            r
            for r in self._get_filtered_records()
            if r.commodity.lower() == commodity.lower()
        ]

        if not filtered:
            return 0.0

        return sum(r.value for r in filtered) / len(filtered)

    def filter_by_commodity(self, commodity: str) -> List[AgricultureRecord]:
        """Filter records by commodity name."""
        records = self._get_filtered_records()
        return [r for r in records if r.commodity.lower() == commodity.lower()]

    def filter_by_state(self, state: str) -> List[AgricultureRecord]:
        """Filter records by state name."""
        records = self._get_filtered_records()
        return [r for r in records if r.state.lower() == state.lower()]

    def filter_by_year(self, year: int) -> List[AgricultureRecord]:
        """Filter records by year."""
        return [r for r in self.records if r.year == year]

    def filter_by_criteria(
        self,
        commodity: str = None,
        state: str = None,
        year: int = None,
        data_item: str = None,
    ) -> List[AgricultureRecord]:
        """Filter records by multiple criteria."""
        result = self._get_filtered_records()

        if commodity:
            result = [r for r in result if r.commodity.lower() == commodity.lower()]
        if state:
            result = [r for r in result if r.state.lower() == state.lower()]
        if year:
            result = [r for r in result if r.year == year]
        if data_item:
            result = [r for r in result if data_item.lower() in r.data_item.lower()]

        return result

    def get_unique_commodities(self) -> List[str]:
        """Get list of unique commodities in the data."""
        records = self._get_filtered_records()
        return sorted(set(r.commodity for r in records))

    def get_unique_states(self) -> List[str]:
        """Get list of unique states in the data."""
        records = self._get_filtered_records()
        return sorted(set(r.state for r in records))

    def get_unique_years(self) -> List[int]:
        """Get list of unique years in the data."""
        records = self._get_filtered_records()
        return sorted(set(r.year for r in records))

    def get_unique_data_items(self) -> List[str]:
        """Get list of unique data items (metric types) in the data."""
        records = self._get_filtered_records()
        return sorted(set(r.data_item for r in records))

    def get_trends(self) -> List[Trend]:
        """Get the analyzed trends."""
        return self.trends

    def get_top_growing_commodities(self, n: int = 5) -> List[Tuple[str, float]]:
        """
        Get the top n commodities with highest growth.

        Args:
            n: Number of top commodities to return (must be positive)

        Returns:
            List of (commodity, percent_change) tuples
        """
        if n < 1:
            n = 1

        if not self.trends:
            self.analyze_trends(combine_states=True)

        commodity_changes = []

        for trend in self.trends:
            if self._trend_mode == "yoy":
                # Use average year-over-year change
                avg_yoy = self.get_average_yoy_change(trend.commodity)
                commodity_changes.append((trend.commodity, avg_yoy))
            else:
                # Use overall change (first to last)
                best_metric = None
                for metric in trend.metrics:
                    if "PRODUCTION" in metric.data_item.upper():
                        best_metric = metric
                        break

                if best_metric is None and trend.metrics:
                    best_metric = trend.metrics[0]

                if best_metric:
                    commodity_changes.append(
                        (trend.commodity, best_metric.percent_change)
                    )

        commodity_changes.sort(key=lambda x: x[1], reverse=True)
        return commodity_changes[:n]

    def get_declining_commodities(self, n: int = 5) -> List[Tuple[str, float]]:
        """
        Get the top n commodities with largest decline.

        Args:
            n: Number of commodities to return (must be positive)

        Returns:
            List of (commodity, percent_change) tuples
        """
        if n < 1:
            n = 1

        if not self.trends:
            self.analyze_trends(combine_states=True)

        commodity_changes = []

        for trend in self.trends:
            if self._trend_mode == "yoy":
                # Use average year-over-year change
                avg_yoy = self.get_average_yoy_change(trend.commodity)
                commodity_changes.append((trend.commodity, avg_yoy))
            else:
                # Use overall change (first to last)
                best_metric = None
                for metric in trend.metrics:
                    if "PRODUCTION" in metric.data_item.upper():
                        best_metric = metric
                        break

                if best_metric is None and trend.metrics:
                    best_metric = trend.metrics[0]

                if best_metric:
                    commodity_changes.append(
                        (trend.commodity, best_metric.percent_change)
                    )

        commodity_changes.sort(key=lambda x: x[1])
        return commodity_changes[:n]

    def get_year_range(self) -> Tuple[Optional[int], Optional[int]]:
        """Get the current year range filter."""
        return (self._year_start, self._year_end)

    def get_state_filter(self) -> Optional[List[str]]:
        """Get the current state filter."""
        return self._state_filter

    def get_available_year_range(self) -> Tuple[int, int]:
        """Get the min and max years available in the data."""
        years = [r.year for r in self.records]
        return (min(years), max(years)) if years else (0, 0)

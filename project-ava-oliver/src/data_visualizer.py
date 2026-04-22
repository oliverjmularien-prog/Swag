"""
DataVisualizer class for coordinating data visualization.
"""

from typing import List, Optional
from trend import Trend
from trend_chart import TrendChart
from comparison_chart import ComparisonChart
from report import Report
from data_point import DataPoint


class DataVisualizer:
    """Coordinates visualization of agriculture trend data."""

    def __init__(self, trends: List[Trend] = None):
        self.trends = trends or []

    def set_trends(self, trends: List[Trend]) -> None:
        """Set the trends to visualize."""
        self.trends = trends

    def display_trend_chart(self, trend: Trend) -> None:
        """
        Display a chart for a specific trend.

        Args:
            trend: The trend to visualize
        """
        chart = TrendChart(trend)
        print(chart.render())

    def display_all_trends(self) -> None:
        """Display charts for all trends."""
        for trend in self.trends:
            self.display_trend_chart(trend)

    def display_commodity_trend(self, commodity: str) -> None:
        """Display trend for a specific commodity."""
        matching = [t for t in self.trends if t.commodity.lower() == commodity.lower()]
        if not matching:
            print(f"No trends found for commodity: {commodity}")
            return

        for trend in matching:
            self.display_trend_chart(trend)

    def display_comparison(self, commodities: List[str]) -> None:
        """
        Display a comparison chart for specified commodities.

        Args:
            commodities: List of commodities to compare
        """
        chart = ComparisonChart()

        for trend in self.trends:
            if trend.commodity.lower() in [c.lower() for c in commodities]:
                for metric in trend.metrics:
                    if "PRODUCTION" in metric.data_item.upper():
                        chart.add_series(trend.commodity, metric.get_data_points())
                        break

        if chart.data_points:
            print(chart.render())
        else:
            print("No production data found for specified commodities")

    def generate_report(
        self, trends: List[Trend] = None, title: str = "Agritrend Report"
    ) -> Report:
        """
        Generate a report from trend data.

        Args:
            trends: List of trends (uses stored trends if None)
            title: Report title

        Returns:
            Report object
        """
        report_trends = trends if trends is not None else self.trends
        report = Report(title=title, trends=report_trends)
        report.generate_summary()
        return report

    def display_summary(self) -> None:
        """Display a summary of all trends."""
        if not self.trends:
            print("No trends to display")
            return

        print("\n" + "=" * 60)
        print("  AGRITREND SUMMARY - ME/VT/NH Region")
        print("=" * 60)

        increasing = []
        decreasing = []
        stable = []

        for trend in self.trends:
            direction = trend.get_primary_direction()
            if direction == "increasing":
                increasing.append(trend.commodity)
            elif direction == "decreasing":
                decreasing.append(trend.commodity)
            else:
                stable.append(trend.commodity)

        if increasing:
            print(f"\n  📈 Growing: {', '.join(sorted(increasing))}")
        if decreasing:
            print(f"\n  📉 Declining: {', '.join(sorted(decreasing))}")
        if stable:
            print(f"\n  ➡️  Stable: {', '.join(sorted(stable))}")

        print("\n" + "=" * 60)

    def find_trend(self, commodity: str) -> Optional[Trend]:
        """Find a specific trend by commodity."""
        for trend in self.trends:
            if trend.commodity.lower() == commodity.lower():
                return trend
        return None

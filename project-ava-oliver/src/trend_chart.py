"""
TrendChart class for visualizing trends over time.
"""

from typing import Optional
from trend import Trend


class TrendChart:
    """Renders a chart showing trend data over time."""

    def __init__(self, trend: Trend, chart_type: str = "line"):
        self.trend = trend
        self.chart_type = chart_type

    def render(self) -> str:
        """
        Render the chart as ASCII art for terminal display.

        Returns:
            String representation of the chart
        """
        lines = []
        lines.append(f"\n{'=' * 60}")
        lines.append(f"  {self.trend.commodity} in {self.trend.state}")
        lines.append(f"  ({self.trend.start_year} - {self.trend.end_year})")
        lines.append(f"{'=' * 60}")

        for metric in self.trend.metrics:
            lines.append(f"\n  {metric.data_item}")
            lines.append(f"  {'-' * 50}")

            data_points = metric.get_data_points()
            if not data_points:
                continue

            # Find min and max for scaling
            values = [dp.value for dp in data_points]
            min_val = min(values)
            max_val = max(values)
            range_val = max_val - min_val if max_val != min_val else 1

            # Create simple bar chart
            chart_width = 30
            for dp in data_points:
                if range_val > 0:
                    bar_length = int((dp.value - min_val) / range_val * chart_width)
                else:
                    bar_length = chart_width // 2
                bar = "█" * bar_length
                lines.append(f"  {dp.year} │ {bar} {dp.value:,.0f}")

            # Show percent change
            direction_symbol = (
                "↑"
                if metric.percent_change > 0
                else "↓" if metric.percent_change < 0 else "→"
            )
            lines.append(
                f"\n  Change: {metric.percent_change:+.1f}% {direction_symbol} ({metric.get_direction()})"
            )

        return "\n".join(lines)

    def export_to_image(self, file_path: str) -> None:
        """
        Export the chart to an image file.

        Note: This is a placeholder for future implementation with matplotlib.
        """
        print(f"Chart export to {file_path} - requires matplotlib (not implemented)")

"""
ComparisonChart class for comparing multiple commodities or states.
"""

from typing import List, Dict
from data_point import DataPoint


class ComparisonChart:
    """Renders a comparison chart showing multiple data series."""

    def __init__(
        self,
        data_points: Dict[str, List[DataPoint]] = None,
        categories: List[str] = None,
    ):
        self.data_points = data_points or {}
        self.categories = categories or list(self.data_points.keys())

    def add_series(self, name: str, points: List[DataPoint]) -> None:
        """Add a data series to the chart."""
        self.data_points[name] = points
        if name not in self.categories:
            self.categories.append(name)

    def render(self) -> str:
        """
        Render the comparison chart as ASCII art.

        Returns:
            String representation of the chart
        """
        if not self.data_points:
            return "No data to display"

        lines = []
        lines.append(f"\n{'=' * 70}")
        lines.append("  COMPARISON CHART")
        lines.append(f"{'=' * 70}")

        # Get all unique years
        all_years = set()
        for points in self.data_points.values():
            for dp in points:
                all_years.add(dp.year)

        years = sorted(all_years)

        # Create a table
        header = "  Year  │ " + " │ ".join(f"{cat[:15]:>15}" for cat in self.categories)
        lines.append(header)
        lines.append("  " + "─" * (len(header) - 2))

        for year in years:
            row_values = []
            for cat in self.categories:
                points = self.data_points.get(cat, [])
                value = next((dp.value for dp in points if dp.year == year), None)
                if value is not None:
                    row_values.append(f"{value:>15,.0f}")
                else:
                    row_values.append(f"{'N/A':>15}")

            row = f"  {year}  │ " + " │ ".join(row_values)
            lines.append(row)

        return "\n".join(lines)

    def export_to_image(self, file_path: str) -> None:
        """
        Export the chart to an image file.

        Note: This is a placeholder for future implementation with matplotlib.
        """
        print(f"Chart export to {file_path} - requires matplotlib (not implemented)")

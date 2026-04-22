"""
Metric class representing a specific measurement type with its data points over time.
"""

from dataclasses import dataclass, field
from typing import List
from data_point import DataPoint


@dataclass
class Metric:
    """Represents a specific metric (data item) with its values over time."""

    data_item: str
    unit: str
    data_points: List[DataPoint] = field(default_factory=list)
    percent_change: float = 0.0

    def __post_init__(self):
        """Calculate percent change after initialization if data points exist."""
        if len(self.data_points) >= 2:
            self._calculate_percent_change()

    def _calculate_percent_change(self) -> None:
        """Calculate the percent change from first to last data point."""
        sorted_points = sorted(self.data_points, key=lambda dp: dp.year)
        if len(sorted_points) >= 2 and sorted_points[0].value != 0:
            first_value = sorted_points[0].value
            last_value = sorted_points[-1].value
            self.percent_change = ((last_value - first_value) / abs(first_value)) * 100

    def get_percent_change(self) -> float:
        """Returns the percent change over the time period."""
        return self.percent_change

    def get_direction(self) -> str:
        """Returns the direction of the trend (increasing, decreasing, or stable)."""
        if self.percent_change > 1:
            return "increasing"
        elif self.percent_change < -1:
            return "decreasing"
        else:
            return "stable"

    def get_data_points(self) -> List[DataPoint]:
        """Returns the list of data points sorted by year."""
        return sorted(self.data_points, key=lambda dp: dp.year)

    def get_unit(self) -> str:
        """Returns the unit of measurement."""
        return self.unit

    def add_data_point(self, data_point: DataPoint) -> None:
        """Add a data point and recalculate percent change."""
        self.data_points.append(data_point)
        if len(self.data_points) >= 2:
            self._calculate_percent_change()

    def __str__(self) -> str:
        direction = self.get_direction()
        return f"{self.data_item}: {self.percent_change:+.2f}% ({direction})"

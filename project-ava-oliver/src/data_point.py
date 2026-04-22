"""
DataPoint class representing a single data point with year and value.
"""

from dataclasses import dataclass


@dataclass
class DataPoint:
    """Represents a single data point in a time series."""

    year: int
    value: float

    def get_year(self) -> int:
        """Returns the year of this data point."""
        return self.year

    def get_value(self) -> float:
        """Returns the value of this data point."""
        return self.value

    def __str__(self) -> str:
        return f"{self.year}: {self.value:,.2f}"

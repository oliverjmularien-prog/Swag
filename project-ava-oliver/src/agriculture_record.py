"""
AgricultureRecord class representing a single agriculture data record.
"""

from dataclasses import dataclass


@dataclass
class AgricultureRecord:
    """Represents a single agriculture data record from the dataset."""

    program: str
    year: int
    state: str
    county: str
    commodity: str
    data_item: str
    value: float
    unit: str

    def get_year(self) -> int:
        """Returns the year of this record."""
        return self.year

    def get_state(self) -> str:
        """Returns the state of this record."""
        return self.state

    def get_commodity(self) -> str:
        """Returns the commodity of this record."""
        return self.commodity

    def get_value(self) -> float:
        """Returns the value of this record."""
        return self.value

    def get_data_item(self) -> str:
        """Returns the data item (metric type) of this record."""
        return self.data_item

    def get_unit(self) -> str:
        """Returns the unit of measurement."""
        return self.unit

    def __str__(self) -> str:
        return f"{self.year} {self.state} - {self.commodity} ({self.data_item}): {self.value:,.2f} {self.unit}"

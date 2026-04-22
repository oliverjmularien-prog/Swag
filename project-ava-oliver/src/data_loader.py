"""
DataLoader class for loading and parsing agriculture CSV data.
"""

import csv
import os
import re
from typing import List, Optional
from agriculture_record import AgricultureRecord


class DataLoader:
    """Handles loading and parsing of agriculture data from CSV files."""

    def __init__(self, file_path: str = ""):
        self.file_path = file_path
        self.raw_data: List[AgricultureRecord] = []

    def load_csv(self, file_path: str) -> List[AgricultureRecord]:
        """
        Load agriculture data from a CSV file.

        The CSV is expected to have columns from farmers.gov:
        Program, Year, Period, State, County, Commodity, Data Item, Value, etc.

        Args:
            file_path: Path to the CSV file

        Returns:
            List of AgricultureRecord objects
        """
        self.file_path = file_path
        self.raw_data = []

        if not os.path.exists(file_path):
            print(f"Warning: File not found: {file_path}")
            return self.raw_data

        try:
            with open(file_path, "r", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)

                for row in reader:
                    record = self.parse_record(row)
                    if record:
                        self.raw_data.append(record)

        except Exception as e:
            print(f"Error loading CSV file: {e}")

        return self.raw_data

    def parse_record(self, row: dict) -> Optional[AgricultureRecord]:
        """
        Parse a single row from the CSV into an AgricultureRecord.

        Args:
            row: Dictionary representing a CSV row

        Returns:
            AgricultureRecord or None if parsing fails
        """
        try:
            # Get values from the row, handling the farmers.gov CSV format
            program = row.get("Program", "")
            year = self._parse_int(row.get("Year", 0))
            state = row.get("State", "")
            county = row.get("County", "")
            commodity = row.get("Commodity", "")
            data_item = row.get("Data Item", "")
            value = self._parse_float(row.get("Value", 0))

            # Extract unit from the Data Item field (e.g., "BARLEY - PRODUCTION, MEASURED IN BU")
            unit = self._extract_unit(data_item)

            # Only include YEAR period data (not forecasts) for cleaner analysis
            period = row.get("Period", "")
            if period != "YEAR":
                return None

            return AgricultureRecord(
                program=program,
                year=year,
                state=state,
                county=county,
                commodity=commodity,
                data_item=data_item,
                value=value,
                unit=unit,
            )
        except Exception as e:
            print(f"Error parsing record: {e}")
            return None

    def _extract_unit(self, data_item: str) -> str:
        """Extract the unit of measurement from the data item string."""
        # Look for patterns like "MEASURED IN BU", "MEASURED IN GALLONS", etc.
        match = re.search(r"MEASURED IN (.+?)(?:$|\s*,)", data_item)
        if match:
            return match.group(1).strip()

        # Check for common patterns
        if "ACRES" in data_item:
            return "ACRES"
        if "HEAD" in data_item:
            return "HEAD"
        if "NUMBER OF TAPS" in data_item:
            return "TAPS"
        if "/ ACRE" in data_item:
            return "PER ACRE"
        if "/ TAP" in data_item:
            return "PER TAP"

        return ""

    def _parse_int(self, value) -> int:
        """Safely parse an integer value."""
        if isinstance(value, int):
            return value
        try:
            clean_value = str(value).replace(",", "").strip()
            return int(float(clean_value)) if clean_value else 0
        except (ValueError, TypeError):
            return 0

    def _parse_float(self, value) -> float:
        """Safely parse a float value."""
        if isinstance(value, (int, float)):
            return float(value)
        try:
            clean_value = str(value).replace(",", "").strip()
            return float(clean_value) if clean_value else 0.0
        except (ValueError, TypeError):
            return 0.0

    def validate_data(self) -> bool:
        """
        Validate the loaded data for completeness and consistency.

        Returns:
            True if data is valid, False otherwise
        """
        if not self.raw_data:
            print("Validation failed: No data loaded")
            return False

        valid_states = {"MAINE", "VERMONT", "NEW HAMPSHIRE"}
        issues = []

        # Determine year range from the data itself
        years = [r.year for r in self.raw_data if r.year > 0]
        min_year = min(years) if years else 0
        max_year = max(years) if years else 0

        for i, record in enumerate(self.raw_data):
            if record.state.upper() not in valid_states:
                issues.append(f"Record {i}: Unexpected state '{record.state}'")

            if record.value < 0:
                issues.append(f"Record {i}: Negative value {record.value}")

        if issues:
            print(f"Validation found {len(issues)} issues:")
            for issue in issues[:10]:
                print(f"  - {issue}")
            if len(issues) > 10:
                print(f"  ... and {len(issues) - 10} more issues")
            return False

        print(f"Validation passed: {len(self.raw_data)} records loaded successfully")
        return True

    def get_records(self) -> List[AgricultureRecord]:
        """Returns the loaded records."""
        return self.raw_data

    def load_multiple_files(self, file_paths: List[str]) -> List[AgricultureRecord]:
        """Load data from multiple CSV files."""
        all_records = []
        for path in file_paths:
            records = self.load_csv(path)
            all_records.extend(records)
        self.raw_data = all_records
        return all_records

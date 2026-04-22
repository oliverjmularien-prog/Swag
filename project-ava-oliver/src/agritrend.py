# """
# Agritrend - Main application class for agricultural trend analysis.
# """

# import os
# from typing import List, Optional
# from data_loader import DataLoader
# from data_analyzer import DataAnalyzer
# from data_visualizer import DataVisualizer
# from agriculture_record import AgricultureRecord
# from trend import Trend


# class Agritrend:
#     """
#     Main application class for analyzing agricultural trends in Maine, Vermont,
#     and New Hampshire.
#     """

#     def __init__(self, data_path: str = ""):
#         self.data_loader = DataLoader()
#         self.data_analyzer = DataAnalyzer()
#         self.visualizer = DataVisualizer()
#         self.data_path = data_path
#         self._records: List[AgricultureRecord] = []
#         self._trends: List[Trend] = []
        
#     ## added set_records (makes it more clean)    
#     def set_records(self, records: List[AgricultureRecord]) -> None:
#         """Set records directly for analysis."""
#         self._records = records

#     def run(self) -> None:
#         """Run the complete analysis pipeline."""
#         print("\n" + "=" * 60)
#         print("  AGRITREND - Agricultural Trend Analysis")
#         print("  Maine | Vermont | New Hampshire (2018-2025)")
#         print("=" * 60)

#         # Load data
#         print("\n📂 Loading data...")
#         self.load_data()

#         if not self._records:
#             print("❌ No data loaded. Please check the data file path.")
#             return

#         # Analyze data
#         print("\n📊 Analyzing trends...")
#         self.analyze_data()

#         # Display results
#         print("\n📈 Generating results...")
#         self.display_results()

#     def load_data(self, file_path: str = None) -> List[AgricultureRecord]:
#         """
#         Load data from CSV file.

#         Args:
#             file_path: Optional path to CSV file (uses default if not provided)

#         Returns:
#             List of loaded records
#         """
#         path = file_path or self.data_path
#         self._records = self.data_loader.load_csv(path)

#         if self._records:
#             print(f"✓ Loaded {len(self._records)} records")
#             self.data_loader.validate_data()

#         return self._records

#     def set_year_range(self, start_year: int = None, end_year: int = None) -> None:
#         """
#         Set year range filter for analysis.

#         Args:
#             start_year: Starting year (inclusive)
#             end_year: Ending year (inclusive)
#         """
#         self.data_analyzer.set_year_range(start_year, end_year)
#         year_str = []
#         if start_year:
#             year_str.append(f"from {start_year}")
#         if end_year:
#             year_str.append(f"to {end_year}")

#         if year_str:
#             print(f"✓ Year range set: {' '.join(year_str)}")
#         else:
#             print("✓ Year range cleared (using all years)")

#     def clear_year_range(self) -> None:
#         """Clear year range filter."""
#         self.data_analyzer.clear_year_range()
#         print("✓ Year range cleared (using all years)")

#     def set_state_filter(self, states: List[str] = None) -> bool:
#         """
#         Set state filter for analysis.

#         Args:
#             states: List of state names to filter by (e.g., ['MAINE', 'VERMONT'])

#         Returns:
#             True if filter was set successfully, False if no valid states
#         """
#         if not states:
#             self.data_analyzer.clear_state_filter()
#             print("✓ State filter cleared (using all states)")
#             return True

#         # Validate states
#         valid, invalid = self.data_analyzer.validate_states(states)

#         if invalid:
#             print(f"⚠ Invalid state(s) ignored: {', '.join(invalid)}")

#         if valid:
#             self.data_analyzer.set_state_filter(valid)
#             print(f"✓ State filter set: {', '.join(valid)}")
#             return True
#         else:
#             print("❌ No valid states provided. Filter not changed.")
#             print(
#                 "   Valid states are: " + ", ".join(self.data_analyzer.get_all_states())
#             )
#             return False

#     def clear_state_filter(self) -> None:
#         """Clear state filter."""
#         self.data_analyzer.clear_state_filter()
#         print("✓ State filter cleared (using all states)")

#     def clear_all_filters(self) -> None:
#         """Clear all filters and reset trend mode."""
#         self.data_analyzer.clear_all_filters()
#         print("✓ All filters cleared (trend mode reset to Overall)")

#     def set_trend_mode(self, mode: str) -> None:
#         """
#         Set the trend calculation mode.

#         Args:
#             mode: 'overall' for first-to-last comparison, 'yoy' for year-over-year average
#         """
#         self.data_analyzer.set_trend_mode(mode)
#         if mode == "yoy":
#             print("✓ Trend mode set to: Year-over-Year (average annual change)")
#         else:
#             print("✓ Trend mode set to: Overall (first year to last year)")

#     def toggle_trend_mode(self) -> str:
#         """Toggle between overall and year-over-year trend modes."""
#         current = self.data_analyzer.get_trend_mode()
#         new_mode = "yoy" if current == "overall" else "overall"
#         self.set_trend_mode(new_mode)
#         return new_mode

#     def get_trend_mode(self) -> str:
#         """Get the current trend mode."""
#         return self.data_analyzer.get_trend_mode()

#     def analyze_data(
#         self, records: List[AgricultureRecord] = None, combine_states: bool = True
#     ) -> List[Trend]:
#         """
#         Analyze loaded data to identify trends.

#         Args:
#             records: Optional list of records (uses loaded records if not provided)
#             combine_states: If True, combine all states into regional trends

#         Returns:
#             List of identified trends
#         """
#         data = records or self._records
#         self.data_analyzer.set_records(data)
#         self._trends = self.data_analyzer.analyze_trends(combine_states=combine_states)
#         self.visualizer.set_trends(self._trends)

#         mode = "regional (combined)" if combine_states else "per-state"
#         print(f"✓ Identified {len(self._trends)} {mode} commodity trends")

#         return self._trends

#     def display_results(self) -> None:
#         """Display analysis results."""
#         self.visualizer.display_summary()

#     def show_trend(self, commodity: str) -> None:
#         """
#         Display detailed trend for a specific commodity.

#         Args:
#             commodity: The commodity name
#         """
#         trend = self.visualizer.find_trend(commodity)
#         if trend:
#             self.visualizer.display_trend_chart(trend)

#             # Also show YoY breakdown if available
#             yoy_changes = self.data_analyzer.get_yoy_changes_for_commodity(commodity)
#             if yoy_changes:
#                 print("\n  Year-over-Year Changes:")
#                 for start_yr, end_yr, change in yoy_changes:
#                     arrow = "↑" if change > 0 else "↓" if change < 0 else "→"
#                     print(f"    {start_yr} → {end_yr}: {change:+.1f}% {arrow}")
#         else:
#             print(f"No trend found for {commodity}")

#     def compare_commodities(self, commodities: List[str]) -> None:
#         """
#         Compare multiple commodities.

#         Args:
#             commodities: List of commodities to compare
#         """
#         self.visualizer.display_comparison(commodities)

#     def generate_report(self, output_path: str = "agritrend_report.html") -> None:
#         """
#         Generate and save a report.

#         Args:
#             output_path: Filename for the report (saved to project/output/)
#         """
#         # Determine output directory (../output/ relative to src/)
#         script_dir = os.path.dirname(os.path.abspath(__file__))
#         output_dir = os.path.normpath(os.path.join(script_dir, "..", "output"))

#         # Create output directory if it doesn't exist
#         os.makedirs(output_dir, exist_ok=True)

#         # Build full path
#         full_path = os.path.join(output_dir, os.path.basename(output_path))

#         filter_str = self._get_filter_string()

#         report = self.visualizer.generate_report(
#             title=f"Agritrend: Agricultural Trends in New England{filter_str}"
#         )
#         report.export_to_file(full_path)

#     def get_top_growing(self, n: int = 5) -> None:
#         """Display top growing commodities."""
#         top = self.data_analyzer.get_top_growing_commodities(n)

#         filter_str = self._get_filter_string()

#         print("\n" + "=" * 50)
#         print(f"  Top {n} Growing Commodities{filter_str}")
#         print("=" * 50)

#         for i, (commodity, change) in enumerate(top, 1):
#             print(f"  {i}. {commodity}: {change:+.1f}%")

#     def get_declining(self, n: int = 5) -> None:
#         """Display declining commodities."""
#         declining = self.data_analyzer.get_declining_commodities(n)

#         filter_str = self._get_filter_string()

#         print("\n" + "=" * 50)
#         print(f"  Top {n} Declining Commodities{filter_str}")
#         print("=" * 50)

#         for i, (commodity, change) in enumerate(declining, 1):
#             print(f"  {i}. {commodity}: {change:+.1f}%")

#     def _get_filter_string(self) -> str:
#         """Get a string describing the current filters."""
#         parts = []

#         year_start, year_end = self.data_analyzer.get_year_range()
#         states = self.data_analyzer.get_state_filter()
#         mode = self.data_analyzer.get_trend_mode()

#         if states:
#             if len(states) == 1:
#                 parts.append(states[0])
#             else:
#                 parts.append("/".join(states))

#         if year_start or year_end:
#             s = year_start or "start"
#             e = year_end or "end"
#             parts.append(f"{s}-{e}")

#         if mode == "yoy":
#             parts.append("YoY avg")

#         if parts:
#             return f" ({', '.join(parts)})"
#         return ""

#     def list_commodities(self) -> List[str]:
#         """List all available commodities."""
#         commodities = self.data_analyzer.get_unique_commodities()
#         print("\nAvailable Commodities:")
#         for c in commodities:
#             print(f"  - {c}")
#         return commodities

#     def list_states(self) -> List[str]:
#         """List all available states."""
#         states = self.data_analyzer.get_unique_states()
#         print("\nAvailable States:")
#         for s in states:
#             print(f"  - {s}")
#         return states

#     def list_years(self) -> List[int]:
#         """List all available years."""
#         years = self.data_analyzer.get_unique_years()
#         if not years:
#             print("\nNo years available (no data loaded)")
#             return []
#         print(f"\nAvailable Years: {min(years)} - {max(years)}")
#         print(f"  {', '.join(str(y) for y in years)}")
#         return years

#     def get_records(self) -> List[AgricultureRecord]:
#         """Get all loaded records."""
#         return self._records

#     def get_trends(self) -> List[Trend]:
#         """Get all analyzed trends."""
#         return self._trends

"""
Agritrend - Main application class for agricultural trend analysis.
Refactored for Web/Flask compatibility (Returns strings instead of printing).
"""

import os
from typing import List, Optional
from data_loader import DataLoader
from data_analyzer import DataAnalyzer
from data_visualizer import DataVisualizer
from agriculture_record import AgricultureRecord
from trend import Trend

class Agritrend:
    """
    Main application class for analyzing agricultural trends.
    Modified to return strings for UI display.
    """

    def __init__(self, data_path: str = ""):
        self.data_loader = DataLoader()
        self.data_analyzer = DataAnalyzer()
        self.visualizer = DataVisualizer()
        self.data_path = data_path
        self._records: List[AgricultureRecord] = []
        self._trends: List[Trend] = []
        
    def set_records(self, records: List[AgricultureRecord]) -> str:
        """Set records directly and return status message."""
        self._records = records
        return f"✓ Data source updated with {len(records)} records."

    def load_data(self, file_path: str = None) -> str:
        """Load data from CSV and return status message."""
        path = file_path or self.data_path
        self._records = self.data_loader.load_csv(path)
        if self._records:
            return f"✓ Successfully loaded {len(self._records)} records from {os.path.basename(path)}."
        return "❌ Failed to load data. Please check the file path."

    def set_year_range(self, start_year: int = None, end_year: int = None) -> str:
        """Set year range and return status message."""
        self.data_analyzer.set_year_range(start_year, end_year)
        if not start_year and not end_year:
            return "✓ Year range cleared (using all available data)."
        
        range_msg = f"✓ Year range set: {start_year or 'Start'} to {end_year or 'End'}."
        return range_msg

    def set_state_filter(self, states: List[str] = None) -> str:
        """Set state filter and return status message."""
        if not states:
            self.data_analyzer.clear_state_filter()
            return "✓ State filter cleared (using all states)."

        valid, invalid = self.data_analyzer.validate_states(states)
        msg = ""
        if invalid:
            msg += f"⚠ Invalid state(s) ignored: {', '.join(invalid)}\n"

        if valid:
            self.data_analyzer.set_state_filter(valid)
            msg += f"✓ State filter set: {', '.join(valid)}"
        else:
            msg += "❌ No valid states provided. Filter not changed."
        return msg

    def clear_all_filters(self) -> str:
        """Reset all filters and return status."""
        self.data_analyzer.clear_all_filters()
        return "✓ All filters cleared. Analysis reset to default."

    def toggle_trend_mode(self) -> str:
        """Toggle trend mode and return the new status."""
        current = self.data_analyzer.get_trend_mode()
        new_mode = "yoy" if current == "overall" else "overall"
        self.data_analyzer.set_trend_mode(new_mode)
        display_name = "Year-over-Year (Avg Change)" if new_mode == "yoy" else "Overall (Start to End)"
        return f"✓ Trend calculation mode changed to: {display_name}"

    def analyze_data(self, combine_states: bool = True) -> str:
        """Analyze trends and return summary message."""
        self.data_analyzer.set_records(self._records)
        self._trends = self.data_analyzer.analyze_trends(combine_states=combine_states)
        self.visualizer.set_trends(self._trends)
        
        mode = "regional" if combine_states else "per-state"
        return f"✓ Analysis Complete: Identified {len(self._trends)} {mode} trends."

    def display_results(self) -> str:
        """Return the formatted summary from the visualizer."""
        # Note: You may need to update DataVisualizer.display_summary() to return a string
        return self.visualizer.display_summary()

    def show_trend(self, commodity: str) -> str:
        """Return a text-based trend report for a specific commodity."""
        trend = self.visualizer.find_trend(commodity)
        if not trend:
            return f" No trend found for '{commodity}'. Ensure the name is correct."

        output = [f"Detailed Trend: {commodity.upper()}"]
        output.append("-" * 30)
        
        # Add YoY breakdown if available
        yoy_changes = self.data_analyzer.get_yoy_changes_for_commodity(commodity)
        if yoy_changes:
            output.append("Year-over-Year Changes:")
            for start_yr, end_yr, change in yoy_changes:
                arrow = "↑" if change > 0 else "↓" if change < 0 else "→"
                output.append(f"  {start_yr} → {end_yr}: {change:+.1f}% {arrow}")
        else:
            output.append("No year-over-year data available for this range.")
            
        return "\n".join(output)

    def get_top_growing(self, n: int = 5) -> str:
        """Return formatted string of top growing commodities."""
        top = self.data_analyzer.get_top_growing_commodities(n)
        filter_str = self._get_filter_string()
        
        output = [f"Top {n} Growing Commodities{filter_str}", "=" * 40]
        for i, (comm, change) in enumerate(top, 1):
            output.append(f"{i}. {comm}: {change:+.1f}%")
        
        return "\n".join(output)

    def get_declining(self, n: int = 5) -> str:
        """Return formatted string of declining commodities."""
        declining = self.data_analyzer.get_declining_commodities(n)
        filter_str = self._get_filter_string()
        
        output = [f"Top {n} Declining Commodities{filter_str}", "=" * 40]
        for i, (comm, change) in enumerate(declining, 1):
            output.append(f"{i}. {comm}: {change:+.1f}%")
            
        return "\n".join(output)

    def _get_filter_string(self) -> str:
        """Internal helper to build filter description string."""
        parts = []
        year_start, year_end = self.data_analyzer.get_year_range()
        states = self.data_analyzer.get_state_filter()
        mode = self.data_analyzer.get_trend_mode()

        if states:
            parts.append("/".join(states))
        if year_start or year_end:
            parts.append(f"{year_start or 'start'}-{year_end or 'end'}")
        if mode == "yoy":
            parts.append("YoY avg")

        return f" ({', '.join(parts)})" if parts else ""

    def list_commodities(self) -> str:
        """Return list of available commodities as a string."""
        commodities = self.data_analyzer.get_unique_commodities()
        return "Available Commodities:\n" + "\n".join([f"  - {c}" for c in commodities])

    def list_states(self) -> str:
        """Return list of available states as a string."""
        states = self.data_analyzer.get_unique_states()
        return "Available States:\n" + "\n".join([f"  - {s}" for s in states])

    def list_years(self) -> str:
        """Return range of available years as a string."""
        years = self.data_analyzer.get_unique_years()
        if not years:
            return "No data loaded (no years available)."
        return f"Available Data: {min(years)} to {max(years)}\nYears: {', '.join(map(str, sorted(years)))}"

    def get_trends_data(self) -> list:
            """All trends as serializable dicts — for web API."""
            return [
                {
                    "commodity": t.commodity,
                    "direction": t.get_primary_direction(),
                    "metrics": [
                        {
                            "name": m.data_item,
                            "percent_change": round(m.percent_change, 2),
                            "points": [
                                {"year": dp.year, "value": dp.value}
                                for dp in m.get_data_points()
                            ]
                        }
                        for m in t.metrics
                    ]
                }
                for t in self._trends
            ]

    def get_top_growing_data(self, n: int = 5) -> list:
        """Top growing commodities as serializable dicts — for web API."""
        top = self.data_analyzer.get_top_growing_commodities(n)
        return [{"commodity": c, "percent_change": round(p, 2)} for c, p in top]

    def get_declining_data(self, n: int = 5) -> list:
        """Declining commodities as serializable dicts — for web API."""
        declining = self.data_analyzer.get_declining_commodities(n)
        return [{"commodity": c, "percent_change": round(p, 2)} for c, p in declining]

    def get_compare_data(self, commodities: list) -> list:
        """Returns data for multiple commodities — for comparison chart."""
        result = []
        for commodity in commodities:
            match = next(
                (t for t in self._trends if t.commodity.upper() == commodity.upper()),
                None
            )
            if not match:
                continue
            
            # grab first non-zero metric
            metric = next(
                (m for m in match.metrics if any(dp.value != 0 for dp in m.get_data_points())),
                None
            )
            if not metric:
                continue

            result.append({
                "commodity": match.commodity,
                "points": [
                    {"year": dp.year, "value": dp.value}
                    for dp in metric.get_data_points()
                ]
            })
        return result
        
    def get_commodity_data(self, commodity: str, start_year: int = None, end_year: int = None) -> dict:
        match = next(
            (t for t in self._trends if t.commodity.upper() == commodity.upper()),
            None
        )
        if not match:
            return None

        useful_metrics = [
            m for m in match.metrics
            if any(dp.value != 0 for dp in m.get_data_points())
        ]

        return {
            "commodity": match.commodity,
            "direction": match.get_primary_direction(),
            "metrics": [
                {
                    "name": m.data_item,
                    "percent_change": round(m.percent_change, 2),
                    "points": [
                        {"year": dp.year, "value": dp.value}
                        for dp in m.get_data_points()
                        # filter points by year range if provided
                        if (start_year is None or dp.year >= start_year)
                        and (end_year is None or dp.year <= end_year)
                    ]
                }
                for m in useful_metrics
            ]
        }

    def get_unique_commodities(self) -> list:
        """Plain list of commodity name strings — for web API."""
        return self.data_analyzer.get_unique_commodities()

    def get_trends(self) -> List[Trend]:
        """Get raw trend objects — used internally."""
        return self._trends
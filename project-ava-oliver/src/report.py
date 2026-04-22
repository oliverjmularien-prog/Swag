"""
Report class for generating summary reports from trend data.
"""

from typing import List
from trend import Trend


class Report:
    """Generates reports from analyzed trend data."""

    def __init__(self, title: str, trends: List[Trend] = None, summary: str = ""):
        self.title = title
        self.trends = trends or []
        self.summary = summary

    def set_trends(self, trends: List[Trend]) -> None:
        """Set the trends to include in the report."""
        self.trends = trends

    def generate_summary(self) -> str:
        """Generate a text summary of all trends."""
        if not self.trends:
            return "No trend data available."

        lines = []
        lines.append("\nME/VT/NH Regional Agricultural Trends:")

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
            lines.append(f"  Growing: {', '.join(sorted(increasing))}")
        if decreasing:
            lines.append(f"  Declining: {', '.join(sorted(decreasing))}")
        if stable:
            lines.append(f"  Stable: {', '.join(sorted(stable))}")

        self.summary = "\n".join(lines)
        return self.summary

    def generate_html(self) -> str:
        """
        Generate an HTML report.

        Returns:
            HTML string
        """
        html_parts = [
            "<!DOCTYPE html>",
            "<html>",
            "<head>",
            f"  <title>{self.title}</title>",
            "  <style>",
            "    body { font-family: Arial, sans-serif; margin: 40px; }",
            "    h1 { color: #2c3e50; }",
            "    h2 { color: #34495e; }",
            "    table { border-collapse: collapse; width: 100%; margin: 20px 0; }",
            "    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }",
            "    th { background-color: #3498db; color: white; }",
            "    tr:nth-child(even) { background-color: #f2f2f2; }",
            "    .increasing { color: green; }",
            "    .decreasing { color: red; }",
            "    .stable { color: gray; }",
            "  </style>",
            "</head>",
            "<body>",
            f"  <h1>{self.title}</h1>",
        ]

        if self.summary:
            html_parts.append(f"  <p>{self.summary.replace(chr(10), '<br>')}</p>")

        # Single table for all regional trends
        html_parts.append("  <h2>ME/VT/NH Regional Commodity Trends</h2>")
        html_parts.append("  <table>")
        html_parts.append(
            "    <tr><th>Commodity</th><th>Period</th><th>Direction</th><th>Details</th></tr>"
        )

        for trend in sorted(self.trends, key=lambda t: t.commodity):
            direction = trend.get_primary_direction()
            direction_class = direction

            details = []
            for metric in trend.metrics:
                details.append(f"{metric.data_item}: {metric.percent_change:+.1f}%")

            html_parts.append(f"    <tr>")
            html_parts.append(f"      <td>{trend.commodity}</td>")
            html_parts.append(f"      <td>{trend.start_year}-{trend.end_year}</td>")
            html_parts.append(f"      <td class='{direction_class}'>{direction}</td>")
            html_parts.append(f"      <td>{'; '.join(details[:3])}</td>")
            html_parts.append(f"    </tr>")

        html_parts.append("  </table>")

        html_parts.extend(["</body>", "</html>"])

        return "\n".join(html_parts)

    def generate_pdf(self) -> None:
        """
        Generate a PDF report.

        Note: This is a placeholder for future implementation.
        """
        print("PDF generation requires additional libraries (not implemented)")

    def export_to_file(self, file_path: str) -> None:
        """
        Export the report to a file.

        Args:
            file_path: Path to save the report
        """
        if file_path.endswith(".html"):
            content = self.generate_html()
        else:
            content = self._generate_text_report()

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        print(f"Report saved to: {file_path}")

    def _generate_text_report(self) -> str:
        """Generate a plain text report."""
        lines = [
            "=" * 70,
            f"  {self.title}",
            "=" * 70,
            "",
            self.generate_summary(),
            "",
            "-" * 70,
            "  DETAILED TREND ANALYSIS",
            "-" * 70,
        ]

        for trend in sorted(self.trends, key=lambda t: t.commodity):
            lines.append(str(trend))
            lines.append("")

        return "\n".join(lines)

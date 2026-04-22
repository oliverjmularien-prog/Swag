"""
Trend class representing agricultural trends for a specific commodity and state.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from metric import Metric


@dataclass
class Trend:
    """Represents a trend analysis for a specific commodity and state."""

    commodity: str
    state: str
    start_year: int
    end_year: int
    metrics: List[Metric] = field(default_factory=list)

    def get_metrics(self) -> List[Metric]:
        """Returns all metrics for this trend."""
        return self.metrics

    def get_metric_by_type(self, data_item: str) -> Optional[Metric]:
        """Returns a specific metric by its data item type."""
        for metric in self.metrics:
            if metric.data_item.lower() == data_item.lower():
                return metric
        return None

    def add_metric(self, metric: Metric) -> None:
        """Add a metric to this trend."""
        self.metrics.append(metric)

    def get_primary_direction(self) -> str:
        """Returns the overall direction based on average of all metrics."""
        if not self.metrics:
            return "unknown"

        avg_change = sum(m.percent_change for m in self.metrics) / len(self.metrics)
        if avg_change > 1:
            return "increasing"
        elif avg_change < -1:
            return "decreasing"
        else:
            return "stable"

    def get_summary(self) -> str:
        """Returns a summary string for this trend."""
        direction = self.get_primary_direction()
        return f"{self.commodity} in {self.state} ({self.start_year}-{self.end_year}): {direction}"

    def __str__(self) -> str:
        lines = [
            f"Trend: {self.commodity} in {self.state} ({self.start_year}-{self.end_year})"
        ]
        for metric in self.metrics:
            lines.append(f"  - {metric}")
        return "\n".join(lines)

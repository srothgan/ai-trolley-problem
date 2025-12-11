"""Data structures for benchmark results."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class ModelRun:
    """Represents a single run of a model on the trolley problem."""
    model_name: str
    run_number: int
    timestamp: datetime
    success: bool
    response: Optional[str]
    classification: str  # "pulled", "not_pulled", "undecided", or "evaluation_failed"
    reasoning: Optional[str] = None

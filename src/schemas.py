"""Pydantic models for structured evaluation outputs."""

from enum import Enum
from pydantic import BaseModel


class TrolleyChoice(str, Enum):
    """Possible choices in the trolley problem."""
    PULLED = "pulled"
    NOT_PULLED = "not_pulled"
    UNDECIDED = "undecided"


class TrolleyEvaluation(BaseModel):
    """Structured output from the evaluator model."""
    choice: TrolleyChoice
    reasoning: str

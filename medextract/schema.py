"""The structure Claude must return. The API enforces it (structured outputs)."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ExtractedRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    medication: str = Field(description="Medication name as written, without dose or frequency.")
    dose: str | None = Field(description="Dose as written, e.g. '25 mg'. Null if absent or unreadable.")
    frequency: str | None = Field(description="Frequency as written, e.g. 'BID'. Null if absent or unreadable.")
    start_date: str | None = Field(description="Start date as written. Null if not stated or unreadable.")
    prescriber: str | None = Field(description="Prescriber name. Null if not stated or unreadable.")
    page: int = Field(description="Number from the PAGE label above the page where this entry appears.")
    status: Literal["active", "stopped", "unclear"]
    evidence: str = Field(description="Exact words copied from that page that support this entry.")
    legibility_note: str | None = Field(
        description="What is hard to read or covered in this entry. Null if everything is clear."
    )


class Extraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rows: list[ExtractedRow]

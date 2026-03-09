# app/schemas/tools.py

from pydantic import BaseModel, Field


class GcContentArgs(BaseModel):
    seq: str = Field(..., min_length=1, description="DNA sequence (A/T/G/C)")


class ReverseComplementArgs(BaseModel):
    seq: str = Field(..., min_length=1, description="DNA sequence (A/T/G/C)")


class ParseHgvsArgs(BaseModel):
    hgvs: str = Field(
        ..., min_length=3, description="HGVS string, e.g. NM_000059.3:c.68_69delAG"
    )

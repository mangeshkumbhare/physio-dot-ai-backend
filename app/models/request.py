"""
app/models/request.py

Pydantic request models for the PhysioDotAI API.
"""

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """Incoming physiotherapy question from the API consumer."""

    question: str = Field(
        ...,
        min_length=5,
        max_length=2000,
        description="Natural language physiotherapy question.",
        examples=["What are the clinical tests for rotator cuff impingement?"],
    )

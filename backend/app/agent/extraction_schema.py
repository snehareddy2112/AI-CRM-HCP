from typing import Optional
from pydantic import BaseModel, Field


class InteractionExtraction(BaseModel):
    hcp_name: str = Field(
        description="Name of the Healthcare Professional / Doctor, e.g., 'Dr. Sarah Jenkins'"
    )
    interaction_date: Optional[str] = Field(
        default=None,
        description="Date of the interaction in YYYY-MM-DD format, or 'today' if happening today"
    )
    interaction_type: Optional[str] = Field(
        default=None,
        description="Type of interaction: Meeting, Call, Email, Conference, or Virtual"
    )
    summary: Optional[str] = Field(
        default=None,
        description="Detailed summary of discussion topics, clinical concerns, feedback, and key points"
    )
    sentiment: Optional[str] = Field(
        default=None,
        description="Doctor sentiment: Positive, Neutral, Negative, or Very Positive"
    )
    products_discussed: Optional[str] = Field(
        default=None,
        description="Pharmaceutical products, medications, or therapies discussed"
    )
    materials_shared: Optional[str] = Field(
        default=None,
        description="Materials, clinical trial papers, brochures, or samples provided"
    )
    follow_up_date: Optional[str] = Field(
        default=None,
        description="Scheduled follow-up date in YYYY-MM-DD format"
    )
    next_action: Optional[str] = Field(
        default=None,
        description="Agreed next action or task, e.g., 'Send phase 3 trial data', 'Schedule formulary review'"
    )
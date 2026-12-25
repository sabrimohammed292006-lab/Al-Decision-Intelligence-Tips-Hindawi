from pydantic import BaseModel, Field, field_validator
from typing import List

class DecisionCreate(BaseModel):
    title: str = Field(min_length=3, max_length=140)
    question: str = Field(min_length=10, max_length=2000)
    goals: str = Field(default="", max_length=2000)
    constraints: str = Field(default="", max_length=2000)
    alternatives: List[str] = Field(min_length=2, max_length=8)
    criteria: List[str] = Field(default_factory=list, max_length=10)

    @field_validator("alternatives")
    @classmethod
    def validate_alternatives(cls, values):
        cleaned = [v.strip() for v in values if v and v.strip()]
        if len(cleaned) < 2:
            raise ValueError("أدخل بديلين على الأقل.")
        if len(set(x.casefold() for x in cleaned)) != len(cleaned):
            raise ValueError("يوجد بديل مكرر.")
        return cleaned

    @field_validator("criteria")
    @classmethod
    def clean_criteria(cls, values):
        return [v.strip() for v in values if v and v.strip()]

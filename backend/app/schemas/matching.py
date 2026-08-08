from pydantic import BaseModel, Field


class JobMatch(BaseModel):
    match_score: int = Field(ge=0, le=100)

    technical_score: int = Field(ge=0, le=100)
    experience_score: int = Field(ge=0, le=100)
    domain_score: int = Field(ge=0, le=100)
    architecture_score: int = Field(ge=0, le=100)
    leadership_score: int = Field(ge=0, le=100)
    cloud_score: int = Field(ge=0, le=100)
    location_score: int = Field(ge=0, le=100)

    matched_skills: list[str]
    missing_skills: list[str]
    strengths: list[str]
    risks: list[str]

    recommendation: str
    reason: str

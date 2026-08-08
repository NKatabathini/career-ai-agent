from pydantic import BaseModel, Field


class JobCreate(BaseModel):
    company: str
    title: str
    location: str = ""
    description: str = Field(min_length=20)
    url: str | None = None
    salary_min: float | None = None
    salary_max: float | None = None

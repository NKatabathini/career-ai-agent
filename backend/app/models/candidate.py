import uuid

from sqlalchemy import Float, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class Candidate(Base):
    __tablename__ = "candidate"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    name: Mapped[str] = mapped_column(String(200))
    current_title: Mapped[str] = mapped_column(String(200))
    current_company: Mapped[str] = mapped_column(String(200))
    years_experience: Mapped[float] = mapped_column(Float)
    location: Mapped[str] = mapped_column(String(100))

    target_locations: Mapped[list] = mapped_column(JSONB, default=list)
    target_roles: Mapped[list] = mapped_column(JSONB, default=list)
    skills: Mapped[dict] = mapped_column(JSONB, default=dict)
    domains: Mapped[list] = mapped_column(JSONB, default=list)

    minimum_salary: Mapped[float] = mapped_column(Float)

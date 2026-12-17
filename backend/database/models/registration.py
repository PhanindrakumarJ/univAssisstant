from datetime import datetime
from sqlalchemy import DateTime,ForeignKey, String, Integer, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.models.base import Base

class Registration(Base):
    __tablename__ = "registrations"
    
    id: Mapped[int] = mapped_column(primary_key=True)

    phone_number: Mapped[str] = mapped_column(String(15), unique=True)

    programme_id: Mapped[int] = mapped_column(ForeignKey("programmes.id"))

    graduation_degree: Mapped[str] = mapped_column(String(150))

    specialization: Mapped[str] = mapped_column(String(150))

    university_name: Mapped[str] = mapped_column(String(200))

    graduation_year: Mapped[int] = mapped_column(Integer)

    percentage_or_cgpa: Mapped[float] = mapped_column(Numeric(5, 2))

    registration_status: Mapped[str] = mapped_column(String(50),default="Pending")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now())


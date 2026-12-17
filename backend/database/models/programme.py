from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.models.base import Base

class Programme(Base):
    __tablename__ = "programmes"
    id: Mapped[int] = mapped_column(primary_key=True)
    programme_name: Mapped[str] = mapped_column(String(50))
    description: Mapped[Text] = mapped_column(Text(150))
    degree_level: Mapped[str] = mapped_column(String(50))
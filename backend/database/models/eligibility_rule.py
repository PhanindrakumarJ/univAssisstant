from sqlalchemy import Text, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.models.base import Base


class EligibilityRule(Base):
    __tablename__ = 'eligibility_rules'

    id: Mapped[int] = mapped_column(primary_key=True)

    programme_id : Mapped[int] = mapped_column(ForeignKey("programmes.id"))

    rule_name : Mapped[str] = mapped_column(String(150))

    description : Mapped[str] = mapped_column(Text)


    
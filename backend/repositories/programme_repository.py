from sqlalchemy import select
from sqlalchemy.orm import session

from backend.database.models import Programme


def get_all_programmes(db:session):
    statement = select(Programme)

    result = db.scalars(statement).all()

    return result


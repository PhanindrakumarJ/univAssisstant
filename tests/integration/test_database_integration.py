#  Check the data in the db by running this file explicitly using
# 'python test_database_integration.py' Command in the PS terminal
# existing code fetches data from 1 table related to code-first and the other
# related to 1 table from db-first. This File neither run during compile nor in Run Time apart 
# from running it explicitly.




from sqlalchemy import select

from backend.database.connection import SessionLocal
from backend.database.models.programme import Programme
from backend.database.models.knowledge_base.models import UniversityDocuments
from sqlalchemy import func


with SessionLocal() as db:


    programme = db.scalars(
        select(Programme).limit(1)
    ).first()

    # Code-First query
    programme_count = db.scalar(
        select(func.count()).select_from(Programme)
    )

    document_count = db.scalar(
        select(func.count()).select_from(UniversityDocuments)
    )

    print("Programmes:", programme_count)
    print("University Documents:", document_count)

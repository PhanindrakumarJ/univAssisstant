from fastapi import FastAPI, Depends

from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.api.v1.routers import programme


app = FastAPI(
    title="univAssisstant API",
    description="University Master's Admission Assistant",
    version="1.0.0"
)

app.include_router(
    programme.router,
    prefix="/api/v1"
)

@app.get("/")
def root():
    return {
        "message": "University Assistant API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

# .scalar_one()	Exactly one scalar value; raises an error otherwise

@app.get("/db-check")
def database_check(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1")).scalar_one()

    return {
        "database": "connected",
        "query_result": result
    }

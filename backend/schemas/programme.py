from pydantic import BaseModel, ConfigDict



# A quick recap:
# - BaseModel: makes this a Pydantic schema.
# - The included fields define what the API response should expose.
# - from_attributes=True: allows Pydantic to read values directly from a SQLAlchemy Programme object.


class ProgrammeResponse(BaseModel):
    id: int
    programme_name: str
    description: str
    degree_level: str

    model_config = ConfigDict(from_attributes=True)

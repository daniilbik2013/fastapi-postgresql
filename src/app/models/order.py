from pydantic import BaseModel, Field

class UpdateStatus(BaseModel):
    status: str = Field(min_length=4, max_length=20)
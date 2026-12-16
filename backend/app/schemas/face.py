from datetime import datetime
from pydantic import BaseModel, ConfigDict


class FaceSampleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    model_version: str

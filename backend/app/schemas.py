from pydantic import BaseModel, Field


class ActivityEvent(BaseModel):
    action: str = Field(min_length=1, max_length=80)
    detail: str = Field(default="", max_length=240)

from pydantic import BaseModel, Field


class WidgetCreate(BaseModel):
    name: str = Field(min_length=5, max_length=44)
    complexity_score: int = Field(ge=0)


class WidgetAccepted(BaseModel):
    id: int
    status: str


class RateLimitStatus(BaseModel):
    normal_requests_used: int
    normal_requests_limit: int
    normal_requests_remaining: int
    normal_reset_seconds: int
    priority_requests_used: int
    priority_requests_limit: int
    priority_requests_remaining: int
    priority_reset_seconds: int

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, HttpUrl, Field

class URLRequest(BaseModel):
    original_url: HttpUrl = Field(..., description="URL larga a acortar")
    expires_days: int = Field(30, ge=1, le=365, description="Días hasta expiración")

class URLResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str
    expires_at: str
    created_at: str
    clicks: int = 0

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str

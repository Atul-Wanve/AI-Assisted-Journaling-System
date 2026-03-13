from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel


class EntryCreate(BaseModel):
    user_id: str
    ambience: Optional[str] = None
    title: Optional[str] = None
    content: str


class EntryBase(BaseModel):
    id: int
    user_id: str
    ambience: Optional[str] = None
    title: Optional[str] = None
    content: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    mood_label: Optional[str] = None
    mood_score: Optional[str] = None

    class Config:
        from_attributes = True


class EntryAnalyze(BaseModel):
    text: str


class EntryAnalyzeResponse(BaseModel):
    emotion: str
    keywords: List[str]
    summary: str


class EntryInsight(BaseModel):
    total_entries: int
    top_emotion: str
    most_used_ambience: Optional[str]
    recent_keywords: List[str]

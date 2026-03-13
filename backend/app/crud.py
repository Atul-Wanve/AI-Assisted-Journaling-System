from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from collections import Counter

from . import models, schemas


def get_entry(db: Session, entry_id: int):
    return db.query(models.JournalEntry).filter(models.JournalEntry.id == entry_id).first()


def get_entries(db: Session, user_id: str = None, skip: int = 0, limit: int = 100):
    query = db.query(models.JournalEntry)
    if user_id:
        query = query.filter(models.JournalEntry.user_id == user_id)
    return query.order_by(desc(models.JournalEntry.created_at)).offset(skip).limit(limit).all()


def create_entry(db: Session, entry: schemas.EntryCreate, mood_label: str, mood_score: str):
    db_entry = models.JournalEntry(
        user_id=entry.user_id,
        title=entry.title,
        content=entry.content,
        ambience=entry.ambience,
        mood_label=mood_label,
        mood_score=mood_score,
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry


def get_insights(db: Session, user_id: str = None):
    query = db.query(models.JournalEntry)
    if user_id:
        query = query.filter(models.JournalEntry.user_id == user_id)
    
    entries = query.all()
    total = len(entries)
    
    if total == 0:
        return {
            "total_entries": 0,
            "top_emotion": "neutral",
            "most_used_ambience": None,
            "recent_keywords": []
        }

    # Get emotion counts
    emotions = [e.mood_label for e in entries if e.mood_label]
    emotion_counts = Counter(emotions)
    top_emotion = emotion_counts.most_common(1)[0][0] if emotion_counts else "neutral"
    
    # Get most used ambience
    ambiences = [e.ambience for e in entries if e.ambience]
    ambience_counts = Counter(ambiences)
    most_used_ambience = ambience_counts.most_common(1)[0][0] if ambience_counts else None
    
    # Get recent keywords (simple approach)
    recent_entries = query.order_by(desc(models.JournalEntry.created_at)).limit(5).all()
    recent_keywords = []
    for entry in recent_entries:
        if entry.content:
            words = entry.content.lower().split()
            # Filter common words and take first few
            keywords = [word for word in words if len(word) > 3][:3]
            recent_keywords.extend(keywords)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_keywords = []
    for keyword in recent_keywords:
        if keyword not in seen:
            seen.add(keyword)
            unique_keywords.append(keyword)

    return {
        "total_entries": total,
        "top_emotion": top_emotion,
        "most_used_ambience": most_used_ambience,
        "recent_keywords": unique_keywords[:10]  # Limit to 10 keywords
    }

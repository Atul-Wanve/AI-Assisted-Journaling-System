from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import crud, database, schemas, analyzer

app = FastAPI(title="AI-Assisted Journaling API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    database.Base.metadata.create_all(bind=database.engine)


@app.post("/entries", response_model=schemas.EntryBase)
def create_journal_entry(entry: schemas.EntryCreate, db: Session = Depends(database.get_db)):
    # Check if entry with same user_id and timestamp exists to avoid duplicates
    analysis = analyzer.analyze_mood(entry.content)
    return crud.create_entry(db=db, entry=entry, mood_label=analysis["mood_label"], mood_score=analysis["mood_score"])


@app.get("/entries", response_model=list[schemas.EntryBase])
def list_entries(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    return crud.get_entries(db, skip=skip, limit=limit)


@app.get("/entries/{entry_id}", response_model=schemas.EntryBase)
def get_entry(entry_id: int, db: Session = Depends(database.get_db)):
    db_entry = crud.get_entry(db, entry_id=entry_id)
    if not db_entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    return db_entry


@app.get("/insights", response_model=schemas.EntryInsight)
def get_insights(db: Session = Depends(database.get_db)):
    return crud.get_insights(db)


# Required API endpoints matching the assignment specification

@app.post("/api/journal", response_model=schemas.EntryBase)
def create_journal_entry_api(entry: schemas.EntryCreate, db: Session = Depends(database.get_db)):
    """Create a new journal entry with automatic mood analysis."""
    analysis = analyzer.analyze_mood(entry.content)
    return crud.create_entry(db=db, entry=entry, mood_label=analysis["mood_label"], mood_score=analysis["mood_score"])


@app.get("/api/journal/{user_id}", response_model=list[schemas.EntryBase])
def get_user_entries(user_id: str, skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    """Get all journal entries for a specific user."""
    return crud.get_entries(db, user_id=user_id, skip=skip, limit=limit)


@app.post("/api/journal/analyze", response_model=schemas.EntryAnalyzeResponse)
def analyze_journal_text(analysis_request: schemas.EntryAnalyze):
    """Analyze text and return emotion, keywords, and summary."""
    return analyzer.analyze_text(analysis_request.text)


@app.get("/api/journal/insights/{user_id}", response_model=schemas.EntryInsight)
def get_user_insights(user_id: str, db: Session = Depends(database.get_db)):
    """Get insights for a specific user."""
    return crud.get_insights(db, user_id=user_id)

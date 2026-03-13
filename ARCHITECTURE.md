# AI-Assisted Journaling System - Architecture Documentation

## Overview

This document outlines the architecture of the AI-Assisted Journaling System, a full-stack prototype that allows users to create journal entries, analyze emotions using AI, and view insights over time. The system is designed to be scalable, secure, and cost-effective.

## System Architecture

### High-Level Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   React Frontend│    │   FastAPI Backend │    │   SQLite Database│
│   (Vite)        │◄──►│   (Python)       │◄──►│   (Local)       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   VADER Analyzer │
                       │   (Sentiment)    │
                       └──────────────────┘
```

### Technology Stack

**Frontend:**
- React 18 with TypeScript
- Vite for build tooling
- Axios for API communication
- CSS-in-JS for styling

**Backend:**
- FastAPI (Python) for REST API
- SQLAlchemy ORM for database operations
- SQLite for local development
- Pydantic for data validation
- VADER Sentiment Analyzer for emotion analysis

**Database:**
- SQLite (development)
- PostgreSQL/MongoDB ready (production)

## Data Model

### JournalEntry Entity

```sql
CREATE TABLE journal_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id VARCHAR(255) NOT NULL,
    ambience VARCHAR(64),
    title VARCHAR(255),
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    mood_label VARCHAR(64),
    mood_score VARCHAR(64)
);
```

### Key Fields

- **user_id**: Unique identifier for user isolation
- **ambience**: Session type (forest, ocean, mountain)
- **content**: User's journal entry text
- **mood_label**: Analyzed emotion (positive/negative/neutral)
- **mood_score**: Numeric sentiment score

## API Endpoints

### Required Endpoints

1. **POST /api/journal**
   - Creates new journal entry with automatic mood analysis
   - Input: `{userId, ambience, title, text}`
   - Output: Complete entry with analysis

2. **GET /api/journal/{userId}**
   - Retrieves all entries for a specific user
   - Supports pagination (skip, limit)
   - Returns entries sorted by creation date

3. **POST /api/journal/analyze**
   - Analyzes text and returns emotion insights
   - Input: `{text}`
   - Output: `{emotion, keywords, summary}`

4. **GET /api/journal/insights/{userId}**
   - Provides user-specific insights
   - Output: `{totalEntries, topEmotion, mostUsedAmbience, recentKeywords}`

## Scaling Strategy for 100k Users

### 1. Database Scaling

**Current State:** SQLite (single-file, local)
**Production Strategy:**
- **Primary Database:** PostgreSQL with connection pooling
- **Read Replicas:** Multiple read replicas for query distribution
- **Sharding:** User-based sharding by user_id hash
- **Caching Layer:** Redis for frequently accessed data

```python
# Database connection pooling
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True
)
```

### 2. Application Scaling

**Current State:** Single FastAPI instance
**Production Strategy:**
- **Containerization:** Docker with Kubernetes orchestration
- **Load Balancing:** Nginx or cloud load balancer
- **Auto-scaling:** Based on CPU/memory usage
- **Microservices:** Separate services for analysis and storage

### 3. Frontend Scaling

**Current State:** Single React app
**Production Strategy:**
- **CDN:** Static asset distribution
- **SSR/SSG:** Next.js for better performance
- **Bundle Optimization:** Code splitting and lazy loading

## LLM Cost Optimization

### 1. Caching Strategy

**Problem:** LLM API calls are expensive
**Solution:** Multi-level caching

```python
# Redis-based result caching
import redis
import hashlib

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def get_cached_analysis(text):
    key = f"analysis:{hashlib.md5(text.encode()).hexdigest()}"
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None

def cache_analysis(text, result, ttl=3600):
    key = f"analysis:{hashlib.md5(text.encode()).hexdigest()}"
    redis_client.setex(key, ttl, json.dumps(result))
```

**Cache Layers:**
- **L1 Cache:** In-memory (application level)
- **L2 Cache:** Redis (distributed)
- **L3 Cache:** Database (persistent)

### 2. Analysis Optimization

**Text Preprocessing:**
- Remove stop words and normalize text
- Limit analysis to unique phrases
- Batch similar texts for bulk processing

**Smart Analysis:**
- Only analyze when content changes significantly
- Use lightweight models for preliminary filtering
- Reserve expensive LLM calls for complex cases

### 3. Rate Limiting and Quotas

```python
# Rate limiting per user
from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/journal/analyze")
@limiter.limit("10/minute")  # 10 requests per minute per IP
async def analyze_text(request: Request, text: str):
    # Analysis logic
    pass
```

## Caching Repeated Analysis

### 1. Content-Based Caching

```python
def get_or_analyze_text(text):
    # Generate cache key from content hash
    content_hash = hashlib.sha256(text.encode()).hexdigest()
    
    # Check cache first
    cached_result = cache.get(f"analysis:{content_hash}")
    if cached_result:
        return cached_result
    
    # Perform analysis
    result = perform_llm_analysis(text)
    
    # Cache result with appropriate TTL
    cache.setex(f"analysis:{content_hash}", 86400, result)  # 24 hours
    
    return result
```

### 2. User-Specific Caching

```python
# Cache per user to respect privacy
def get_user_cached_analysis(user_id, text):
    content_hash = hashlib.sha256(text.encode()).hexdigest()
    cache_key = f"user:{user_id}:analysis:{content_hash}"
    
    cached = cache.get(cache_key)
    if cached:
        return cached
    
    result = perform_analysis(text)
    cache.setex(cache_key, 3600, result)  # 1 hour per user
    
    return result
```

### 3. Cache Invalidation Strategy

- **Time-based:** TTL for analysis results
- **Content-based:** Invalidate when text changes
- **User-based:** Separate caches per user
- **Global:** Clear all caches on model updates

## Security and Data Protection

### 1. Data Encryption

**At Rest:**
- Database encryption (PostgreSQL pgcrypto)
- File system encryption for SQLite
- Encrypted backups

**In Transit:**
- HTTPS/TLS for all API communications
- CORS policy enforcement
- Secure headers

### 2. Authentication and Authorization

**Current State:** No auth (prototype)
**Production Implementation:**
- JWT tokens for session management
- OAuth2 for third-party integrations
- Role-based access control (RBAC)

```python
# JWT Authentication example
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

async def get_current_user(token: str = Depends(security)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

### 3. Data Privacy

**User Isolation:**
- All queries include user_id filter
- Database views for data separation
- Audit logging for access tracking

**Sensitive Data Handling:**
- No PII in journal entries (by design)
- Content filtering for sensitive information
- Right to be forgotten implementation

### 4. Rate Limiting and DDoS Protection

```python
# Advanced rate limiting
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request, exc):
    return JSONResponse(
        status_code=429,
        content={"error": "Rate limit exceeded"}
    )
```

## Monitoring and Observability

### 1. Logging Strategy

```python
import logging
from structlog import get_logger

logger = get_logger()

@app.post("/api/journal")
async def create_entry(entry: EntryCreate):
    logger.info("Creating journal entry", 
                user_id=entry.user_id, 
                ambience=entry.ambience)
    # Implementation
    logger.info("Entry created successfully", entry_id=new_entry.id)
```

### 2. Metrics Collection

- **Performance:** Response times, throughput
- **Error Rates:** Failed requests, analysis errors
- **Usage:** Active users, analysis frequency
- **Cost:** LLM API usage, cache hit rates

### 3. Health Checks

```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected",
        "cache": "available",
        "llm": "reachable"
    }
```

## Deployment Strategy

### 1. Development Environment

- Local SQLite database
- Hot reload for frontend and backend
- Mock LLM responses for testing

### 2. Staging Environment

- PostgreSQL database
- Redis cache
- Mock LLM with realistic responses
- Load testing setup

### 3. Production Environment

- Containerized deployment (Docker)
- Kubernetes orchestration
- Cloud database (AWS RDS, GCP Cloud SQL)
- CDN for static assets
- Monitoring and alerting

## Future Enhancements

### 1. Advanced Analytics

- Trend analysis over time
- Pattern detection in user behavior
- Predictive insights based on historical data

### 2. Integration Capabilities

- Third-party wellness app integration
- Wearable device data correlation
- Calendar integration for session tracking

### 3. Advanced AI Features

- Personalized emotion models per user
- Context-aware analysis (time of day, weather)
- Multi-modal analysis (text + voice + images)

## Conclusion

This architecture provides a solid foundation for scaling the AI-Assisted Journaling System to handle 100k users while maintaining performance, security, and cost-effectiveness. The modular design allows for incremental improvements and technology upgrades as the system grows.
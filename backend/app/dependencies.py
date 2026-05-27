import time
from collections import defaultdict
from typing import Dict, List
from fastapi import Depends, HTTPException, status
from app.auth.middleware import get_current_user
from app.config import settings

# Global dictionary tracking user request timestamps (in-memory for MVP simplicity)
# Key: user_id, Value: List of epoch timestamps of successful API calls
USER_REQUESTS_LOG: Dict[str, List[float]] = defaultdict(list)

async def check_rate_limit(user: dict = Depends(get_current_user)) -> dict:
    """
    FastAPI dependency that enforces the rate limit constraint of 10 queries per minute per user.
    Uses an in-memory sliding window queue.
    """
    user_id = user["user_id"]
    now = time.time()
    
    # Prune timestamps older than 60 seconds
    USER_REQUESTS_LOG[user_id] = [t for t in USER_REQUESTS_LOG[user_id] if now - t < 60]
    
    # Check if limit is hit
    if len(USER_REQUESTS_LOG[user_id]) >= settings.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Maximum {settings.RATE_LIMIT_PER_MINUTE} queries per minute."
        )
        
    # Log current query timestamp
    USER_REQUESTS_LOG[user_id].append(now)
    
    return user

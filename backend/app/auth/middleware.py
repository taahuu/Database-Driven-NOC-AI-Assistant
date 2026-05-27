from typing import Optional, Dict, Any
import jwt
from fastapi import Request, HTTPException, Security, status
from fastapi.security import APIKeyHeader, HTTPBearer, HTTPAuthorizationCredentials

from app.config import settings

# Setup standard security headers for dependency lookup
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
security_bearer = HTTPBearer(auto_error=False)

async def get_current_user(
    request: Request,
    token: Optional[HTTPAuthorizationCredentials] = Security(security_bearer),
    api_key: Optional[str] = Security(api_key_header),
) -> Dict[str, Any]:
    """
    FastAPI dependency to verify JWT tokens (SSO Integration standard)
    with a fallback for development onboarding via a static X-API-Key.
    
    Returns a dictionary describing the verified user credentials.
    Raises 401 Unauthorized if neither credential is valid.
    """
    # 1. Attempt JWT verification first (Corporate SSO simulation)
    if token:
        try:
            payload = jwt.decode(
                token.credentials,
                settings.JWT_SECRET,
                algorithms=[settings.JWT_ALGORITHM]
            )
            # Standard claims extraction
            user_id = payload.get("sub")
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token payload: missing 'sub' claim."
                )
            return {
                "user_id": user_id,
                "email": payload.get("email"),
                "roles": payload.get("roles", ["user"]),
                "auth_method": "sso_jwt"
            }
        except jwt.PyJWTError as e:
            # If JWT was provided but invalid, we only fail immediately if there's no API Key fallback
            if not api_key:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=f"Invalid or expired SSO token: {str(e)}"
                )

    # 2. Attempt API Key fallback for local onboarding/testing
    if api_key:
        if api_key == settings.X_API_KEY:
            return {
                "user_id": "dev-onboarding-user",
                "email": "dev-onboarding@noc.internal",
                "roles": ["admin"],
                "auth_method": "api_key"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid X-API-Key provided."
            )

    # 3. Fallback: neither authentication credentials were provided
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication credentials not provided. Provide a valid JWT or 'X-API-Key'."
    )

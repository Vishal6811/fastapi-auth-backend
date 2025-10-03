from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from src.app.core.security import get_current_user


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith("/api/v1"):
            # Skip authentication for public endpoints
            if request.url.path not in ["/api/v1/login", "/api/v1/register"]:
                authorization: str = request.headers.get("Authorization")
                if not authorization:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Authorization header missing",
                        headers={"WWW-Authenticate": "Bearer"},
                    )
                try:
                    # Ensure proper splitting for Bearer token
                    if not authorization.startswith("Bearer "):
                        raise HTTPException(
                            status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid authorization header format",
                            headers={"WWW-Authenticate": "Bearer"},
                        )
                    token = authorization.split("Bearer ")[1].strip()
                    await get_current_user(token)  # Validate token
                except IndexError:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid authorization header format",
                        headers={"WWW-Authenticate": "Bearer"},
                    )
                except Exception as e:
                    # Catch any errors from get_current_user (e.g., invalid token)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=str(e) or "Invalid token",
                        headers={"WWW-Authenticate": "Bearer"},
                    )
        response = await call_next(request)
        return response
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from app.auth.security import create_access_token
from datetime import timedelta

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class TokenRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/token", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def login(token_request: TokenRequest):
    """
    Authenticate and get access token.
    
    For demo purposes, any username/password combination will work.
    In production, verify against a user database.
    """
    # Simple authentication - in production, verify username/password
    # For this demo, we accept any credentials
    if not token_request.username or not token_request.password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username and password are required"
        )
    
    # Create token with username in payload
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": token_request.username},
        expires_delta=access_token_expires
    )
    
    return TokenResponse(access_token=access_token, token_type="bearer")


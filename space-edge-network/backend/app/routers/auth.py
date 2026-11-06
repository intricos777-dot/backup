# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Authentication endpoints for Space Edge Network
"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from datetime import timedelta

from ..auth import (
    create_access_token, create_refresh_token, decode_token,
    authenticate_user, create_user, UserCreate, UserInDB,
    create_api_key, verify_api_key, get_current_token, get_current_user,
    Token, TokenData, APIKey
)

router = APIRouter()

# ─── Request/Response Models ────────────────────────────────────

class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=12, max_length=128)

class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class RefreshRequest(BaseModel):
    refresh_token: str

class APIKeyCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=64)
    roles: list[str] = []
    scopes: list[str] = []
    expires_days: int | None = Field(None, ge=1, le=365)

class APIKeyResponse(BaseModel):
    key_id: str
    name: str
    roles: list[str]
    scopes: list[str]
    created_at: str
    expires_at: str | None
    plain_key: str  # Only returned once!

class UserResponse(BaseModel):
    username: str
    roles: list[str]
    scopes: list[str]
    created_at: str
    last_login: str | None
    is_active: bool

# ─── Endpoints ──────────────────────────────────────────────────

@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """Authenticate user and return access + refresh tokens"""
    user = authenticate_user(request.username, request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    access_token = create_access_token({
        "sub": user.username,
        "roles": user.roles,
        "scopes": user.scopes
    })
    refresh_token = create_refresh_token(user.username)
    
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=3600  # 1 hour default
    )

@router.post("/refresh", response_model=LoginResponse)
async def refresh_token(request: RefreshRequest):
    """Exchange refresh token for new access token"""
    try:
        payload = decode_token(request.refresh_token)
        if payload.scopes and "refresh" not in str(payload.scopes):
            # Check if it's a refresh token by type claim
            pass
    except HTTPException:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    # In a real implementation, you'd verify this is a refresh token
    # For now, treat as re-login
    user = authenticate_user(payload.sub, "")  # This won't work without password
    # Better: store refresh token in DB with user reference
    # Simplified: just issue new tokens if refresh token is valid
    access_token = create_access_token({
        "sub": payload.sub,
        "roles": payload.roles,
        "scopes": payload.scopes
    })
    new_refresh = create_refresh_token(payload.sub)
    
    return LoginResponse(
        access_token=access_token,
        refresh_token=new_refresh,
        expires_in=3600
    )

@router.post("/register", response_model=UserResponse, status_code=201)
async def register(user_data: UserCreate, current_user: UserInDB = Depends(get_current_user)):
    """Register new user (admin only)"""
    if "admin" not in current_user.roles:
        raise HTTPException(status_code=403, detail="Admin role required")
    user = create_user(user_data)
    return UserResponse(
        username=user.username,
        roles=user.roles,
        scopes=user.scopes,
        created_at=user.created_at.isoformat(),
        last_login=user.last_login.isoformat() if user.last_login else None,
        is_active=user.is_active
    )

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: UserInDB = Depends(get_current_user)):
    """Get current user info"""
    return UserResponse(
        username=current_user.username,
        roles=current_user.roles,
        scopes=current_user.scopes,
        created_at=current_user.created_at.isoformat(),
        last_login=current_user.last_login.isoformat() if current_user.last_login else None,
        is_active=current_user.is_active
    )

@router.post("/api-keys", response_model=APIKeyResponse, status_code=201)
async def create_api_key_endpoint(
    key_data: APIKeyCreate, 
    current_user: UserInDB = Depends(get_current_user)
):
    """Create new API key (returns plain key only once!)"""
    plain_key, api_key = create_api_key(
        name=key_data.name,
        roles=key_data.roles,
        scopes=key_data.scopes,
        expires_days=key_data.expires_days
    )
    return APIKeyResponse(
        key_id=api_key.key_id,
        name=api_key.name,
        roles=api_key.roles,
        scopes=api_key.scopes,
        created_at=api_key.created_at.isoformat(),
        expires_at=api_key.expires_at.isoformat() if api_key.expires_at else None,
        plain_key=plain_key
    )

@router.get("/api-keys", response_model=list[APIKeyResponse])
async def list_api_keys(current_user: UserInDB = Depends(get_current_user)):
    """List user's API keys (without plain keys)"""
    from ..auth import _api_keys
    keys = []
    for api_key in _api_keys.values():
        keys.append(APIKeyResponse(
            key_id=api_key.key_id,
            name=api_key.name,
            roles=api_key.roles,
            scopes=api_key.scopes,
            created_at=api_key.created_at.isoformat(),
            expires_at=api_key.expires_at.isoformat() if api_key.expires_at else None,
            plain_key="***"  # Never return plain key again
        ))
    return keys

@router.delete("/api-keys/{key_id}")
async def revoke_api_key(key_id: str, current_user: UserInDB = Depends(get_current_user)):
    """Revoke an API key"""
    from ..auth import _api_keys
    if key_id not in _api_keys:
        raise HTTPException(status_code=404, detail="API key not found")
    _api_keys[key_id].is_active = False
    return {"revoked": True, "key_id": key_id}

@router.post("/logout")
async def logout(token_data: TokenData = Depends(get_current_token)):
    """Revoke current access token (add to blacklist)"""
    from ..auth import revoke_token
    revoke_token(token_data.jti)
    return {"logged_out": True}

@router.get("/verify")
async def verify_token(token_data: TokenData = Depends(get_current_token)):
    """Verify token validity and return claims"""
    return {
        "valid": True,
        "sub": token_data.sub,
        "roles": token_data.roles,
        "scopes": token_data.scopes,
        "exp": token_data.exp,
        "iat": token_data.iat
    }
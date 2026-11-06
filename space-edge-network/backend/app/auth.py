# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Authentication & Authorization for Space Edge Network
JWT-based auth with role-based access control (RBAC)
"""
import os
import secrets
import time
from datetime import datetime, timedelta, timezone
from typing import Optional, List, Dict, Any
from functools import wraps

from fastapi import HTTPException, Depends, Request, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials, APIKeyHeader
from pydantic import BaseModel, Field
from jose import jwt, JWTError
from passlib.context import CryptContext

# ─── Configuration ────────────────────────────────────────────────

SECRET_KEY = os.getenv("SEN_SECRET_KEY", secrets.token_urlsafe(32))
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("SEN_TOKEN_EXPIRE_MIN", "60"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("SEN_REFRESH_EXPIRE_DAYS", "30"))
API_KEY_HEADER_NAME = "X-API-Key"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer(auto_error=False)
api_key_header = APIKeyHeader(name=API_KEY_HEADER_NAME, auto_error=False)

# ─── Models ───────────────────────────────────────────────────────

class TokenData(BaseModel):
    sub: str  # subject (user/agent id)
    roles: List[str] = []
    scopes: List[str] = []
    exp: int
    iat: int
    jti: str  # JWT ID for revocation

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=64, pattern=r'^[a-zA-Z0-9_-]+$')
    password: str = Field(..., min_length=12, max_length=128)
    roles: List[str] = []
    scopes: List[str] = []

class UserInDB(BaseModel):
    username: str
    hashed_password: str
    roles: List[str] = []
    scopes: List[str] = []
    created_at: datetime
    last_login: Optional[datetime] = None
    is_active: bool = True

class APIKey(BaseModel):
    key_id: str
    key_hash: str  # bcrypt hash
    name: str
    roles: List[str] = []
    scopes: List[str] = []
    created_at: datetime
    last_used: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    is_active: bool = True

# ─── In-Memory Stores (Replace with Redis/DB in production) ───────

_users: Dict[str, UserInDB] = {}
_api_keys: Dict[str, APIKey] = {}
_revoked_tokens: set = set()  # JTI blacklist
_rate_limits: Dict[str, List[float]] = {}

# ─── Password Hashing ─────────────────────────────────────────────

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

# ─── Token Management ─────────────────────────────────────────────

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({
        "exp": int(expire.timestamp()),
        "iat": int(now.timestamp()),
        "jti": secrets.token_urlsafe(16)
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(sub: str) -> str:
    now = datetime.now(timezone.utc)
    expire = now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    return jwt.encode({
        "sub": sub,
        "type": "refresh",
        "exp": int(expire.timestamp()),
        "iat": int(now.timestamp()),
        "jti": secrets.token_urlsafe(16)
    }, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> TokenData:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        jti = payload.get("jti")
        if jti and jti in _revoked_tokens:
            raise HTTPException(status_code=401, detail="Token revoked")
        return TokenData(**payload)
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")

def revoke_token(jti: str) -> None:
    _revoked_tokens.add(jti)

# ─── User Management ──────────────────────────────────────────────

def create_user(user_data: UserCreate) -> UserInDB:
    if user_data.username in _users:
        raise HTTPException(status_code=400, detail="User already exists")
    
    user = UserInDB(
        username=user_data.username,
        hashed_password=hash_password(user_data.password),
        roles=user_data.roles,
        scopes=user_data.scopes,
        created_at=datetime.now(timezone.utc)
    )
    _users[user_data.username] = user
    return user

def get_user(username: str) -> Optional[UserInDB]:
    return _users.get(username)

def authenticate_user(username: str, password: str) -> Optional[UserInDB]:
    user = get_user(username)
    if not user or not user.is_active:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    user.last_login = datetime.now(timezone.utc)
    return user

# ─── API Key Management ───────────────────────────────────────────

def create_api_key(name: str, roles: List[str] = None, scopes: List[str] = None, 
                   expires_days: int = None) -> tuple[str, APIKey]:
    """Returns (plain_key, APIKey_object). Plain key only shown once!"""
    key_id = secrets.token_urlsafe(16)
    plain_key = f"sen_{key_id}.{secrets.token_urlsafe(32)}"
    key_hash = hash_password(plain_key)
    
    expires_at = None
    if expires_days:
        expires_at = datetime.now(timezone.utc) + timedelta(days=expires_days)
    
    api_key = APIKey(
        key_id=key_id,
        key_hash=key_hash,
        name=name,
        roles=roles or [],
        scopes=scopes or [],
        created_at=datetime.now(timezone.utc),
        expires_at=expires_at
    )
    _api_keys[key_id] = api_key
    return plain_key, api_key

def verify_api_key(plain_key: str) -> Optional[APIKey]:
    """Verify API key format: sen_{key_id}.{secret}"""
    if not plain_key.startswith("sen_"):
        return None
    try:
        key_id = plain_key.split(".")[0].replace("sen_", "")
        api_key = _api_keys.get(key_id)
        if not api_key or not api_key.is_active:
            return None
        if api_key.expires_at and datetime.now(timezone.utc) > api_key.expires_at:
            return None
        if not verify_password(plain_key, api_key.key_hash):
            return None
        api_key.last_used = datetime.now(timezone.utc)
        return api_key
    except Exception:
        return None

# ─── Role/Scopes Definitions ──────────────────────────────────────

ROLES = {
    "admin": ["read", "write", "delete", "control", "admin"],
    "operator": ["read", "write", "control"],
    "monitor": ["read"],
    "drone": ["read", "write", "control"],
    "satellite": ["read", "write"],
    "ground": ["read", "write"],
}

SCOPES = {
    "drones:read": ["monitor", "operator", "admin", "drone", "ground"],
    "drones:write": ["operator", "admin", "drone"],
    "drones:control": ["operator", "admin", "drone"],
    "satellites:read": ["monitor", "operator", "admin", "satellite", "ground"],
    "satellites:write": ["operator", "admin", "satellite"],
    "satellites:control": ["operator", "admin"],
    "missions:read": ["monitor", "operator", "admin", "drone", "ground"],
    "missions:write": ["operator", "admin", "drone"],
    "grid:read": ["monitor", "operator", "admin", "drone", "satellite", "ground"],
    "grid:write": ["operator", "admin"],
    "health:read": ["monitor", "operator", "admin", "drone", "satellite", "ground"],
    "health:write": ["operator", "admin", "drone", "satellite"],
    "neuromorphic:read": ["monitor", "operator", "admin"],
    "neuromorphic:write": ["operator", "admin"],
    "mining:read": ["monitor", "operator", "admin"],
    "mining:write": ["operator", "admin"],
    "security:read": ["monitor", "operator", "admin"],
    "security:write": ["admin"],
    "admin:*": ["admin"],
}

def has_scope(token_data: TokenData, required_scope: str) -> bool:
    # Direct scope match
    if required_scope in token_data.scopes:
        return True
    # Role-based scope
    for role in token_data.roles:
        if required_scope in SCOPES and role in SCOPES[required_scope]:
            return True
    # Wildcard admin
    if "admin:*" in token_data.scopes or "admin" in token_data.roles:
        return True
    return False

def require_scope(scope: str):
    def dependency(token_data: TokenData = Depends(get_current_token)):
        if not has_scope(token_data, scope):
            raise HTTPException(
                status_code=403, 
                detail=f"Insufficient permissions. Required scope: {scope}"
            )
        return token_data
    return dependency

# ─── Rate Limiting ────────────────────────────────────────────────

def check_rate_limit(key: str, max_requests: int = 60, window_seconds: int = 60) -> bool:
    now = time.time()
    if key not in _rate_limits:
        _rate_limits[key] = []
    # Clean old entries
    _rate_limits[key] = [t for t in _rate_limits[key] if now - t < window_seconds]
    if len(_rate_limits[key]) >= max_requests:
        return False
    _rate_limits[key].append(now)
    return True

def rate_limit_dependency(max_requests: int = 60, window_seconds: int = 60):
    def dependency(request: Request, token_data: TokenData = Depends(get_current_token)):
        key = f"rl:{token_data.sub}:{request.url.path}"
        if not check_rate_limit(key, max_requests, window_seconds):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        return token_data
    return dependency

# ─── FastAPI Dependencies ─────────────────────────────────────────

async def get_current_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security),
    api_key: Optional[str] = Security(api_key_header)
) -> TokenData:
    # Try Bearer token first
    if credentials:
        return decode_token(credentials.credentials)
    
    # Try API Key
    if api_key:
        key_data = verify_api_key(api_key)
        if not key_data:
            raise HTTPException(status_code=401, detail="Invalid API key")
        return TokenData(
            sub=f"apikey:{key_data.key_id}",
            roles=key_data.roles,
            scopes=key_data.scopes,
            exp=int((key_data.expires_at or datetime.max.replace(tzinfo=timezone.utc)).timestamp()),
            iat=int(key_data.created_at.timestamp()),
            jti=key_data.key_id
        )
    
    raise HTTPException(
        status_code=401,
        detail="Authentication required. Provide Bearer token or X-API-Key header.",
        headers={"WWW-Authenticate": "Bearer"}
    )

async def get_current_user(token_data: TokenData = Depends(get_current_token)) -> UserInDB:
    if token_data.sub.startswith("apikey:"):
        raise HTTPException(status_code=401, detail="User authentication required, not API key")
    user = get_user(token_data.sub)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# ─── Admin User Setup ─────────────────────────────────────────────

def ensure_admin_user() -> None:
    """Create default admin user from env vars if not exists"""
    admin_user = os.getenv("SEN_ADMIN_USER", "admin")
    admin_pass = os.getenv("SEN_ADMIN_PASS")
    if admin_pass and admin_user not in _users:
        create_user(UserCreate(
            username=admin_user,
            password=admin_pass,
            roles=["admin"],
            scopes=["admin:*"]
        ))
        print(f"[AUTH] Created admin user: {admin_user}")

# Initialize admin on import
ensure_admin_user()
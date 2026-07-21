from typing import Optional

from pydantic import BaseModel, EmailStr, ConfigDict


# ======================================================
# Authentication Schemas
# ======================================================

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


# ======================================================
# User Response
# ======================================================

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    bio: Optional[str] = None
    github_username: Optional[str] = None
    profile_image: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ======================================================
# Profile Update
# ======================================================

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    github_username: Optional[str] = None
    profile_image: Optional[str] = None


# ======================================================
# Profile Response
# ======================================================

class UserProfileResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    bio: Optional[str] = None
    github_username: Optional[str] = None
    profile_image: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ======================================================
# JWT Token
# ======================================================

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None

    # =====================================================
# Repository Schemas
# =====================================================

class RepositoryCreate(BaseModel):
    repo_name: str
    full_name: str
    description: str | None = None
    language: str | None = None
    default_branch: str | None = None
    stars: int = 0
    forks: int = 0
    repo_url: str


class RepositoryResponse(BaseModel):
    id: int
    repo_name: str
    full_name: str
    description: str | None = None
    language: str | None = None
    default_branch: str | None = None
    stars: int
    forks: int
    repo_url: str

    model_config = ConfigDict(from_attributes=True)

    # =====================================================
# Code Review Schemas
# =====================================================

class CodeReviewRequest(BaseModel):
    repository_id: int
    file_name: str
    code: str


from datetime import datetime

class CodeReviewResponse(BaseModel):
    id: int
    repository_id: int
    file_name: str
    review: str
    score: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

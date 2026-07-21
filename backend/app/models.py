from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


# =====================================================
# User Model
# =====================================================

class User(Base):
    __tablename__ = "users"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True)

    # Authentication
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)

    # User Profile
    full_name = Column(String(100), nullable=True)
    bio = Column(Text, nullable=True)
    github_username = Column(String(100), nullable=True)
    profile_image = Column(String(500), nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    # One User -> Many Repositories
    repositories = relationship(
        "Repository",
        back_populates="owner",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"


# =====================================================
# Repository Model
# =====================================================

class Repository(Base):
    __tablename__ = "repositories"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True)

    # Owner
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # GitHub Repository Details
    repo_name = Column(String(200), nullable=False)
    full_name = Column(String(250), nullable=False)
    description = Column(Text, nullable=True)

    language = Column(String(100), nullable=True)
    default_branch = Column(String(50), nullable=True)

    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)

    repo_url = Column(String(500), nullable=False)

    # Timestamps
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    # Many Repositories -> One User
    owner = relationship(
        "User",
        back_populates="repositories"
    )

    def __repr__(self):
        return f"<Repository(id={self.id}, repo='{self.repo_name}')>"
    
    # =====================================================
# Code Review Model
# =====================================================

class CodeReview(Base):
    __tablename__ = "code_reviews"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    repository_id = Column(
        Integer,
        ForeignKey("repositories.id"),
        nullable=False
    )

    file_name = Column(String(255), nullable=False)

    code = Column(Text, nullable=False)

    review = Column(Text, nullable=False)

    score = Column(Integer, default=0)

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    user = relationship("User")

    repository = relationship("Repository")
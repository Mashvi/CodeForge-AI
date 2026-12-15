
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from services.ai_service import (
    generate_code_review,
    extract_review_score
)

from app.database import get_db
from app.models import User, Repository, CodeReview
from app.schemas import (
    UserCreate,
    UserResponse,
    Token,
    UserProfileResponse,
    UserProfileUpdate,
    RepositoryResponse,
    CodeReviewRequest,
    CodeReviewResponse,
)
from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
)

from app.github_service import (
    fetch_user_repositories,
    get_repository_files,
    get_file_content,
)

router = APIRouter()


# =====================================================
# Register
# =====================================================

@router.post("/register", response_model=UserResponse)
def register(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        (User.email == user.email) |
        (User.username == user.username)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists"
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# =====================================================
# Login
# =====================================================

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == form_data.username
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not verify_password(
        form_data.password,
        user.password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        data={"sub": user.email}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# =====================================================
# Current Logged-in User
# =====================================================

@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user


# =====================================================
# Get Profile
# =====================================================

@router.get("/profile", response_model=UserProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


# =====================================================
# Update Profile
# =====================================================

@router.put("/profile", response_model=UserProfileResponse)
def update_profile(
    profile: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if profile.full_name is not None:
        current_user.full_name = profile.full_name

    if profile.bio is not None:
        current_user.bio = profile.bio

    if profile.github_username is not None:
        current_user.github_username = profile.github_username

    if profile.profile_image is not None:
        current_user.profile_image = profile.profile_image

    db.commit()
    db.refresh(current_user)

    return current_user


# =====================================================
# Fetch GitHub Repositories
# =====================================================

@router.post(
    "/github/fetch",
    response_model=list[RepositoryResponse]
)
def fetch_github_repositories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user.github_username:
        raise HTTPException(
            status_code=400,
            detail="GitHub username not found. Please update your profile first."
        )

    try:
        repositories = fetch_user_repositories(
            current_user.github_username
        )

    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

    if repositories is None:
        raise HTTPException(
            status_code=404,
            detail="GitHub user not found."
        )

    existing_repositories = db.query(Repository).filter(
        Repository.user_id == current_user.id
    ).all()

    repository_map = {
        repository.full_name.lower(): repository
        for repository in existing_repositories
    }

    saved_repositories = []

    for repo in repositories:
        full_name = repo["full_name"]

        existing_repository = repository_map.get(
            full_name.lower()
        )

        if existing_repository:
            existing_repository.repo_name = repo["name"]
            existing_repository.description = repo.get("description")
            existing_repository.language = repo.get("language")
            existing_repository.default_branch = repo.get("default_branch")
            existing_repository.stars = repo.get("stargazers_count", 0)
            existing_repository.forks = repo.get("forks_count", 0)
            existing_repository.repo_url = repo["html_url"]

            saved_repositories.append(existing_repository)

        else:
            repository = Repository(
                user_id=current_user.id,
                repo_name=repo["name"],
                full_name=full_name,
                description=repo.get("description"),
                language=repo.get("language"),
                default_branch=repo.get("default_branch"),
                stars=repo.get("stargazers_count", 0),
                forks=repo.get("forks_count", 0),
                repo_url=repo["html_url"],
            )

            db.add(repository)

            repository_map[full_name.lower()] = repository
            saved_repositories.append(repository)

    try:
        db.commit()

        for repository in saved_repositories:
            db.refresh(repository)

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to save GitHub repositories."
        ) from exc

    return saved_repositories


# =====================================================
# Get User Repositories
# =====================================================

@router.get(
    "/repositories",
    response_model=list[RepositoryResponse]
)
def get_repositories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repositories = db.query(Repository).filter(
        Repository.user_id == current_user.id
    ).all()

    return repositories


# =====================================================
# Generate Individual AI Code Review
# =====================================================

@router.post(
    "/review",
    response_model=CodeReviewResponse
)
def review_code(
    request: CodeReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repository = db.query(Repository).filter(
        Repository.id == request.repository_id,
        Repository.user_id == current_user.id
    ).first()

    if not repository:
        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        )

    try:
        ai_review = generate_code_review(request.code)

    except (RuntimeError, ValueError) as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

    review_score = extract_review_score(ai_review)

    review = CodeReview(
        user_id=current_user.id,
        repository_id=repository.id,
        file_name=request.file_name,
        code=request.code,
        review=ai_review,
        score=review_score
    )

    try:
        db.add(review)
        db.commit()
        db.refresh(review)

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to save code review."
        ) from exc

    return review


# =====================================================
# Get AI Review History
# =====================================================

@router.get(
    "/reviews",
    response_model=list[CodeReviewResponse]
)
def get_reviews(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    reviews = (
        db.query(CodeReview)
        .filter(CodeReview.user_id == current_user.id)
        .order_by(CodeReview.created_at.desc())
        .all()
    )

    return reviews


# =====================================================
# Analyze Entire GitHub Repository
# =====================================================


@router.post("/repositories/{repository_id}/analyze")
def analyze_repository(
    repository_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repository = db.query(Repository).filter(
        Repository.id == repository_id,
        Repository.user_id == current_user.id
    ).first()

    if not repository:
        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        )

    owner = repository.full_name.split("/")[0]
    repo = repository.repo_name

    # Step 1: Fetch Python files.

    try:
        files = get_repository_files(owner, repo)

    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

    if not files:
        raise HTTPException(
            status_code=404,
            detail="No eligible Python files found."
        )

    # Step 2: Analyze files individually.

    new_reviews = []
    failed_files = []

    for file in files:
        file_path = file.get("path", "Unknown file")

        try:
            code = get_file_content(file["download_url"])

            if not code or not code.strip():
                failed_files.append({
                    "file": file_path,
                    "reason": "File is empty or unavailable."
                })
                continue

            review_text = generate_code_review(code)
            review_score = extract_review_score(review_text)

            new_reviews.append(
                CodeReview(
                    user_id=current_user.id,
                    repository_id=repository.id,
                    file_name=file_path,
                    code=code,
                    review=review_text,
                    score=review_score
                )
            )

        except (RuntimeError, ValueError, KeyError) as exc:
            failed_files.append({
                "file": file_path,
                "reason": str(exc)
            })

        except Exception:
            failed_files.append({
                "file": file_path,
                "reason": "Unexpected error while analyzing this file."
            })

    # Step 3: Save all successful reviews.

    if new_reviews:
        try:
            db.add_all(new_reviews)
            db.commit()

        except Exception as exc:
            db.rollback()

            raise HTTPException(
                status_code=500,
                detail="Unable to save repository analysis."
            ) from exc

    # Step 4: Calculate average score.

    average_score = (
        round(
            sum(review.score for review in new_reviews)
            / len(new_reviews),
            2
        )
        if new_reviews else 0
    )

    # Step 5: Return analysis results.

    if not new_reviews:
        raise HTTPException(
            status_code=502,
            detail={
                "message": "No files could be analyzed.",
                "failed_files": failed_files
            }
        )

    return {
        "message": "Repository analysis completed.",
        "repository": repository.repo_name,
        "files_analyzed": len(new_reviews),
        "failed_files_count": len(failed_files),
        "failed_files": failed_files,
        "average_score": average_score
    }

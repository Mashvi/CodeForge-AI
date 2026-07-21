from fastapi import APIRouter, Depends, HTTPException, status
from services.ai_service import generate_code_review
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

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
    fetch_repository_contents,
    fetch_file_content,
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
        data={
            "sub": user.email
        }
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

    repositories = fetch_user_repositories(
        current_user.github_username
    )

    if repositories is None:
        raise HTTPException(
            status_code=404,
            detail="GitHub user not found."
        )

    # Delete old repositories
    db.query(Repository).filter(
        Repository.user_id == current_user.id
    ).delete()

    db.commit()

    saved_repositories = []

    for repo in repositories:

        repository = Repository(
            user_id=current_user.id,
            repo_name=repo["name"],
            full_name=repo["full_name"],
            description=repo.get("description"),
            language=repo.get("language"),
            default_branch=repo.get("default_branch"),
            stars=repo.get("stargazers_count", 0),
            forks=repo.get("forks_count", 0),
            repo_url=repo["html_url"],
        )

        db.add(repository)
        saved_repositories.append(repository)

    db.commit()

    for repository in saved_repositories:
        db.refresh(repository)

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


@router.post("/review",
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

    ai_review = generate_code_review(request.code)

    review = CodeReview(
        user_id=current_user.id,
        repository_id=repository.id,
        file_name=request.file_name,
        code=request.code,
        review=ai_review,
        score=9
    )

    db.add(review)
    db.commit()
    db.refresh(review)

    return review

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
    repo_name = repository.repo_name

    contents = fetch_repository_contents(owner, repo_name)

    if contents is None:
        raise HTTPException(
            status_code=404,
            detail="Unable to fetch repository contents."
        )

    supported_extensions = (
        ".py",
        ".js",
        ".ts",
        ".java",
        ".cpp",
        ".c",
        ".cs",
        ".go",
        ".php",
    )

    analyzed = 0

    for item in contents:

        if item["type"] != "file":
            continue

        if not item["name"].endswith(supported_extensions):
            continue

        code = fetch_file_content(item["download_url"])

        if not code:
            continue

        review_text = generate_code_review(code)

        review = CodeReview(
            user_id=current_user.id,
            repository_id=repository.id,
            file_name=item["name"],
            code=code,
            review=review_text,
            score=9
        )

        db.add(review)
        analyzed += 1

    db.commit()

    return {
        "message": "Repository analyzed successfully.",
        "repository": repository.repo_name,
        "files_analyzed": analyzed
    }
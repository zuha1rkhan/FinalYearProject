from fastapi import APIRouter, HTTPException, Depends, Response, status
from typing import Generator
from fastapi import Cookie, Depends
# Import Session from SQLAlchemy ORM to interact with the database.
from sqlalchemy.orm import Session

# Import our SessionLocal factory for creating new DB sessions.
from .database import SessionLocal

# Import the User model from our ORM models.
from .models import User

# Import Pydantic schemas for validating the login request and shaping the response.
from .schemas import UserLogin, UserOut

# Import bcrypt for password hashing/verification.
import bcrypt

# Create an API router. This allows you to group authentication-related routes.
router = APIRouter()

# -----------------------------------------------------------------------------
# Utility Function: Verify Password
# -----------------------------------------------------------------------------
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Check if the provided plain text password matches the hashed password.

    - The plain text password is encoded into bytes.
    - The stored hashed password is also encoded.
    - bcrypt.checkpw() returns True if they match, otherwise False.
    """
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

# -----------------------------------------------------------------------------
# Dependency: Get a Database Session
# -----------------------------------------------------------------------------
def get_db() -> Generator[Session, None, None]:
    """
    Provide a database session to route handlers.
    
    - Creates a new session from SessionLocal.
    - Yields the session for use.
    - Closes the session after the request is completed.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -----------------------------------------------------------------------------
# Route: User Login
# -----------------------------------------------------------------------------
@router.post("/login", response_model=UserOut)
def login(
    user_login: UserLogin,      # Request body validated against the UserLogin schema.
    response: Response,         # FastAPI Response object used to set cookies.
    db: Session = Depends(get_db)  # Inject a DB session using the get_db dependency.
):
    # Query the user by username.
    user = db.query(User).filter(User.username == user_login.username).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    # Verify the provided password against the stored password hash.
    if not verify_password(user_login.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    # Set a cookie in the response with the user_id.
    response.set_cookie(
        key="user_id", 
        value=str(user.id),
        httponly=True,     # Cookie cannot be accessed via JavaScript.
        secure=False,        
        samesite="lax",     # basic CSRF defense
        max_age=3600,       # Cookie expires in 3600 seconds (1 hour).
        path="/",
    )

    # Return the user information using the UserOut schema.
    return user

def get_current_user(
    user_id: str = Cookie(None),
    db: Session = Depends(get_db)
) -> User:
    if not user_id:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    user = db.query(User).get(int(user_id))
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid session")
    return user

def lecturer_required(
    current_user: User = Depends(get_current_user)
) -> User:
    if current_user.role != "lecturer":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Lecturer access only")
    return current_user
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User


def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Get the currently logged-in user from the session.
    """

    user_id = request.session.get("user_id")

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please log in to continue."
        )

    user = db.query(User).filter(
        User.id == user_id,
        User.is_active == True
    ).first()

    if not user:
        request.session.clear()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your session is invalid. Please log in again."
        )

    return user


def require_role(*allowed_roles):
    """
    Allow access only to users with specified roles.
    """

    def role_checker(
        current_user: User = Depends(get_current_user)
    ):

        if current_user.role not in allowed_roles:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this page."
            )

        return current_user

    return role_checker


# Role-specific dependencies

get_current_citizen = require_role("citizen")

get_current_officer = require_role("officer")

get_current_admin = require_role("admin")
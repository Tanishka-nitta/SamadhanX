from passlib.context import CryptContext


# Password hashing configuration

password_context = CryptContext(
    schemes=["pbkdf2_sha256"],
    deprecated="auto"
)


def hash_password(password: str) -> str:
    """
    Convert a plain password into a secure password hash.
    """

    return password_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """
    Verify the entered password against the stored hash.
    """

    return password_context.verify(
        plain_password,
        hashed_password
    )
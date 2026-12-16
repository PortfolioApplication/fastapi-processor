from portfolio_backend.core.config import settings
from portfolio_backend.core.security import hash_password
from portfolio_backend.db.db import session
from portfolio_backend.persistence.models import UserModel


def create_super_admin():
    db = session()

    try:
        existing_user = (
            db.query(UserModel)
            .filter(UserModel.email == settings.SUPER_ADMIN_EMAIL)
            .first()
        )

        if existing_user:
            print("Email already exists. Verify account ownership.")
            return

        admin = UserModel(
            email=settings.SUPER_ADMIN_EMAIL,
            firstName="Super",
            lastName="Admin",
            profession="Professional",
            password=hash_password(settings.SUPER_ADMIN_PASSWORD.get_secret_value()),
            emailverified=True,
            is_active=True,
        )

        db.add(admin)
        db.commit()

        print("Super admin created successfully")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_super_admin()

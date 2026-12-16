from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import UserModel
from portfolio_backend.persistence.schemas import userCreateSchema, userUpdateSchema


class UsersDao:
    # create constructor like express here we want to use init key word
    def __init__(self, db: Session):
        self.db = db

    # step1:
    def create_Users(self, user_data: userCreateSchema, hashed_password: str):

        # step2:
        new_user = UserModel(
            email=user_data.email,
            firstName=user_data.firstName,
            lastName=user_data.lastName,
            profession=user_data.profession,
            password=hashed_password,
        )
        try:
            self.db.add(new_user)
            self.db.commit()
            self.db.refresh(new_user)
        except Exception:
            self.db.rollback()
            raise
        return new_user

    def fetch_users_all(self, page: int = 1, limit: int = 10):
        page = max(page, 1)
        limit = min(max(limit, 1), 100)
        skip = (page - 1) * limit
        totalDoc = self.db.query(UserModel).count()
        # in mongodb we use model to fetch all data like we need use the table model to fetch all
        fetch_users = (
            self.db.query(UserModel)
            .order_by(UserModel.id.asc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return {
            "users": fetch_users,
            "total": totalDoc,
            "limit": limit,
            "page": page,
            "total_page": (totalDoc + limit - 1) // limit,
        }

    def fetch_user_by_id(self, userId: int):
        getById = self.db.query(UserModel).filter(UserModel.id == userId).first()
        return getById

    def fetch_user_by_id_for_update(self, userId: int):
        return (
            self.db.query(UserModel)
            .filter(UserModel.id == userId)
            .populate_existing()
            .with_for_update()
            .first()
        )

    def fetch_user_by_email(self, email: str):
        getByEmail = self.db.query(UserModel).filter(UserModel.email == email).first()
        return getByEmail

    def update_user(self, id: int, user_data: userUpdateSchema):
        updateUser = self.db.query(UserModel).filter(UserModel.id == id).first()

        if not updateUser:
            return None

        update_data = user_data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(updateUser, key, value)
        try:
            self.db.commit()
            self.db.refresh(updateUser)
        except Exception:
            self.db.rollback()
            raise
        return updateUser

    def mark_user_inactive(self, id: int):
        user = self.fetch_user_by_id_for_update(id)
        if user is None:
            return None
        user.is_active = False
        self.db.flush()
        return user

    def delete_user(self, id: int):
        deleteUser = self.db.query(UserModel).filter(UserModel.id == id).first()
        if not deleteUser:
            return None
        self.db.delete(deleteUser)
        self.db.flush()
        return deleteUser

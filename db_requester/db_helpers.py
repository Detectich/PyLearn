from sqlalchemy import select
from db_models.movies import MovieDBModel
from db_models.user import UserDBModel


class DBHelper:
    def __init__(self, session):
        self.session = session

    def get_user_by_id(self, user_id):
        return self.session.get(UserDBModel, str(user_id), populate_existing=True)

    def get_user_by_email(self, email):
        return self.session.scalar(
            select(UserDBModel)
            .where(UserDBModel.email == email)
            .execution_options(populate_existing=True)
        )

    def user_exists_by_email(self, email):
        return self.get_user_by_email(email) is not None

    def create_test_user(self, data):
        user = UserDBModel(**data)
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def delete_user(self, user):
        self.session.delete(user)
        self.session.commit()

    def get_movie_by_name(self, name):
        return self.session.scalar(
            select(MovieDBModel)
            .where(MovieDBModel.name == name)
            .execution_options(populate_existing=True)
        )

    def get_movie_by_id(self, movie_id):
        # A fresh SELECT prevents the identity map from hiding an API deletion.
        return self.session.scalar(
            select(MovieDBModel)
            .where(MovieDBModel.id == movie_id)
            .execution_options(populate_existing=True)
        )

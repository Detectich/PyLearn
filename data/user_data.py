from constants.roles import Roles
from models.base_models import TestUser
from utils.data_generator import DataGenerator


def registration_data() -> TestUser:
    password = DataGenerator.generate_random_password()
    return TestUser(
        email=DataGenerator.generate_random_email(),
        fullName=DataGenerator.generate_random_name(),
        password=password,
        passwordRepeat=password,
        roles=[Roles.USER],
    )


def creation_data() -> TestUser:
    return registration_data().model_copy(update={"verified": True, "banned": False})

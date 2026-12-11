from constants.roles import Roles
from utils.data_generator import DataGenerator


def registration_data():
    password = DataGenerator.generate_random_password()
    return {
        "email": DataGenerator.generate_random_email(),
        "fullName": DataGenerator.generate_random_name(),
        "password": password,
        "passwordRepeat": password,
        "roles": [Roles.USER.value],
    }


def creation_data():
    data = registration_data()
    # POST /user has a different DTO from POST /register.
    data.pop("passwordRepeat")
    data.pop("roles")
    return {**data, "verified": True, "banned": False}

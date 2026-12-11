from random import randint
from secrets import choice
from string import ascii_letters, digits
from uuid import uuid4


class DataGenerator:
    @staticmethod
    def generate_random_email():
        return f"qa-{uuid4().hex}@example.com"

    @staticmethod
    def generate_random_password():
        return "Aa1" + "".join(choice(ascii_letters + digits) for _ in range(13))

    @staticmethod
    def generate_random_name():
        return "Test " + "".join(choice(ascii_letters) for _ in range(10))

    @staticmethod
    def movie(genre_id):
        key = uuid4().hex
        return {
            "name": f"Exam {key}",
            "description": f"Test screening {key}",
            "imageUrl": f"https://example.org/posters/{key}.jpg",
            "price": randint(100, 999),
            "location": "MSK",
            "published": True,
            "genreId": genre_id,
        }

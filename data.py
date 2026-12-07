from random import randint
from uuid import uuid4


class DataGenerator:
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

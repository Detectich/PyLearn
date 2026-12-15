"""Фиксированные учебные данные; сеть для песочницы не нужна."""

from copy import deepcopy

MOVIES_PAGE = {
    "movies": [
        {
            "id": 110,
            "name": "Network soon.",
            "description": "Sandbox first movie",
            "genreId": 9,
            "imageUrl": "https://example.org/110.jpg",
            "price": 130,
            "rating": 0,
            "location": "SPB",
            "published": True,
            "createdAt": "2025-05-08T11:17:38.758Z",
            "genre": {"name": "Анимация"},
        },
        {
            "id": 589,
            "name": "Movie name",
            "description": "Sandbox second movie",
            "genreId": 4,
            "imageUrl": "https://example.org/589.jpg",
            "price": 100,
            "rating": 0,
            "location": "SPB",
            "published": True,
            "createdAt": "2025-05-20T20:59:56.997Z",
            "genre": {"name": "Криминал"},
        },
    ],
    "count": 2840,
    "page": 1,
    "pageSize": 2,
    "pageCount": 1420,
}
MOVIE_DETAILS = {
    **deepcopy(MOVIES_PAGE["movies"][0]),
    "reviews": [
        {
            "userId": "359e1a10-9220-47cd-a420-cdad5096c98c",
            "text": "Отличный фильм",
            "rating": 1,
            "createdAt": "2025-12-13T16:40:33.003Z",
            "user": {"fullName": "Melissa Ellis"},
        }
    ],
}
BROKEN_TYPES = deepcopy(MOVIES_PAGE)
BROKEN_TYPES["movies"][1].update(price="сто тридцать", rating=99)
MISSING_NESTED = deepcopy(MOVIES_PAGE)
del MISSING_NESTED["movies"][0]["genre"]
WITH_EXTRA_FIELDS = deepcopy(MOVIES_PAGE)
WITH_EXTRA_FIELDS["totalRevenue"] = 999999
WITH_EXTRA_FIELDS["movies"][0].update(ageRating="18+", isPromoted=True)
BROKEN_DEEP = deepcopy(MOVIE_DETAILS)
BROKEN_DEEP["reviews"][0].update(rating=10, user={"fullName": 12345})
MISSING_AUTHOR = deepcopy(MOVIE_DETAILS)
MISSING_AUTHOR["reviews"][0]["user"] = {}

from pydantic import BaseModel


class ProductCreate(BaseModel):
    title: str
    description: str
    category: str
    price: float
    difficulty: str
    duration: str | None = None
    thumbnail: str | None = None
    rating: float | None = 0.0
    instructor: str | None = None
    tags: str | None = None
    learning_outcomes: str | None = None
    is_published: bool = True


class ProductResponse(BaseModel):
    id: int
    title: str
    description: str
    category: str
    price: float
    difficulty: str
    duration: str | None = None
    thumbnail: str | None = None
    rating: float | None = 0.0
    instructor: str | None = None
    tags: str | None = None
    learning_outcomes: str | None = None

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """全APIで統一する共通レスポンス形式。"""

    success: bool
    data: T | None = None
    message: str = "Success"

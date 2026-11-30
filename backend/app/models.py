from typing import Literal, Optional
from pydantic import BaseModel, Field


class GroceryItem(BaseModel):
    name: str
    quantity: float = 1
    unit: str = "pcs"
    brand: Optional[str] = None
    notes: Optional[str] = None


class ConversationRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    transcript: str = Field(min_length=1, max_length=1000)
    language: str = "auto"


class ListUpdateRequest(BaseModel):
    operation: Literal["add", "remove", "update"]
    item: GroceryItem


class ConfirmRequest(BaseModel):
    session_id: str
    retailer: Optional[Literal["zepto", "instamart"]] = None
    approved: bool


class SearchResponse(BaseModel):
    query: str

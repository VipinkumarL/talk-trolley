from fastapi import APIRouter
from ..models import ListUpdateRequest
from ..services.list_manager import get_list, update_item

router = APIRouter(prefix="/api", tags=["list"])


@router.get("/list/{session_id}")
def read_list(session_id: str):
    return get_list(session_id)


@router.post("/list/{session_id}/items")
def edit_list(session_id: str, request: ListUpdateRequest):
    item = request.item.model_dump()
    return update_item(session_id, request.operation, item)

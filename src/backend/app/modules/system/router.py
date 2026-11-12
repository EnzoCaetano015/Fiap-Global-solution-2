from fastapi import APIRouter
from .schemas import Health

router = APIRouter(tags=['Sistema'])

@router.get('/health', response_model=Health)
def health():
    return Health()

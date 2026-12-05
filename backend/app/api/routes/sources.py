from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.source_service import list_sources_and_coverage

router = APIRouter(prefix="/sources", tags=["Data Sources & Coverage"])


@router.get("")
def get_sources_and_coverage(db: Session = Depends(get_db)):
    return list_sources_and_coverage(db)

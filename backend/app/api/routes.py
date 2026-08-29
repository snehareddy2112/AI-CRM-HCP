from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.schemas.interaction import (
    InteractionCreate,
    InteractionUpdate,
    InteractionResponse,
)
from app.services.interaction_service import (
    create_interaction,
    get_all_interactions,
    get_interaction,
    get_latest_interaction,
    search_interactions_db,
    update_interaction,
    delete_interaction,
)

router = APIRouter(prefix="/interactions", tags=["Interactions"])


@router.post("/", response_model=InteractionResponse, status_code=status.HTTP_201_CREATED)
def create(data: InteractionCreate, db: Session = Depends(get_db)):
    return create_interaction(db, data)


@router.get("/", response_model=list[InteractionResponse])
def get_all(
    search: Optional[str] = Query(None, description="Search keyword in HCP name, summary, products, etc."),
    hcp_name: Optional[str] = Query(None, description="Filter by HCP name"),
    db: Session = Depends(get_db),
):
    if search or hcp_name:
        return search_interactions_db(db, query=search, hcp_name=hcp_name)
    return get_all_interactions(db)


@router.get("/latest", response_model=Optional[InteractionResponse])
def latest(db: Session = Depends(get_db)):
    interaction = get_latest_interaction(db)
    if interaction is None:
        return None
    return interaction


@router.get("/{interaction_id}", response_model=InteractionResponse)
def get_one(interaction_id: int, db: Session = Depends(get_db)):
    interaction = get_interaction(db, interaction_id)
    if interaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction with ID {interaction_id} not found",
        )
    return interaction


@router.put("/{interaction_id}", response_model=InteractionResponse)
def update_one(
    interaction_id: int,
    data: InteractionUpdate,
    db: Session = Depends(get_db),
):
    updates = data.model_dump(exclude_unset=True)
    interaction = update_interaction(db, interaction_id, updates)
    if interaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction with ID {interaction_id} not found",
        )
    return interaction


@router.delete("/{interaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_one(interaction_id: int, db: Session = Depends(get_db)):
    success = delete_interaction(db, interaction_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction with ID {interaction_id} not found",
        )
    return None
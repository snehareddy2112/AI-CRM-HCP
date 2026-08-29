from datetime import date, datetime
from typing import Optional, Union
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.interaction import Interaction
from app.schemas.interaction import InteractionCreate, InteractionUpdate


def parse_date_val(val: Union[str, date, None]) -> Optional[date]:
    if val is None or val == "":
        return None
    if isinstance(val, date):
        return val
    if isinstance(val, str):
        val_str = val.strip().lower()
        if val_str in ("today", "now"):
            return date.today()
        # Try standard ISO formats
        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d"):
            try:
                return datetime.strptime(val.strip(), fmt).date()
            except ValueError:
                continue
    return None


def create_interaction(db: Session, interaction: InteractionCreate) -> Interaction:
    data = interaction.model_dump()
    if "interaction_date" in data:
        data["interaction_date"] = parse_date_val(data["interaction_date"])
    if "follow_up_date" in data:
        data["follow_up_date"] = parse_date_val(data["follow_up_date"])
    
    db_interaction = Interaction(**data)
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)
    return db_interaction


def get_all_interactions(db: Session, limit: int = 50) -> list[Interaction]:
    return (
        db.query(Interaction)
        .order_by(Interaction.id.desc())
        .limit(limit)
        .all()
    )


def search_interactions_db(
    db: Session,
    query: Optional[str] = None,
    hcp_name: Optional[str] = None,
    limit: int = 20,
) -> list[Interaction]:
    q = db.query(Interaction)
    
    if hcp_name and hcp_name.strip():
        q = q.filter(Interaction.hcp_name.ilike(f"%{hcp_name.strip()}%"))
    
    if query and query.strip():
        search_pattern = f"%{query.strip()}%"
        q = q.filter(
            or_(
                Interaction.hcp_name.ilike(search_pattern),
                Interaction.summary.ilike(search_pattern),
                Interaction.products_discussed.ilike(search_pattern),
                Interaction.interaction_type.ilike(search_pattern),
                Interaction.next_action.ilike(search_pattern),
            )
        )
    
    return q.order_by(Interaction.id.desc()).limit(limit).all()


def get_interaction_by_id(db: Session, interaction_id: int) -> Optional[Interaction]:
    return (
        db.query(Interaction)
        .filter(Interaction.id == interaction_id)
        .first()
    )


def get_interaction(db: Session, interaction_id: int) -> Optional[Interaction]:
    return get_interaction_by_id(db, interaction_id)


def get_latest_interaction(db: Session) -> Optional[Interaction]:
    return (
        db.query(Interaction)
        .order_by(Interaction.id.desc())
        .first()
    )


def get_latest_interaction_for_hcp(db: Session, hcp_name: str) -> Optional[Interaction]:
    return (
        db.query(Interaction)
        .filter(Interaction.hcp_name.ilike(f"%{hcp_name.strip()}%"))
        .order_by(Interaction.id.desc())
        .first()
    )


def update_interaction(
    db: Session,
    interaction_id: int,
    updates: dict,
) -> Optional[Interaction]:
    interaction = get_interaction_by_id(db, interaction_id)
    if interaction is None:
        return None

    for key, value in updates.items():
        if value is not None and hasattr(interaction, key):
            if key in ("interaction_date", "follow_up_date"):
                parsed_val = parse_date_val(value)
                setattr(interaction, key, parsed_val)
            else:
                setattr(interaction, key, value)

    db.commit()
    db.refresh(interaction)
    return interaction


def delete_interaction(db: Session, interaction_id: int) -> bool:
    interaction = get_interaction_by_id(db, interaction_id)
    if interaction is None:
        return False
    db.delete(interaction)
    db.commit()
    return True
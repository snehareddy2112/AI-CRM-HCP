from sqlalchemy import Column, Integer, String, Text, Date, DateTime
from sqlalchemy.sql import func

from app.database.db import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)

    hcp_name = Column(String(255), nullable=False)

    interaction_date = Column(Date, nullable=True)

    interaction_type = Column(String(100), nullable=True)

    summary = Column(Text, nullable=True)

    sentiment = Column(String(50), nullable=True)

    products_discussed = Column(Text, nullable=True)

    materials_shared = Column(Text, nullable=True)

    follow_up_date = Column(Date, nullable=True)

    next_action = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
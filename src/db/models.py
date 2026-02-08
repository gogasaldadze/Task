from datetime import datetime

from sqlalchemy import Column, Integer
from sqlalchemy.dialects.postgresql import TIMESTAMP
from sqlmodel import Field, SQLModel


class Widget(SQLModel, table=True):
    __tablename__ = "widgets"

    id: int = Field(
        sa_column=Column(Integer, nullable=False, primary_key=True, autoincrement=True)
    )

    name: str = Field(index=True, max_length=255)
    complexity_score: int = Field(index=True, ge=0)

    status: str = Field(default="pending", index=True, max_length=20)

    created_at: datetime = Field(
        sa_column=Column(TIMESTAMP(timezone=False), default=datetime.utcnow)
    )
    updated_at: datetime = Field(
        sa_column=Column(TIMESTAMP(timezone=False), default=datetime.utcnow)
    )

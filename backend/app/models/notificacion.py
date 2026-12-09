from datetime import datetime, timezone

from sqlalchemy import Column, DateTime
from sqlmodel import SQLModel, Field


class Notificacion(SQLModel, table=True):
    __tablename__ = "notificaciones"

    id: int | None = Field(
        default=None,
        primary_key=True
    )

    usuario_id: int = Field(
        foreign_key="usuarios.id",
        index=True
    )

    tipo: str
    asunto: str
    mensaje: str
    referencia: str

    fecha: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(
            DateTime(timezone=True),
            nullable=False
        )
    )

    leida: bool = Field(default=False)
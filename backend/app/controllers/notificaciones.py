from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database import get_session
from app.auth_dependencies import obtener_usuario_actual
from app.models.usuario import Usuario
from app.models.notificacion import Notificacion
from app.services.panel_notificaciones import (
    consultar_notificaciones,
    marcar_notificacion_leida,
    marcar_todas_leidas,
)


router = APIRouter(
    prefix="/notificaciones",
    tags=["Notificaciones"]
)


# Consultar las notificaciones del usuario autenticado.
@router.get("/", response_model=list[Notificacion])
def obtener_notificaciones(
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual)
):
    return consultar_notificaciones(session, usuario.id)


# Marcar todas las notificaciones como leídas.
@router.patch("/leer-todas")
def leer_todas(
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual)
):
    return marcar_todas_leidas(session, usuario.id)


# Marcar una notificación individual como leída.
@router.patch("/{notificacion_id}/leer", response_model=Notificacion)
def leer_notificacion(
    notificacion_id: int,
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual)
):
    return marcar_notificacion_leida(
        session,
        notificacion_id,
        usuario.id
    )
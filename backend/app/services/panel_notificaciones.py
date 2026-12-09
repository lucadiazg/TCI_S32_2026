from fastapi import HTTPException
from sqlmodel import Session

from app.models.notificacion import Notificacion
from app.repositories.notificaciones import (
    listar_notificaciones,
    obtener_notificacion,
)


# Consultar las notificaciones del usuario autenticado.
def consultar_notificaciones(
    session: Session,
    usuario_id: int
) -> list[Notificacion]:

    return listar_notificaciones(session, usuario_id)


# Marcar una notificación como leída.
def marcar_notificacion_leida(
    session: Session,
    notificacion_id: int,
    usuario_id: int
) -> Notificacion:

    notificacion = obtener_notificacion(
        session,
        notificacion_id,
        usuario_id
    )

    if notificacion is None:
        raise HTTPException(
            status_code=404,
            detail="Notificación no encontrada"
        )

    notificacion.leida = True

    session.add(notificacion)
    session.commit()
    session.refresh(notificacion)

    return notificacion


# Marcar todas las notificaciones del usuario como leídas.
def marcar_todas_leidas(
    session: Session,
    usuario_id: int
) -> dict:

    notificaciones = listar_notificaciones(
        session,
        usuario_id
    )

    cantidad = 0

    for notificacion in notificaciones:
        if not notificacion.leida:
            notificacion.leida = True
            session.add(notificacion)
            cantidad += 1

    session.commit()

    return {"cantidad": cantidad}
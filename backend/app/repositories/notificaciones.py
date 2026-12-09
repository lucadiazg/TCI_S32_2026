from sqlmodel import Session, select

from app.models.notificacion import Notificacion


# Registrar una notificación para un usuario.
def guardar_notificacion(
    session: Session,
    *,
    usuario_id: int,
    tipo: str,
    asunto: str,
    mensaje: str,
    referencia: str
) -> Notificacion:

    notificacion = Notificacion(
        usuario_id=usuario_id,
        tipo=tipo,
        asunto=asunto,
        mensaje=mensaje,
        referencia=referencia
    )

    session.add(notificacion)

    return notificacion


# Consultar las notificaciones del usuario.
def listar_notificaciones(
    session: Session,
    usuario_id: int
) -> list[Notificacion]:

    consulta = (
        select(Notificacion)
        .where(Notificacion.usuario_id == usuario_id)
        .order_by(
            Notificacion.fecha.desc(),
            Notificacion.id.desc()
        )
    )

    return list(session.exec(consulta).all())


# Buscar una notificación perteneciente al usuario.
def obtener_notificacion(
    session: Session,
    notificacion_id: int,
    usuario_id: int
) -> Notificacion | None:

    consulta = select(Notificacion).where(
        Notificacion.id == notificacion_id,
        Notificacion.usuario_id == usuario_id
    )

    return session.exec(consulta).first()
from sqlmodel import Session

from app.repositories.notificaciones import guardar_notificacion


# Guardar las notificaciones destinadas a los usuarios.
def persistir_notificaciones(
    session: Session,
    notificaciones: list[dict]
) -> None:

    if not notificaciones:
        return

    try:
        for notificacion in notificaciones:
            guardar_notificacion(
                session,
                usuario_id=notificacion["usuario_id"],
                tipo=notificacion["tipo"],
                asunto=notificacion["asunto"],
                mensaje=notificacion["mensaje"],
                referencia=notificacion["referencia"]
            )

        session.commit()

    except Exception:
        session.rollback()
        raise
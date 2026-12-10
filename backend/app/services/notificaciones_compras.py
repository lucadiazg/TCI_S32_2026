
import logging

from sqlmodel import Session, select

from app.models.usuario import Usuario, RolUsuario
from app.models.compras import PedidoCompra, SolicitudCompra
from app.services.notificaciones import obtener_notificador
from app.services.persistencia_notificaciones import persistir_notificaciones


logger = logging.getLogger(__name__)


def preparar_notificaciones_compra(
    session: Session,
    pedido: PedidoCompra
) -> list[dict]:
    """
    Prepara notificaciones simuladas para los usuarios
    activos de Encargado y Gerencia.

    No envía correos reales.
    """

    destinatarios = session.exec(
        select(Usuario).where(
            Usuario.activo == True,
            Usuario.rol.in_([
                RolUsuario.ENCARGADO,
                RolUsuario.GERENCIA
            ])
        )
    ).all()

    notificaciones = []
    notificaciones_panel = []

    for usuario in destinatarios:
        notificacion = {
            "destinatario": usuario.email,
            "nombre": usuario.nombre,
            "asunto": f"Pedido de compra {pedido.urgencia}.",
            "mensaje": (
                f"Se generó el pedido {pedido.codigo}. "
                f"Requiere atención {pedido.urgencia}."
            ),
            "estado": "simulada"
        }

        notificaciones.append(notificacion)

        logger.warning(
            "NOTIFICACION COMPRA | Pedido=%s | Urgencia=%s | Destinatario=%s",
            pedido.codigo,
            pedido.urgencia,
            usuario.email,
        )

        # Preparar la notificación para el panel del usuario.
        notificaciones_panel.append({
            "usuario_id": usuario.id,
            "tipo": f"compra_{pedido.urgencia.lower()}",
            "asunto": notificaciones[-1]["asunto"],
            "mensaje": notificaciones[-1]["mensaje"],
            "referencia": pedido.codigo
        })

    # Guardar las notificaciones en PostgreSQL.
    persistir_notificaciones(session, notificaciones_panel)

    return notificaciones


def notificar_solicitud_compra(
    session: Session,
    solicitud: SolicitudCompra
) -> list[dict]:
    """
    Emite el evento RN-09 de una solicitud de compra
    confirmada y registra las notificaciones en el panel.
    """

    destinatarios = session.exec(
        select(Usuario).where(
            Usuario.activo == True,
            Usuario.rol.in_([
                RolUsuario.ENCARGADO,
                RolUsuario.GERENCIA
            ])
        )
    ).all()

    notificador = obtener_notificador()
    notificaciones = []
    notificaciones_panel = []

    referencia = f"SOL-{solicitud.id}"

    mensaje = (
        f"Se registró la solicitud de compra {referencia}. "
        f"Repuesto: {solicitud.codigo_repuesto}. "
        f"Cantidad: {solicitud.cantidad_solicitada}. "
        f"Motivo: {solicitud.motivo}. "
        f"Usuario solicitante: {solicitud.usuario_solicitante_id}."
    )

    for usuario in destinatarios:

        notificacion = notificador.enviar(
            tipo="solicitud_compra_creada",
            destinatario=usuario.email,
            asunto="Nueva solicitud de compra",
            mensaje=mensaje,
            referencia=referencia
        )

        notificaciones.append(notificacion)

        # Preparar la notificación para el panel del usuario.
        notificaciones_panel.append({
            **notificacion,
            "usuario_id": usuario.id
        })

    # Guardar las notificaciones en PostgreSQL.
    persistir_notificaciones(session, notificaciones_panel)

    return notificaciones

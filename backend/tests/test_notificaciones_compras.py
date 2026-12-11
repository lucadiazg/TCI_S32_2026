
import logging
from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from sqlmodel import select

from app.controllers import compras
from app.models.compras import SolicitudCompra
from app.models.notificacion import Notificacion
from app.models.usuario import Usuario, RolUsuario
from app.services.notificaciones_compras import notificar_solicitud_compra


@pytest.fixture
def usuarios_compra(session, datos_prueba):
    datos_prueba(session, fisico=10)
    usuarios = {}

    for nombre, rol, activo in [
        ('encargado', RolUsuario.ENCARGADO, True),
        ('gerencia', RolUsuario.GERENCIA, True),
        ('mantenimiento', RolUsuario.MANTENIMIENTO, True),
        ('operario', RolUsuario.OPERARIO, True),
        ('encargado_inactivo', RolUsuario.ENCARGADO, False),
        ('gerencia_inactiva', RolUsuario.GERENCIA, False),
    ]:
        usuarios[nombre] = Usuario(
            nombre=nombre,
            email=f'{nombre}@example.com',
            password_hash='hash_de_prueba',
            rol=rol,
            activo=activo,
        )
        session.add(usuarios[nombre])

    session.commit()

    return usuarios


def crear_solicitud(session, usuarios):
    return compras.registrar_solicitud_compra(
        compras.SolicitudCompraRequest(
            codigoRepuesto='REP-1',
            cantidadSolicitada=3,
            motivo='Compra por previsión',
        ),
        usuario=usuarios['encargado'],
        session=session,
    )


# TEST 01 - Generación y persistencia del evento RN-09

def test_rn09_evento_al_crear_solicitud(
    session, usuarios_compra, caplog
):
    with caplog.at_level(logging.WARNING):
        resultado = crear_solicitud(session, usuarios_compra)

    referencia = f"SOL-{resultado['id']}"

    # Verificar la generación de eventos RN-09.
    eventos = [
        r.getMessage()
        for r in caplog.records
        if 'NOTIFICACION RN-09' in r.getMessage()
        and 'solicitud_compra_creada' in r.getMessage()
    ]

    assert len(eventos) == 2
    assert all(referencia in evento for evento in eventos)

    # Verificar la persistencia de la solicitud.
    assert resultado['estado'] == 'pendiente'

    assert session.get(
        SolicitudCompra, resultado['id']
    ) is not None

    # Verificar la persistencia de las notificaciones.
    notificaciones = session.exec(
        select(Notificacion).where(
            Notificacion.referencia == referencia,
            Notificacion.tipo == 'solicitud_compra_creada'
        )
    ).all()

    assert len(notificaciones) == 2

    # Verificar los destinatarios almacenados.
    assert {n.usuario_id for n in notificaciones} == {
        usuarios_compra['encargado'].id,
        usuarios_compra['gerencia'].id
    }

    # Verificar el contenido de las notificaciones.
    for notificacion in notificaciones:
        assert notificacion.asunto == 'Nueva solicitud de compra'
        assert 'REP-1' in notificacion.mensaje
        assert 'Cantidad: 3.' in notificacion.mensaje
        assert 'Compra por previsión' in notificacion.mensaje
        assert (
            f"Usuario solicitante: {resultado['usuarioSolicitanteId']}."
            in notificacion.mensaje
        )
        assert notificacion.leida is False
        assert notificacion.fecha is not None


# TEST 02 - Destinatarios de la solicitud

def test_rn09_destinatarios_solicitud(
    session, usuarios_compra
):
    resultado = crear_solicitud(session, usuarios_compra)

    solicitud = session.get(
        SolicitudCompra, resultado['id']
    )

    eventos = notificar_solicitud_compra(
        session, solicitud
    )

    assert len(eventos) == 2

    assert {e['destinatario'] for e in eventos} == {
        'encargado@example.com',
        'gerencia@example.com',
    }

    assert all(
        e['estado'] == 'simulada'
        for e in eventos
    )


# TEST 03 - Contenido de la notificación

def test_rn09_contenido_solicitud(
    session, usuarios_compra
):
    resultado = crear_solicitud(session, usuarios_compra)

    solicitud = session.get(
        SolicitudCompra, resultado['id']
    )

    eventos = notificar_solicitud_compra(
        session, solicitud
    )

    assert eventos

    for evento in eventos:
        assert evento['tipo'] == 'solicitud_compra_creada'
        assert evento['referencia'] == f"SOL-{resultado['id']}"
        assert evento['asunto'] == 'Nueva solicitud de compra'
        assert 'REP-1' in evento['mensaje']
        assert 'Cantidad: 3' in evento['mensaje']
        assert 'Compra por previsión' in evento['mensaje']
        assert (
            f"Usuario solicitante: {resultado['usuarioSolicitanteId']}"
            in evento['mensaje']
        )


# TEST 04 - Una solicitud inválida no genera notificaciones

def test_rn09_solicitud_invalida_no_notifica(
    session, usuarios_compra, monkeypatch
):
    notificador = Mock()

    monkeypatch.setattr(
        compras,
        'notificar_solicitud_compra',
        notificador
    )

    anteriores = len(
        session.exec(select(SolicitudCompra)).all()
    )

    with pytest.raises(HTTPException) as error:
        compras.registrar_solicitud_compra(
            compras.SolicitudCompraRequest(
                codigoRepuesto='REP-1',
                cantidadSolicitada=3,
                motivo='   ',
            ),
            usuario=usuarios_compra['encargado'],
            session=session,
        )

    assert error.value.status_code == 400

    notificador.assert_not_called()

    assert len(
        session.exec(select(SolicitudCompra)).all()
    ) == anteriores


# TEST 05 - Un fallo de notificación no revierte la solicitud

def test_rn09_fallo_notificacion_no_revierte_solicitud(
    session, usuarios_compra, monkeypatch
):
    notificador = Mock(
        side_effect=RuntimeError(
            'Error simulado de notificación'
        )
    )

    monkeypatch.setattr(
        compras,
        'notificar_solicitud_compra',
        notificador
    )

    resultado = crear_solicitud(session, usuarios_compra)

    notificador.assert_called_once()

    session.expire_all()

    solicitud = session.get(
        SolicitudCompra, resultado['id']
    )

    assert solicitud is not None
    assert solicitud.estado == 'pendiente'
    assert solicitud.cantidad_solicitada == 3

    assert solicitud.usuario_solicitante_id == (
        usuarios_compra['encargado'].id
    )


# TEST 06 - Compatibilidad con la generación de pedidos

def test_rn09_generacion_pedido_conserva_notificaciones(
    session, usuarios_compra
):
    solicitud = crear_solicitud(session, usuarios_compra)

    resultado = compras.generar_pedido_compra(
        compras.GenerarPedidoCompraRequest(
            solicitudesIds=[solicitud['id']],
            urgencia='urgente',
        ),
        session=session,
        usuario=usuarios_compra['encargado'],
    )

    assert resultado['estadoNotificacion'] == 'simulada'

    assert len(resultado['notificaciones']) == 2

    assert {
        n['destinatario']
        for n in resultado['notificaciones']
    } == {
        'encargado@example.com',
        'gerencia@example.com',
    }

    assert all(
        n['estado'] == 'simulada'
        for n in resultado['notificaciones']
    )

    assert session.get(
        SolicitudCompra, solicitud['id']
    ).estado == 'procesada'

from uuid import uuid4
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlmodel import select

from main import app
from app.database import get_session
from app.auth_dependencies import obtener_usuario_actual
from app.models.usuario import Usuario, RolUsuario
from app.models.stock import Repuesto
from app.models.compras import PedidoCompra, PedidoItem, SolicitudCompra
from app.controllers import compras
from app.services.notificaciones_compras import preparar_notificaciones_compra


# Crea un usuario para las pruebas.
def crear_usuario(session, rol, activo=True):
    usuario = Usuario(
        nombre=f"Usuario {rol.value}",
        email=f"{uuid4().hex}@test.com",
        password_hash="prueba",
        rol=rol,
        activo=activo,
    )

    session.add(usuario)
    session.commit()
    session.refresh(usuario)

    return usuario


# Crea un repuesto con stock suficiente.
def crear_repuesto(session):
    repuesto = Repuesto(
        codigo=f"REP-{uuid4().hex[:8]}",
        nombre="Repuesto de prueba",
        stock_fisico=100,
        stock_reservado=0,
        umbral_minimo=10,
    )

    session.add(repuesto)
    session.commit()
    session.refresh(repuesto)

    return repuesto


# Configura el cliente HTTP con la sesión y el usuario de prueba.
@pytest.fixture
def cliente_compras(session):
    overrides_originales = app.dependency_overrides.copy()

    app.dependency_overrides[get_session] = lambda: session

    def autenticar(usuario):
        app.dependency_overrides[obtener_usuario_actual] = (
            lambda: usuario
        )

    try:
        with TestClient(app) as client:
            yield client, autenticar
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(overrides_originales)


# Registra una solicitud de compra por previsión.
def solicitar_compra(client, repuesto):
    return client.post(
        "/compras/solicitudes",
        json={
            "codigoRepuesto": repuesto.codigo,
            "cantidadSolicitada": 20,
            "motivo": "Compra por previsión",
        },
    )


# Genera un pedido con la urgencia indicada.
def generar_pedido(client, solicitudes, urgencia):
    return client.post(
        "/compras/pedidos",
        json={
            "solicitudesIds": solicitudes,
            "urgencia": urgencia,
        },
    )


# Verifica las notificaciones de pedidos normales y urgentes.
@pytest.mark.parametrize("urgencia", ["normal", "urgente"])
def test_notificaciones_compra(session, caplog, urgencia):
    encargado = crear_usuario(session, RolUsuario.ENCARGADO)
    gerencia = crear_usuario(session, RolUsuario.GERENCIA)
    operario = crear_usuario(session, RolUsuario.OPERARIO)
    mantenimiento = crear_usuario(session, RolUsuario.MANTENIMIENTO)

    inactivo = crear_usuario(
        session, RolUsuario.ENCARGADO, activo=False
    )

    gerencia_inactiva = crear_usuario(
        session, RolUsuario.GERENCIA, activo=False
    )

    pedido = PedidoCompra(
        codigo=f"PC-{uuid4().hex}",
        urgencia=urgencia,
    )

    session.add(pedido)
    session.commit()

    with caplog.at_level("WARNING"):
        notificaciones = preparar_notificaciones_compra(
            session, pedido
        )

    destinatarios = {
        n["destinatario"] for n in notificaciones
    }

    # Verifica los destinatarios autorizados.
    assert encargado.email in destinatarios
    assert gerencia.email in destinatarios

    assert operario.email not in destinatarios
    assert mantenimiento.email not in destinatarios
    assert inactivo.email not in destinatarios
    assert gerencia_inactiva.email not in destinatarios

    usuarios_autorizados = session.exec(
        select(Usuario).where(
            Usuario.activo == True,
            Usuario.rol.in_([
                RolUsuario.ENCARGADO,
                RolUsuario.GERENCIA,
            ]),
        )
    ).all()

    assert destinatarios == {
        usuario.email for usuario in usuarios_autorizados
    }

    assert len(notificaciones) == len(destinatarios)

    # Verifica el contenido de las notificaciones.
    for notificacion in notificaciones:
        assert urgencia in notificacion["asunto"]
        assert urgencia in notificacion["mensaje"]
        assert pedido.codigo in notificacion["mensaje"]
        assert notificacion["estado"] == "simulada"

    # Comprueba la emisión simulada de cada notificación.
    registros = [
        registro.getMessage()
        for registro in caplog.records
        if "NOTIFICACION COMPRA" in registro.getMessage()
        and pedido.codigo in registro.getMessage()
    ]

    assert len(registros) == len(notificaciones)

    for destinatario in destinatarios:
        assert any(
            f"Destinatario={destinatario}" in registro
            and f"Urgencia={urgencia}" in registro
            for registro in registros
        )

    session.expire_all()

    pedido_guardado = session.get(PedidoCompra, pedido.id)

    assert pedido_guardado is not None
    assert pedido_guardado.urgencia == urgencia


# Verifica la compra por previsión sin faltante de stock.
@pytest.mark.parametrize("urgencia", ["normal", "urgente"])
def test_compra_prevision(
    session, cliente_compras, caplog, urgencia
):
    client, autenticar = cliente_compras

    encargado = crear_usuario(session, RolUsuario.ENCARGADO)
    repuesto = crear_repuesto(session)

    autenticar(encargado)

    pedidos_antes = len(
        session.exec(select(PedidoCompra)).all()
    )

    respuesta = solicitar_compra(client, repuesto)

    assert respuesta.status_code in (200, 201), respuesta.text

    solicitud_id = respuesta.json()["id"]
    solicitud = session.get(SolicitudCompra, solicitud_id)

    assert solicitud is not None
    assert solicitud.estado == "pendiente"
    assert solicitud.pedido_id is None
    assert solicitud.usuario_solicitante_id == encargado.id
    assert solicitud.cantidad_solicitada == 20
    assert solicitud.motivo == "Compra por previsión"

    # La solicitud no genera automáticamente un pedido.
    assert len(
        session.exec(select(PedidoCompra)).all()
    ) == pedidos_antes

    # Comprueba que la solicitud aparezca en la lista de compras.
    respuesta_lista = client.get("/compras/lista")

    assert respuesta_lista.status_code == 200

    repuesto_lista = next(
        r for r in respuesta_lista.json()["repuestos"]
        if r["codigo"] == repuesto.codigo
    )

    assert repuesto_lista["bajoUmbral"] is False
    assert repuesto_lista["stockDisponible"] == 100

    assert any(
        s["id"] == solicitud_id
        for s in repuesto_lista["solicitudesPendientes"]
    )

    # Genera el pedido y comprueba la notificación.
    with caplog.at_level("WARNING"):
        respuesta = generar_pedido(
            client, [solicitud_id], urgencia
        )

    assert respuesta.status_code in (200, 201), respuesta.text

    datos = respuesta.json()

    assert datos["urgencia"] == urgencia
    assert datos["estadoNotificacion"] == "simulada"
    assert datos["notificaciones"]
    assert datos["solicitudesIds"] == [solicitud_id]

    # Verifica los datos guardados en PostgreSQL.
    session.expire_all()

    pedido = session.get(PedidoCompra, datos["id"])
    solicitud = session.get(SolicitudCompra, solicitud_id)

    assert pedido is not None
    assert pedido.codigo == datos["codigo"]
    assert pedido.urgencia == urgencia
    assert pedido.estado == "pendiente"

    assert solicitud.estado == "procesada"
    assert solicitud.pedido_id == pedido.id

    item = session.exec(
        select(PedidoItem).where(
            PedidoItem.pedido_id == pedido.id
        )
    ).one()

    assert item.codigo_repuesto == repuesto.codigo
    assert item.cantidad_solicitada == 20
    assert item.cantidad_recibida == 0

    # Generar un pedido no modifica el stock.
    session.refresh(repuesto)

    assert repuesto.stock_fisico == 100
    assert repuesto.stock_reservado == 0
    assert repuesto.stock_disponible == 100

    assert len(
        session.exec(select(PedidoCompra)).all()
    ) == pedidos_antes + 1

    assert any(
        "NOTIFICACION COMPRA" in registro.getMessage()
        and pedido.codigo in registro.getMessage()
        and f"Urgencia={urgencia}" in registro.getMessage()
        for registro in caplog.records
    )

    # La solicitud procesada deja de aparecer como pendiente.
    respuesta_lista = client.get("/compras/lista")

    assert respuesta_lista.status_code == 200

    for elemento in respuesta_lista.json()["repuestos"]:
        assert all(
            s["id"] != solicitud_id
            for s in elemento["solicitudesPendientes"]
        )


# Verifica que un fallo de notificación no elimine el pedido.
@pytest.mark.parametrize("urgencia", ["normal", "urgente"])
def test_fallo_notificacion(
    session, cliente_compras, monkeypatch, caplog, urgencia
):
    client, autenticar = cliente_compras

    encargado = crear_usuario(session, RolUsuario.ENCARGADO)
    repuesto = crear_repuesto(session)

    autenticar(encargado)

    respuesta = solicitar_compra(client, repuesto)

    assert respuesta.status_code in (200, 201)

    solicitud_id = respuesta.json()["id"]

    pedidos_antes = len(
        session.exec(select(PedidoCompra)).all()
    )

    # Simula un fallo del servicio de notificaciones.
    notificador = Mock(
        side_effect=RuntimeError(
            "Fallo simulado de notificación"
        )
    )

    monkeypatch.setattr(
        compras,
        "preparar_notificaciones_compra",
        notificador,
    )

    with caplog.at_level("ERROR"):
        respuesta = generar_pedido(
            client, [solicitud_id], urgencia
        )

    assert respuesta.status_code in (200, 201), respuesta.text

    datos = respuesta.json()

    assert datos["estadoNotificacion"] == "error"
    assert datos["urgencia"] == urgencia

    notificador.assert_called_once()

    # Comprueba que el pedido y la solicitud se conservaron.
    session.expire_all()

    pedido = session.get(PedidoCompra, datos["id"])
    solicitud = session.get(SolicitudCompra, solicitud_id)

    assert pedido is not None
    assert pedido.urgencia == urgencia

    assert solicitud.estado == "procesada"
    assert solicitud.pedido_id == pedido.id

    item = session.exec(
        select(PedidoItem).where(
            PedidoItem.pedido_id == pedido.id
        )
    ).one()

    assert item.cantidad_solicitada == 20

    assert len(
        session.exec(select(PedidoCompra)).all()
    ) == pedidos_antes + 1

    assert "Fallo simulado de notificación" in caplog.text

    session.refresh(repuesto)

    assert repuesto.stock_fisico == 100
    assert repuesto.stock_reservado == 0
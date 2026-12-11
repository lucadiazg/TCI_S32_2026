#Tests unitarios de compras, recepciones y notificaciones.
import pytest

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException
from sqlmodel import Session

from app.models.compras import PedidoCompra
from app.models.stock import Ubicacion
from app.models.usuario import RolUsuario

from app.services.recepciones import registrar_recepcion_service
from app.services.notificaciones_compras import preparar_notificaciones_compra
from app.controllers.compras import (
    SolicitudCompraRequest,
    registrar_solicitud_compra,
)

#Datos simulados para los tests de recepcion.
def escenario_recepcion():
    #Simular la sesion sin conectarse a PostgreSQL.
    session = MagicMock(spec=Session)
    pedido = SimpleNamespace(
        id=1,
        estado="pendiente"
    )
    item = SimpleNamespace(
        cantidad_solicitada=10,
        cantidad_recibida=0
    )
    repuesto = SimpleNamespace(
        codigo="REP-001",
        nombre="Motor",
        lote=None,
        stock_fisico=5,
        stock_reservado=0,
        stock_disponible=5,
        umbral_minimo=2,
        ubicacion_codigo="A1"
    )
    ubicacion = SimpleNamespace(
        codigo="A1",
        descripcion="Estante A1"
    )
    #Simular las respuestas de las consultas.
    session.get.side_effect = lambda modelo, identificador: {
        PedidoCompra: pedido,
        Ubicacion: ubicacion
    }.get(modelo)
    consulta_item = MagicMock()
    consulta_item.first.return_value = item
    consulta_repuesto = MagicMock()
    consulta_repuesto.first.return_value = repuesto
    consulta_items = MagicMock()
    consulta_items.all.return_value = [item]
    #Respetar el orden de las consultas del servicio.
    session.exec.side_effect = [
        consulta_item,
        consulta_repuesto,
        consulta_items
    ]
    return session, pedido, item, repuesto

#Test de incremento de stock despues de una recepcion.
def test_recepcion_incrementa_stock():
    session, _, _, repuesto = escenario_recepcion()
    registrar_recepcion_service(
        session=session,
        pedido_id=1,
        codigo_repuesto="REP-001",
        cantidad_recibida=3,
        ubicacion_codigo="A1"
    )
    assert repuesto.stock_fisico == 8

#Test de rechazo de una recepcion con cantidad cero.
def test_recepcion_rechaza_cantidad_cero():
    session, _, _, _ = escenario_recepcion()
    with pytest.raises(HTTPException) as error:
        registrar_recepcion_service(
            session=session,
            pedido_id=1,
            codigo_repuesto="REP-001",
            cantidad_recibida=0,
            ubicacion_codigo="A1"
        )
    assert error.value.status_code == 400
    assert error.value.detail == (
        "La cantidad recibida debe ser mayor a cero"
    )

#Test de rechazo de una recepcion con cantidad negativa.
def test_recepcion_rechaza_cantidad_negativa():
    session, _, _, _ = escenario_recepcion()
    with pytest.raises(HTTPException) as error:
        registrar_recepcion_service(
            session=session,
            pedido_id=1,
            codigo_repuesto="REP-001",
            cantidad_recibida=-3,
            ubicacion_codigo="A1"
        )
    assert error.value.status_code == 400
    assert error.value.detail == (
        "La cantidad recibida debe ser mayor a cero"
    )

#Test de rechazo de una recepcion superior a la cantidad pendiente.
def test_recepcion_rechaza_cantidad_superior_a_pendiente():
    session, _, item, _ = escenario_recepcion()
    #Se recibieron 7 de las 10 unidades solicitadas.
    item.cantidad_recibida = 7
    with pytest.raises(HTTPException) as error:
        registrar_recepcion_service(
            session=session,
            pedido_id=1,
            codigo_repuesto="REP-001",
            cantidad_recibida=4,
            ubicacion_codigo="A1"
        )
    assert error.value.status_code == 400
    assert error.value.detail == (
        "La cantidad ingresada supera las unidades "
        "pendientes a recibir del pedido de compra"
    )

#Test de estado del pedido despues de una recepcion parcial.
def test_recepcion_parcial_mantiene_pedido_pendiente():
    session, pedido, _, _ = escenario_recepcion()
    registrar_recepcion_service(
        session=session,
        pedido_id=1,
        codigo_repuesto="REP-001",
        cantidad_recibida=3,
        ubicacion_codigo="A1"
    )
    assert pedido.estado == "pendiente"

#Test de estado del pedido despues de una recepcion completa.
def test_recepcion_completa_cambia_estado_del_pedido():
    session, pedido, item, _ = escenario_recepcion()
    #Quedan 3 unidades pendientes de recepcion.
    item.cantidad_recibida = 7
    registrar_recepcion_service(
        session=session,
        pedido_id=1,
        codigo_repuesto="REP-001",
        cantidad_recibida=3,
        ubicacion_codigo="A1"
    )
    assert pedido.estado == "completado"

#Datos simulados para los tests de notificaciones.
def escenario_notificaciones():
    session = MagicMock(spec=Session)
    encargado = SimpleNamespace(
        id=1,
        nombre="Encargado",
        email="encargado@example.test",
        rol=RolUsuario.ENCARGADO,
        activo=True
    )
    gerencia = SimpleNamespace(
        id=2,
        nombre="Gerencia",
        email="gerencia@example.test",
        rol=RolUsuario.GERENCIA,
        activo=True
    )
    #Simular los usuarios obtenidos de la base de datos.
    session.exec.return_value.all.return_value = [
        encargado,
        gerencia
    ]
    return session, encargado, gerencia

#Test de generacion de notificaciones de pedidos normales.
def test_notificacion_incluye_urgencia_normal():
    session, _, _ = escenario_notificaciones()
    pedido = SimpleNamespace(
        codigo="PC-001",
        urgencia="normal"
    )
    #Reemplazar la persistencia para no guardar datos reales.
    with patch(
        "app.services.notificaciones_compras.persistir_notificaciones"
    ):
        resultado = preparar_notificaciones_compra(session, pedido)
    assert [n["asunto"] for n in resultado] == [
        "Pedido de compra normal.",
        "Pedido de compra normal."
    ]

#Test de generacion de notificaciones de pedidos urgentes.
def test_notificacion_incluye_urgencia_urgente():
    session, _, _ = escenario_notificaciones()
    pedido = SimpleNamespace(
        codigo="PC-002",
        urgencia="urgente"
    )
    with patch(
        "app.services.notificaciones_compras.persistir_notificaciones"
    ):
        resultado = preparar_notificaciones_compra(session, pedido)
    assert [n["asunto"] for n in resultado] == [
        "Pedido de compra urgente.",
        "Pedido de compra urgente."
    ]

#Test de seleccion de destinatarios de notificaciones de compra.
def test_notificacion_compra_selecciona_roles_autorizados():
    session, encargado, gerencia = escenario_notificaciones()
    pedido = SimpleNamespace(
        codigo="PC-003",
        urgencia="normal"
    )
    with patch(
        "app.services.notificaciones_compras.persistir_notificaciones"
    ):
        resultado = preparar_notificaciones_compra(session, pedido)
    #Obtener la consulta sin ejecutarla en PostgreSQL.
    consulta = session.exec.call_args.args[0]
    consulta_compilada = consulta.compile()
    #Comprobar que se seleccionan Encargados y Gerencia activos.
    assert [
        RolUsuario.ENCARGADO,
        RolUsuario.GERENCIA
    ] in consulta_compilada.params.values()
    assert "usuarios.activo = true" in str(
        consulta_compilada
    ).lower()
    assert {n["destinatario"] for n in resultado} == {
        encargado.email,
        gerencia.email
    }

#Test de solicitud de compra por prevision con stock suficiente.
def test_encargado_puede_solicitar_compra_con_stock_suficiente():
    session = MagicMock(spec=Session)
    repuesto = SimpleNamespace(
        codigo="REP-001",
        stock_disponible=20,
        umbral_minimo=5
    )
    usuario = SimpleNamespace(
        id=1,
        rol=RolUsuario.ENCARGADO
    )
    session.get.return_value = repuesto
    #Solicitar 3 unidades cuando hay 20 disponibles.
    datos = SolicitudCompraRequest(
        codigoRepuesto="REP-001",
        cantidadSolicitada=3,
        motivo="Compra por prevision"
    )
    resultado = registrar_solicitud_compra(
        datos=datos,
        usuario=usuario,
        session=session
    )
    assert resultado["estado"] == "pendiente"
    session.add.assert_called_once()
    session.commit.assert_called_once()
# Tests unitarios de consumo, disponibilidad, alertas y reservas.
from datetime import date
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from sqlmodel import Session

from app.models.mantenimiento import (
    Incidencia,
    MantenimientoPreventivo,
    MaquinaRepuesto,
    Reparacion,
)
from app.models.stock import Repuesto, Reserva
from app.services import alertas_stock, preventivos, usos


@pytest.fixture
def repuesto():
    return Repuesto(
        codigo="REP-001",
        nombre="Motor",
        stock_fisico=10,
        stock_reservado=3,
        umbral_minimo=2,
    )


@pytest.fixture
def escenario_consumo(repuesto):
    session = MagicMock(spec=Session)
    reparacion = Reparacion(id=1, incidencia_id=2, estado="en_reparacion")
    incidencia = Incidencia(
        id=2, codigo_maquina="MAQ-001", descripcion="Falla de prueba", turno="tarde"
    )
    asociacion = MaquinaRepuesto(
        codigo_maquina=incidencia.codigo_maquina, codigo_repuesto=repuesto.codigo
    )
    registros = {
        (Incidencia, incidencia.id): incidencia,
        (MaquinaRepuesto, (incidencia.codigo_maquina, repuesto.codigo)): asociacion,
    }
    session.get.side_effect = lambda modelo, clave: registros.get((modelo, clave))

    with (
        patch.object(usos, "bloquear_reparacion", autospec=True, return_value=reparacion),
        patch.object(usos, "bloquear_repuesto", autospec=True, return_value=repuesto),
        patch.object(
            usos, "guardar_uso", autospec=True, return_value=SimpleNamespace(id=3)
        ) as guardar,
        patch.object(usos, "generar_alerta_umbral", autospec=True),
        patch.object(usos, "notificar_cambio_parte", autospec=True),
    ):
        yield session, reparacion, registros, guardar


@pytest.fixture
def escenario_alerta():
    session = MagicMock(spec=Session)
    encargado = SimpleNamespace(id=1, email="encargado@example.test")
    session.exec.return_value.all.return_value = [encargado]
    with patch.object(alertas_stock, "persistir_notificaciones", autospec=True) as persistir:
        yield session, encargado, persistir


def test_stock_disponible_descuenta_unidades_reservadas():
    # Arrange
    repuesto = Repuesto(
        codigo="REP-001", nombre="Motor", stock_fisico=10, stock_reservado=3
    )

    # Act
    disponible = repuesto.stock_disponible

    # Assert
    assert disponible == 7


def test_rn01_consumo_con_stock_suficiente(repuesto, escenario_consumo):
    # Arrange
    session, reparacion, _, guardar = escenario_consumo

    # Act
    resultado = usos.registrar_uso(session, reparacion.id, repuesto.codigo, 4)

    # Assert
    assert resultado["cantidad"] == 4
    assert resultado["stockFisico"] == repuesto.stock_fisico == 6
    assert repuesto.stock_reservado == 3
    assert resultado["stockDisponible"] == 3
    guardar.assert_called_once_with(session, reparacion.id, repuesto.codigo, 4, None)
    session.commit.assert_called_once_with()


def test_rn01_rechaza_consumo_con_stock_insuficiente(repuesto, escenario_consumo):
    # Arrange
    session, reparacion, _, guardar = escenario_consumo

    # Act
    with pytest.raises(usos.ConflictoUso, match="Stock disponible insuficiente"):
        usos.registrar_uso(session, reparacion.id, repuesto.codigo, 8)

    # Assert
    assert (repuesto.stock_fisico, repuesto.stock_reservado) == (10, 3)
    guardar.assert_not_called()
    session.commit.assert_not_called()


def test_rn01_rechaza_consumo_de_cero_unidades(repuesto, escenario_consumo):
    # Arrange
    session, reparacion, _, guardar = escenario_consumo

    # Act
    with pytest.raises(usos.DatosInvalidos, match="La cantidad debe ser mayor que cero"):
        usos.registrar_uso(session, reparacion.id, repuesto.codigo, 0)

    # Assert
    assert (repuesto.stock_fisico, repuesto.stock_reservado) == (10, 3)
    guardar.assert_not_called()
    session.commit.assert_not_called()


def test_rn01_rechaza_consumo_de_cantidad_negativa(repuesto, escenario_consumo):
    # Arrange
    session, reparacion, _, guardar = escenario_consumo

    # Act
    with pytest.raises(usos.DatosInvalidos, match="La cantidad debe ser mayor que cero"):
        usos.registrar_uso(session, reparacion.id, repuesto.codigo, -1)

    # Assert
    assert (repuesto.stock_fisico, repuesto.stock_reservado) == (10, 3)
    guardar.assert_not_called()
    session.commit.assert_not_called()


def test_consumo_rechaza_repuesto_incompatible(repuesto, escenario_consumo):
    # Arrange
    session, reparacion, registros, guardar = escenario_consumo
    del registros[MaquinaRepuesto, ("MAQ-001", repuesto.codigo)]

    # Act
    with pytest.raises(
        usos.DatosInvalidos, match="El repuesto no está asociado a la máquina"
    ):
        usos.registrar_uso(session, reparacion.id, repuesto.codigo, 1)

    # Assert
    assert (repuesto.stock_fisico, repuesto.stock_reservado) == (10, 3)
    guardar.assert_not_called()
    session.commit.assert_not_called()


def test_rn02_genera_alerta_con_stock_igual_al_umbral(repuesto, escenario_alerta):
    # Arrange
    session, encargado, persistir = escenario_alerta
    repuesto.umbral_minimo = 7

    # Act
    alertas = alertas_stock.generar_alerta_umbral(session, repuesto)

    # Assert
    (alerta,) = alertas
    assert alerta["tipo"] == "umbral_minimo"
    assert alerta["stockDisponible"] == alerta["umbralMinimo"] == 7
    assert alerta["destinatario"] == encargado.email
    persistir.assert_called_once_with(
        session,
        [{
            **alerta,
            "usuario_id": encargado.id,
            "asunto": "Alerta de stock mínimo",
            "referencia": repuesto.codigo,
        }],
    )


def test_rn02_genera_alerta_con_stock_inferior_al_umbral(repuesto, escenario_alerta):
    # Arrange
    session, encargado, persistir = escenario_alerta
    repuesto.umbral_minimo = 8

    # Act
    alertas = alertas_stock.generar_alerta_umbral(session, repuesto)

    # Assert
    (alerta,) = alertas
    assert alerta["tipo"] == "umbral_minimo"
    assert alerta["stockDisponible"] == 7
    assert alerta["umbralMinimo"] == 8
    assert alerta["destinatario"] == encargado.email
    persistir.assert_called_once()


def test_rn02_no_genera_alerta_con_stock_superior_al_umbral(repuesto, escenario_alerta):
    # Arrange
    session, _, persistir = escenario_alerta
    repuesto.umbral_minimo = 6

    # Act
    alertas = alertas_stock.generar_alerta_umbral(session, repuesto)

    # Assert
    assert alertas == []
    session.exec.assert_not_called()
    persistir.assert_not_called()


def test_rn10_consumir_reserva_descuenta_fisico_y_reservado(repuesto):
    # Arrange
    session = MagicMock(spec=Session)
    preventivo = MantenimientoPreventivo(
        id=1,
        codigo_maquina="MAQ-001",
        descripcion="Preventivo de prueba",
        fecha_programada=date(2026, 12, 1),
        estado="en_curso",
    )
    reserva = Reserva(
        id=2,
        codigo_repuesto=repuesto.codigo,
        cantidad=3,
        motivo="Mantenimiento preventivo",
        estado="activa",
        mantenimiento_preventivo_id=preventivo.id,
    )
    uso = SimpleNamespace(id=3)
    movimiento = SimpleNamespace(id=4)

    # Act
    with (
        patch.object(preventivos.repo, "bloquear_preventivo", autospec=True, return_value=preventivo),
        patch.object(preventivos.repo, "bloquear_reserva", autospec=True, return_value=reserva),
        patch.object(preventivos, "bloquear_repuesto", autospec=True, return_value=repuesto),
        patch.object(preventivos.repo, "sumar_reservas_activas", autospec=True, return_value=3),
        patch.object(
            preventivos.repo, "guardar_consumo", autospec=True, return_value=(uso, movimiento)
        ) as guardar,
        patch.object(preventivos, "notificar_cambio_parte_preventivo", autospec=True) as notificar,
    ):
        resultado = preventivos.utilizar_reserva(session, preventivo.id, reserva.id, usuario_id=5)

    # Assert
    assert resultado.stockFisico == repuesto.stock_fisico == 7
    assert resultado.stockReservado == repuesto.stock_reservado == 0
    assert resultado.stockDisponible == 7
    assert reserva.estado == "consumida"
    guardar.assert_called_once_with(session, reserva, preventivo.id, usuario_id=5)
    notificar.assert_called_once_with(
        session,
        uso_id=uso.id,
        preventivo_id=preventivo.id,
        reserva_id=reserva.id,
        codigo_repuesto=repuesto.codigo,
        cantidad=3,
        usuario_id=5,
        stock_disponible=7,
    )

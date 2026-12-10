
from datetime import datetime, timezone
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException, UploadFile
from PIL import Image
from pydantic import ValidationError

from app.controllers.incidencias import IncidenciaCrear
from app.models.usuario import RolUsuario

from app.services import fotografias
from app.services import notificaciones_incidencias
from app.services import notificaciones_usos
from app.services import notificaciones_compras


# ==================================================
# FUNCIONES Y FIXTURES AUXILIARES
# ==================================================

class NotificadorEspia:

    def __init__(self):
        self.eventos = []

    def enviar(self, **datos):
        evento = {
            **datos,
            "estado": "simulada"
        }

        self.eventos.append(evento)

        return evento


@pytest.fixture
def incidencia():
    return SimpleNamespace(
        id=15,
        codigo="INC-15",
        codigo_maquina="MAQ-001",
        descripcion="Falla en válvula solenoide",
        turno="mañana",
        usuario_reportante_id=1
    )


@pytest.fixture
def encargado():
    return SimpleNamespace(
        id=3,
        nombre="Encargado de prueba",
        email="encargado@example.com",
        rol=RolUsuario.ENCARGADO,
        activo=True
    )


def preparar_notificaciones(monkeypatch, modulo, usuarios):
    sesion = MagicMock()
    sesion.exec.return_value.all.return_value = usuarios

    notificador = NotificadorEspia()
    persistencia = MagicMock()

    monkeypatch.setattr(
        modulo,
        "obtener_notificador",
        lambda: notificador
    )

    monkeypatch.setattr(
        modulo,
        "persistir_notificaciones",
        persistencia
    )

    return sesion, notificador, persistencia


# ==================================================
# TEST 01 - DESCRIPCION VACIA
# ==================================================

def test_descripcion_vacia():

    with pytest.raises(ValidationError) as error:

        IncidenciaCrear(
            codigo_maquina="MAQ-001",
            descripcion="",
            turno="mañana"
        )

    assert any(
        detalle["loc"] == ("descripcion",)
        for detalle in error.value.errors()
    )


# ==================================================
# TEST 02 - TURNO MAÑANA
# ==================================================

def test_turno_manana():

    incidencia = IncidenciaCrear(
        codigo_maquina="MAQ-001",
        descripcion="Falla de prueba",
        turno=" MAÑANA "
    )

    assert incidencia.turno == "mañana"


# ==================================================
# TEST 03 - TURNO TARDE
# ==================================================

def test_turno_tarde():

    incidencia = IncidenciaCrear(
        codigo_maquina="MAQ-001",
        descripcion="Falla de prueba",
        turno=" TARDE "
    )

    assert incidencia.turno == "tarde"


# ==================================================
# TEST 04 - TURNO NOCHE
# ==================================================

def test_turno_noche():

    incidencia = IncidenciaCrear(
        codigo_maquina="MAQ-001",
        descripcion="Falla de prueba",
        turno=" NOCHE "
    )

    assert incidencia.turno == "noche"


# ==================================================
# TEST 05 - FORMATO DE FOTOGRAFIA PERMITIDO
# ==================================================

def test_fotografia_formato_permitido(
    monkeypatch,
    tmp_path
):

    monkeypatch.setattr(
        fotografias,
        "DIRECTORIO_FOTOS",
        tmp_path
    )

    contenido = BytesIO()

    Image.new(
        "RGB",
        (10, 10)
    ).save(contenido, format="PNG")

    contenido.seek(0)

    foto = UploadFile(
        file=contenido,
        filename="prueba.png"
    )

    nombres = fotografias.guardar_fotografias([foto])

    assert len(nombres) == 1
    assert nombres[0].endswith(".png")
    assert (tmp_path / nombres[0]).is_file()

    with Image.open(tmp_path / nombres[0]) as imagen:
        assert imagen.format == "PNG"


# ==================================================
# TEST 06 - FORMATO DE FOTOGRAFIA INVALIDO
# ==================================================

def test_fotografia_formato_invalido(
    monkeypatch,
    tmp_path
):

    monkeypatch.setattr(
        fotografias,
        "DIRECTORIO_FOTOS",
        tmp_path
    )

    contenido = BytesIO()

    # GIF es una imagen válida, pero no está permitido.
    Image.new(
        "RGB",
        (10, 10)
    ).save(contenido, format="GIF")

    contenido.seek(0)

    foto = UploadFile(
        file=contenido,
        filename="prueba.gif"
    )

    with pytest.raises(HTTPException) as error:

        fotografias.guardar_fotografias([foto])

    assert error.value.status_code == 400
    assert list(tmp_path.iterdir()) == []


# ==================================================
# TEST 07 - EVENTO DE CREACION DE INCIDENCIA
# ==================================================

def test_evento_creacion_incidencia(
    monkeypatch,
    incidencia,
    encargado
):

    sesion, notificador, persistencia = (
        preparar_notificaciones(
            monkeypatch,
            notificaciones_incidencias,
            [encargado]
        )
    )

    resultado = (
        notificaciones_incidencias
        .notificar_incidencia_reportada(
            sesion,
            incidencia
        )
    )

    assert len(notificador.eventos) == 1

    evento = notificador.eventos[0]

    assert evento["tipo"] == "incidencia_reportada"
    assert evento["referencia"] == "INC-15"
    assert evento["destinatario"] == encargado.email
    assert "MAQ-001" in evento["mensaje"]
    assert incidencia.descripcion in evento["mensaje"]
    assert incidencia.turno in evento["mensaje"]
    assert resultado == [evento]

    persistencia.assert_called_once_with(
        sesion,
        [{**evento, "usuario_id": encargado.id}]
    )


# ==================================================
# TEST 08 - EVENTO DE CAMBIO DE REPUESTO
# ==================================================

def test_evento_cambio_repuesto(
    monkeypatch,
    incidencia,
    encargado
):

    sesion, notificador, persistencia = (
        preparar_notificaciones(
            monkeypatch,
            notificaciones_usos,
            [encargado]
        )
    )

    reparacion = SimpleNamespace(
        id=8,
        incidencia_id=15
    )

    sesion.get.side_effect = [
        reparacion,
        incidencia
    ]

    resultado = (
        notificaciones_usos.notificar_cambio_parte(
            sesion,
            uso_id=6,
            reparacion_id=8,
            codigo_repuesto="REP-VALV-304",
            cantidad=2,
            usuario_id=2,
            stock_disponible=15
        )
    )

    assert len(notificador.eventos) == 1

    evento = notificador.eventos[0]

    assert evento["tipo"] == "cambio_parte"
    assert evento["referencia"] == "USO-6"
    assert evento["destinatario"] == encargado.email

    assert "INC-15" in evento["mensaje"]
    assert "Reparación: 8." in evento["mensaje"]
    assert "MAQ-001" in evento["mensaje"]
    assert "REP-VALV-304" in evento["mensaje"]
    assert "Cantidad utilizada: 2." in evento["mensaje"]
    assert "Usuario responsable: 2." in evento["mensaje"]
    assert "Stock disponible: 15." in evento["mensaje"]

    assert resultado == [evento]

    persistencia.assert_called_once_with(
        sesion,
        [{**evento, "usuario_id": encargado.id}]
    )


# ==================================================
# TEST 09 - EVENTO DE INFORME DE RESOLUCION
# ==================================================

def test_evento_informe_resolucion(
    monkeypatch,
    incidencia,
    encargado
):

    operario = SimpleNamespace(
        id=1,
        email="operario@example.com",
        rol=RolUsuario.OPERARIO,
        activo=True
    )

    sesion, notificador, persistencia = (
        preparar_notificaciones(
            monkeypatch,
            notificaciones_incidencias,
            [encargado, operario]
        )
    )

    informe = SimpleNamespace(
        id=2,
        reparacion_id=8,
        usuario_id=2,
        descripcion="Se reemplazó la válvula defectuosa",
        fecha_hora=datetime(
            2026, 12, 9, 10, 0,
            tzinfo=timezone.utc
        )
    )

    resultado = (
        notificaciones_incidencias
        .notificar_informe_resolucion(
            sesion,
            incidencia,
            informe
        )
    )

    assert len(notificador.eventos) == 2

    destinatarios = {
        evento["destinatario"]
        for evento in notificador.eventos
    }

    assert destinatarios == {
        encargado.email,
        operario.email
    }

    for evento in notificador.eventos:

        assert evento["tipo"] == "informe_resolucion"
        assert evento["referencia"] == "INC-15"
        assert "Informe: 2." in evento["mensaje"]
        assert "Reparación: 8." in evento["mensaje"]
        assert informe.descripcion in evento["mensaje"]
        assert "Usuario responsable: 2." in evento["mensaje"]

    assert resultado == notificador.eventos

    persistencia.assert_called_once_with(
        sesion,
        [
            {
                **notificador.eventos[0],
                "usuario_id": encargado.id
            },
            {
                **notificador.eventos[1],
                "usuario_id": operario.id
            }
        ]
    )


# ==================================================
# TEST 10 - EVENTO DE SOLICITUD DE COMPRA
# ==================================================

def test_evento_solicitud_compra(
    monkeypatch,
    encargado
):

    gerencia = SimpleNamespace(
        id=4,
        email="gerencia@example.com",
        rol=RolUsuario.GERENCIA,
        activo=True
    )

    sesion, notificador, persistencia = (
        preparar_notificaciones(
            monkeypatch,
            notificaciones_compras,
            [encargado, gerencia]
        )
    )

    solicitud = SimpleNamespace(
        id=2,
        codigo_repuesto="REP-VALV-304",
        cantidad_solicitada=5,
        motivo="Compra por previsión",
        usuario_solicitante_id=3
    )

    resultado = (
        notificaciones_compras
        .notificar_solicitud_compra(
            sesion,
            solicitud
        )
    )

    assert len(notificador.eventos) == 2

    destinatarios = {
        evento["destinatario"]
        for evento in notificador.eventos
    }

    assert destinatarios == {
        encargado.email,
        gerencia.email
    }

    for evento in notificador.eventos:

        assert evento["tipo"] == "solicitud_compra_creada"
        assert evento["referencia"] == "SOL-2"
        assert "REP-VALV-304" in evento["mensaje"]
        assert "Cantidad: 5." in evento["mensaje"]
        assert solicitud.motivo in evento["mensaje"]
        assert "Usuario solicitante: 3." in evento["mensaje"]

    assert resultado == notificador.eventos

    persistencia.assert_called_once_with(
        sesion,
        [
            {
                **notificador.eventos[0],
                "usuario_id": encargado.id
            },
            {
                **notificador.eventos[1],
                "usuario_id": gerencia.id
            }
        ]
    )

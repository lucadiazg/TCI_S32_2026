import pytest
from sqlmodel import select

from app.models.compras import PedidoCompra, PedidoItem
from app.models.demo import CargaDemo
from app.models.mantenimiento import Maquina, MaquinaRepuesto, MantenimientoPreventivo
from app.models.stock import MovimientoStock, Repuesto, Reserva, Ubicacion
from app.models.usuario import RolUsuario, Usuario
from app.security import verify_password
import seed


def test_ld01_inicializa_una_base_vacia_una_sola_vez(session):
    seed.cargar_demo(session)
    seed.cargar_demo(session)

    usuarios = session.exec(select(Usuario)).all()
    assert {usuario.rol for usuario in usuarios} == set(RolUsuario)
    assert len({usuario.legajo for usuario in usuarios}) == len(usuarios) == 4
    assert all(verify_password("Demo1234", usuario.password_hash) for usuario in usuarios)

    assert len(session.exec(select(Ubicacion)).all()) == 2
    assert len(session.exec(select(Maquina)).all()) == 2
    assert len(session.exec(select(MaquinaRepuesto)).all()) == 4
    repuestos = {repuesto.codigo: repuesto for repuesto in session.exec(select(Repuesto))}
    assert set(repuestos) == {"DEMO-VAL-01", "DEMO-SEL-01", "DEMO-FIL-01"}
    assert all(repuesto.stock_reservado == 0 for repuesto in repuestos.values())
    assert repuestos["DEMO-SEL-01"].stock_disponible == repuestos["DEMO-SEL-01"].umbral_minimo
    assert session.exec(select(Reserva)).all() == []
    assert session.exec(select(MovimientoStock)).all() == []

    pedido = session.exec(select(PedidoCompra)).one()
    item = session.exec(select(PedidoItem)).one()
    plan = session.exec(select(MantenimientoPreventivo)).one()
    assert (pedido.codigo, pedido.estado) == ("DEMO-PC-01", "pendiente")
    assert (item.pedido_id, item.cantidad_recibida, item.cantidad_solicitada) == (pedido.id, 0, 4)
    assert (plan.codigo_maquina, plan.estado) == ("DEMO-BOMBA", "planificado")
    assert session.exec(select(CargaDemo.clave)).one() == "ld01"


def test_ld01_conserva_cambios_y_no_repone_datos_eliminados(session):
    seed.cargar_demo(session)
    with session.begin():
        operario = session.exec(select(Usuario).where(Usuario.rol == RolUsuario.OPERARIO)).one()
        operario.email = "operario-editado@example.test"
        operario.nombre = "Operario editado"
        operario.password_hash = "hash-cambiado"
        operario.activo = False
        session.delete(
            session.exec(select(Usuario).where(Usuario.rol == RolUsuario.GERENCIA)).one()
        )
        session.get(Repuesto, "DEMO-VAL-01").stock_fisico = 7
        session.get(Maquina, "DEMO-BOMBA").nombre = "Bomba editada"
        session.delete(session.exec(select(MantenimientoPreventivo)).one())
        session.delete(session.exec(select(PedidoItem)).one())
    with session.begin():
        session.delete(session.exec(select(PedidoCompra)).one())

    seed.cargar_demo(session)

    assert len(session.exec(select(Usuario)).all()) == 3
    operario = session.exec(select(Usuario).where(Usuario.rol == RolUsuario.OPERARIO)).one()
    assert (operario.email, operario.nombre, operario.password_hash, operario.activo) == (
        "operario-editado@example.test", "Operario editado", "hash-cambiado", False,
    )
    assert session.get(Repuesto, "DEMO-VAL-01").stock_fisico == 7
    assert session.get(Maquina, "DEMO-BOMBA").nombre == "Bomba editada"
    assert session.exec(select(MantenimientoPreventivo)).all() == []
    assert session.exec(select(PedidoCompra)).all() == []


def test_ld01_respeta_el_inventario_y_los_usuarios_de_una_base_anterior(session):
    with session.begin():
        session.add(
            Usuario(
                nombre="Operario existente", email="operario@pharmaplant.demo",
                password_hash="hash-existente", rol=RolUsuario.OPERARIO, activo=False,
            )
        )
        session.add(Repuesto(codigo="DEMO-VAL-01", nombre="Existente", stock_fisico=17, umbral_minimo=5))

    seed.cargar_demo(session)
    seed.cargar_demo(session)

    repuesto = session.exec(select(Repuesto)).one()
    operario = session.exec(select(Usuario)).one()
    assert (repuesto.codigo, repuesto.nombre, repuesto.stock_fisico, repuesto.umbral_minimo) == (
        "DEMO-VAL-01", "Existente", 17, 5,
    )
    assert (operario.nombre, operario.password_hash, operario.activo) == (
        "Operario existente", "hash-existente", False,
    )
    assert session.exec(select(Maquina)).all() == []
    assert session.exec(select(PedidoCompra)).all() == []
    assert session.exec(select(CargaDemo.clave)).one() == "ld01"


def test_ld01_completa_el_catalogo_si_la_base_anterior_solo_tiene_cuentas(session):
    with session.begin():
        session.add(
            Usuario(
                nombre="Cuenta demo renovada", email="operario-renovado@example.test",
                password_hash="hash-renovado", rol=RolUsuario.OPERARIO,
            )
        )

    seed.cargar_demo(session)

    assert session.exec(select(Usuario.email)).one() == "operario-renovado@example.test"
    assert len(session.exec(select(Maquina)).all()) == 2


def test_ld01_reintenta_si_falla_la_carga_inicial(session, monkeypatch):
    def fallar_al_generar_hash(_password):
        raise RuntimeError("Fallo al preparar las cuentas demo")

    with monkeypatch.context() as parche:
        parche.setattr(seed, "hash_password", fallar_al_generar_hash)
        with pytest.raises(RuntimeError, match="preparar las cuentas"):
            seed.cargar_demo(session)

    with session.begin():
        assert session.exec(select(CargaDemo)).all() == []
        assert session.exec(select(Usuario)).all() == []

    seed.cargar_demo(session)
    assert len(session.exec(select(Usuario)).all()) == 4
    assert session.exec(select(CargaDemo.clave)).one() == "ld01"

import os
from datetime import date, timedelta

from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Session, select

from app.database import engine
from app.models.compras import PedidoCompra, PedidoItem
from app.models.demo import CargaDemo
from app.models.mantenimiento import Maquina, MaquinaRepuesto, MantenimientoPreventivo
from app.models.stock import Repuesto, Ubicacion
from app.models.usuario import RolUsuario, Usuario
from app.security import hash_password


def cargar_demo(session: Session) -> None:
    with session.begin():
        # La marca y los datos se confirman juntos. Un segundo proceso espera
        # a que termine esta transacción antes de poder intentar la misma carga.
        carga = session.execute(
            insert(CargaDemo)
            .values(clave="ld01")
            .on_conflict_do_nothing(index_elements=[CargaDemo.clave])
            .returning(CargaDemo.clave)
        ).scalar_one_or_none()
        if carga is None:
            return

        # Las demás tablas operativas dependen de alguna de estas cuatro.
        if any(
            session.exec(select(modelo).limit(1)).first() is not None
            for modelo in (Maquina, Repuesto, Ubicacion, PedidoCompra)
        ):
            return

        if session.exec(select(Usuario.id).limit(1)).first() is None:
            for rol in (
                RolUsuario.OPERARIO,
                RolUsuario.MANTENIMIENTO,
                RolUsuario.ENCARGADO,
                RolUsuario.GERENCIA,
            ):
                session.add(
                    Usuario(
                        nombre=f"{rol.value.capitalize()} Demo",
                        email=f"{rol.value}@pharmaplant.demo",
                        rol=rol,
                        password_hash=hash_password("Demo1234"),
                        activo=True,
                    )
                )

        pedido = PedidoCompra(codigo="DEMO-PC-01", estado="pendiente", urgencia="normal")
        session.add_all([
            Ubicacion(codigo="DEMO-A01", descripcion="Estante A01 · Mecánica"),
            Ubicacion(codigo="DEMO-B01", descripcion="Estante B01 · Filtración"),
            Maquina(
                codigo="DEMO-BOMBA",
                tag="DEMO-TAG-B01",
                nombre="Bomba dosificadora demo",
                tipo="Bomba",
                linea="Línea 1",
            ),
            Maquina(
                codigo="DEMO-ENVASADORA",
                tag="DEMO-TAG-E01",
                nombre="Envasadora demo",
                tipo="Envasadora",
                linea="Línea 2",
            ),
            pedido,
        ])
        session.flush()

        session.add_all([
            Repuesto(
                codigo="DEMO-VAL-01", nombre="Válvula dosificadora",
                stock_fisico=10, umbral_minimo=3, ubicacion_codigo="DEMO-A01",
            ),
            Repuesto(
                codigo="DEMO-SEL-01", nombre="Sello sanitario",
                stock_fisico=3, umbral_minimo=3, ubicacion_codigo="DEMO-A01",
            ),
            Repuesto(
                codigo="DEMO-FIL-01", nombre="Cartucho filtrante",
                stock_fisico=12, umbral_minimo=2, ubicacion_codigo="DEMO-B01",
            ),
        ])
        session.flush()

        session.add_all([
            MaquinaRepuesto(codigo_maquina="DEMO-BOMBA", codigo_repuesto="DEMO-VAL-01"),
            MaquinaRepuesto(codigo_maquina="DEMO-BOMBA", codigo_repuesto="DEMO-SEL-01"),
            MaquinaRepuesto(codigo_maquina="DEMO-ENVASADORA", codigo_repuesto="DEMO-SEL-01"),
            MaquinaRepuesto(codigo_maquina="DEMO-ENVASADORA", codigo_repuesto="DEMO-FIL-01"),
            MantenimientoPreventivo(
                codigo_maquina="DEMO-BOMBA",
                descripcion="DEMO · Inspección de la bomba dosificadora",
                fecha_programada=date.today() + timedelta(days=1),
            ),
            PedidoItem(
                pedido_id=pedido.id,
                codigo_repuesto="DEMO-SEL-01",
                cantidad_solicitada=4,
            ),
        ])


if __name__ == "__main__" and os.getenv("PHARMAPLANT_SEED_DEMO", "").lower() == "true":
    with Session(engine) as session:
        cargar_demo(session)

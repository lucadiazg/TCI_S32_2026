from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from sqlmodel import Session, select

from app.controllers import auth
from app.database import engine
from app.jwt_utils import crear_token
from app.models.mantenimiento import Incidencia, Maquina, Reparacion
from app.models.notificacion import Notificacion
from app.models.usuario import RolUsuario, Usuario
from app.security import verify_password
from main import app


@pytest.fixture
def gestion(session, monkeypatch):
    prefijo = uuid4().hex
    codigo_maquina = f"GESTION-{prefijo}"
    with Session(engine) as db:
        roles = [*RolUsuario, RolUsuario.GERENCIA]
        actores = [
            Usuario(nombre=rol.value, email=f"{prefijo}-{i}@example.test", password_hash="prueba-jwt", rol=rol)
            for i, rol in enumerate(roles)
        ]
        db.add_all(actores)
        db.add(Maquina(codigo=codigo_maquina, tag="LAB", nombre="Máquina de ensayo"))
        db.flush()
        ids = [actor.id for actor in actores]
        credenciales = {
            **{rol.value: {"Authorization": f"Bearer {crear_token(ids[i])}"} for i, rol in enumerate(RolUsuario)},
            "otra_gerencia": {"Authorization": f"Bearer {crear_token(ids[-1])}"},
        }
        db.commit()

    # Controla solo el proveedor externo. El login ejecuta el hash y JWT reales.
    monkeypatch.setattr(auth, "verificar_captcha", lambda token: token == "captcha-prueba")
    try:
        with TestClient(app) as cliente:
            yield cliente, credenciales, ids, prefijo, codigo_maquina
    finally:
        with Session(engine) as db:
            usuarios = select(Usuario.id).where(Usuario.email.startswith(prefijo))
            incidencias = select(Incidencia.id).where(Incidencia.codigo_maquina == codigo_maquina)
            db.execute(delete(Notificacion).where(Notificacion.usuario_id.in_(usuarios)))
            db.execute(delete(Reparacion).where(Reparacion.incidencia_id.in_(incidencias)))
            db.execute(delete(Incidencia).where(Incidencia.id.in_(incidencias)))
            db.execute(delete(Maquina).where(Maquina.codigo == codigo_maquina))
            db.execute(delete(Usuario).where(Usuario.email.startswith(prefijo)))
            db.commit()


def datos_alta(prefijo, **cambios):
    return {
        "legajo": "71001", "nombre": "  Empleado de Ensayo  ", "email": f"{prefijo}-nuevo@example.test",
        "rol": "operario", "password": "Inicial de prueba",
        **cambios,
    }


def ingresar(cliente, password, captcha="captcha-prueba"):
    return cliente.post("/api/auth/login", json={
        "legajo": "71001", "password": password, "captcha_token": captcha,
    })


def test_alta_rol_con_jwt_vigente_revocacion_e_historia(gestion):
    cliente, roles, _, prefijo, maquina = gestion
    gerencia = roles["gerencia"]
    inicial = datos_alta(prefijo)
    alta = cliente.post("/api/usuarios", headers=gerencia, json=inicial)
    assert alta.status_code == 201
    datos = alta.json()
    assert set(datos) == {"id", "legajo", "nombre", "email", "rol", "activo"}
    assert datos["nombre"] == "Empleado de Ensayo"
    usuario_id = datos["id"]
    ruta = f"/api/usuarios/{usuario_id}"

    assert ingresar(cliente, inicial["password"], "incorrecto").status_code == 400
    login = ingresar(cliente, inicial["password"])
    assert login.status_code == 200
    token = {"Authorization": f"Bearer {login.json()['access_token']}"}
    incidencia = cliente.post("/api/incidencias/", headers=token, json={
        "codigo_maquina": maquina, "descripcion": "Incidencia del usuario nuevo", "turno": "tarde",
    })
    assert incidencia.status_code == 201
    assert incidencia.json()["usuario_reportante_id"] == usuario_id
    reparar = {"incidenciaId": incidencia.json()["id"]}
    assert cliente.post("/reparaciones", headers=token, json=reparar).status_code == 403

    actualizado = cliente.patch(ruta, headers=gerencia, json={
        "nombre": "Empleado editado", "email": f"{prefijo}-editado@example.test", "rol": "mantenimiento",
    })
    assert actualizado.status_code == 200
    assert actualizado.json()["id"] == usuario_id
    assert cliente.get("/api/auth/me", headers=token).json()["rol"] == "mantenimiento"
    assert cliente.post("/reparaciones", headers=token, json=reparar).status_code == 201

    assert cliente.patch(f"{ruta}/estado", headers=gerencia, json={"activo": False}).status_code == 200
    assert cliente.get("/api/auth/me", headers=token).status_code == 401
    assert ingresar(cliente, inicial["password"]).status_code == 401
    assert cliente.patch(f"{ruta}/estado", headers=gerencia, json={"activo": True}).status_code == 200
    assert cliente.get("/api/auth/me", headers=token).status_code == 401
    login = ingresar(cliente, inicial["password"])
    assert login.status_code == 200
    reactivado = {"Authorization": f"Bearer {login.json()['access_token']}"}
    password = "Restablecida de prueba"
    respuesta = cliente.patch(f"{ruta}/contrasena", headers=gerencia, json={"password": password})
    assert respuesta.status_code == 200
    assert set(respuesta.json()) == set(datos)
    assert cliente.get("/api/auth/me", headers=reactivado).status_code == 401
    assert ingresar(cliente, inicial["password"]).status_code == 401
    assert ingresar(cliente, password).status_code == 200

    with Session(engine) as db:
        usuario = db.get(Usuario, usuario_id)
        guardada = db.get(Incidencia, incidencia.json()["id"])
        assert (usuario.legajo, usuario.nombre, usuario.version_sesion) == ("71001", "Empleado editado", 2)
        assert usuario.password_hash != password and verify_password(password, usuario.password_hash)
        assert guardada.usuario_reportante_id == usuario.id


def test_filtros_duplicados_y_validacion_sin_credenciales(gestion):
    cliente, roles, _, prefijo, _ = gestion
    headers = roles["gerencia"]
    alta = cliente.post("/api/usuarios", headers=headers, json=datos_alta(prefijo))
    assert alta.status_code == 201
    assert cliente.post("/api/usuarios", headers=headers, json=datos_alta(
        prefijo, email=f"{prefijo}-duplicado@example.test",
    )).status_code == 409
    assert cliente.post("/api/usuarios", headers=headers, json=datos_alta(
        prefijo, legajo="71002", email=f"{prefijo}-nuevo@EXAMPLE.TEST",
    )).status_code == 409
    filtrados = cliente.get("/api/usuarios", headers=headers, params={
        "q": "empleado de ensayo", "rol": "operario", "activo": True,
    })
    assert filtrados.json() == [alta.json()]
    assert cliente.get("/api/usuarios", headers=headers, params={"q": "71001", "activo": False}).json() == []
    assert cliente.get("/api/usuarios", headers=headers, params={"q": "%"}).json() == []
    assert cliente.get("/api/usuarios", headers=headers, params={"q": "71001"}).json() == [alta.json()]

    secreto = "dato-de-prueba-que-no-se-refleja"
    invalido = cliente.post("/api/usuarios", headers=headers, json=datos_alta(
        prefijo, legajo="X", password={"valor": secreto},
    ))
    assert invalido.status_code == 422
    assert secreto not in invalido.text and '"input"' not in invalido.text
    login = ingresar(cliente, {"valor": secreto})
    assert login.status_code == 422 and secreto not in login.text


@pytest.mark.parametrize("rol", [None, "operario", "mantenimiento", "encargado"])
def test_permisos_de_usuarios_y_ausencia_de_mutaciones(gestion, rol):
    cliente, roles, ids, prefijo, _ = gestion
    headers = None if rol is None else roles[rol]
    esperado = 401 if rol is None else 403
    ruta = f"/api/usuarios/{ids[0]}"
    assert cliente.get("/api/usuarios", headers=headers).status_code == esperado
    assert cliente.post("/api/usuarios", headers=headers, json=datos_alta(prefijo)).status_code == esperado
    assert cliente.patch(ruta, headers=headers, json={"nombre": "Cambiar nombre"}).status_code == esperado
    assert cliente.patch(f"{ruta}/estado", headers=headers, json={"activo": False}).status_code == esperado
    assert cliente.patch(f"{ruta}/contrasena", headers=headers, json={"password": "Otro valor"}).status_code == esperado

    with Session(engine) as db:
        assert db.exec(select(Usuario.id).where(Usuario.legajo == "71001")).first() is None
        usuario = db.get(Usuario, ids[0])
        assert (usuario.nombre, usuario.activo, usuario.password_hash) == ("operario", True, "prueba-jwt")


def test_gerencia_propia_y_dos_cambios_concurrentes(gestion):
    cliente, roles, ids, prefijo, _ = gestion
    gerencia = roles["gerencia"]
    id_a, id_b = ids[-2:]
    assert cliente.patch(f"/api/usuarios/{id_a}/estado", headers=gerencia, json={"activo": False}).status_code == 409
    assert cliente.patch(f"/api/usuarios/{id_a}", headers=gerencia, json={"rol": "operario"}).status_code == 409

    inicio = Barrier(2)

    def intentar(rol, objetivo):
        inicio.wait(timeout=10)
        return cliente.patch(f"/api/usuarios/{objetivo}", headers=roles[rol], json={"rol": "operario"}).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        a = pool.submit(intentar, "gerencia", id_b)
        b = pool.submit(intentar, "otra_gerencia", id_a)
        assert sorted([a.result(timeout=15), b.result(timeout=15)]) == [200, 403]

    with Session(engine) as db:
        restante = db.exec(select(Usuario).where(
            Usuario.email.startswith(prefijo), Usuario.rol == RolUsuario.GERENCIA, Usuario.activo,
        )).one()
        headers = {"Authorization": f"Bearer {crear_token(restante.id)}"}
        assert cliente.patch(f"/api/usuarios/{restante.id}/estado", headers=headers, json={"activo": False}).status_code == 409


def test_gerencia_sin_escrituras_del_negocio(gestion):
    cliente, roles, _, _, maquina = gestion
    headers = roles["gerencia"]
    operaciones = [
        ("POST", "/api/maquinas", {"codigo": "OTRA", "tag": "T", "nombre": "Nueva", "tipo": "Bomba"}),
        ("PUT", f"/api/maquinas/{maquina}/repuestos", {"repuestos_existentes": ["REP"]}),
        ("POST", "/api/incidencias/", {"codigo_maquina": maquina, "descripcion": "Incidencia de ensayo", "turno": "tarde"}),
        ("PATCH", "/api/incidencias/1/estado", {"estado": "resuelta"}),
        ("POST", "/reparaciones", {"incidenciaId": 1}),
        ("POST", "/reparaciones/1/usos", {"codigoRepuesto": "REP", "cantidad": 1}),
        ("POST", "/reservas", {"mantenimientoPreventivoId": 1, "codigoRepuesto": "REP", "cantidad": 1, "motivo": "Prueba"}),
        ("POST", "/reservas/1/liberar", {}),
        ("POST", "/compras/solicitudes", {"codigoRepuesto": "REP", "cantidadSolicitada": 1, "motivo": "Prueba"}),
        ("POST", "/compras/pedidos", {"solicitudesIds": [1], "urgencia": "normal"}),
        ("POST", "/pedidos/1/recepciones", {"codigoRepuesto": "REP", "cantidadRecibida": 1, "ubicacion": {"codigo": "EST"}}),
        ("POST", "/api/mantenimientos-preventivos", {"codigoMaquina": maquina, "descripcion": "Ensayo", "fechaProgramada": "2026-12-11"}),
    ]
    for metodo, ruta, datos in operaciones:
        respuesta = cliente.request(metodo, ruta, headers=headers, json=datos)
        assert respuesta.status_code == 403, (ruta, respuesta.status_code, respuesta.text)
    assert cliente.get("/gerencia/estadisticas", headers=headers).status_code == 200

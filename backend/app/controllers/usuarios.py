from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy import func, or_, text
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.auth_dependencies import error_sesion_invalida, requiere_roles
from app.database import get_session
from app.models.usuario import RolUsuario, Usuario
from app.schemas.usuarios import (
    ContrasenaUsuario,
    UsuarioCrear,
    UsuarioEditar,
    UsuarioEstado,
    UsuarioPublico,
)
from app.security import hash_password
from app.validacion import RutaSinEntradaSensible


router = APIRouter(
    prefix="/api/usuarios", tags=["Gestión de usuarios"], route_class=RutaSinEntradaSensible,
)
Gerencia = Annotated[Usuario, Depends(requiere_roles(RolUsuario.GERENCIA))]
Sesion = Annotated[Session, Depends(get_session)]
IdUsuario = Annotated[int, Path(gt=0)]


def autorizar_escritura(session: Session, actor: Usuario) -> None:
    # Las lecturas siguen disponibles. Las escrituras de usuarios quedan serializadas
    # para evaluar el permiso vigente incluso cuando dos gerentes se cambian de rol.
    session.execute(text("LOCK TABLE usuarios IN SHARE ROW EXCLUSIVE MODE"))
    vigente = session.get(Usuario, actor.id)
    if vigente is None or not vigente.activo or vigente.version_sesion != actor.version_sesion:
        raise error_sesion_invalida()
    if vigente.rol != RolUsuario.GERENCIA:
        raise HTTPException(status_code=403, detail="Solo Gerencia puede administrar usuarios.")


def buscar_para_editar(session: Session, actor: Usuario, usuario_id: int) -> Usuario:
    autorizar_escritura(session, actor)
    usuario = session.get(Usuario, usuario_id)
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado.")
    return usuario


def comprobar_correo(session: Session, email: str, usuario_id: int | None = None) -> None:
    consulta = select(Usuario.id).where(func.lower(Usuario.email) == email.lower())
    if usuario_id is not None:
        consulta = consulta.where(Usuario.id != usuario_id)
    if session.exec(consulta.limit(1)).first() is not None:
        raise HTTPException(status_code=409, detail="El correo ya está en uso.")


def guardar(session: Session, usuario: Usuario) -> UsuarioPublico:
    try:
        session.flush()
        salida = UsuarioPublico.model_validate(usuario)
        session.commit()
    except IntegrityError as error:
        session.rollback()
        restriccion = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
        if restriccion == "ix_usuarios_legajo":
            raise HTTPException(status_code=409, detail="El legajo ya está en uso.") from None
        if restriccion == "ix_usuarios_email":
            raise HTTPException(status_code=409, detail="El correo ya está en uso.") from None
        raise
    return salida


@router.get("", response_model=list[UsuarioPublico])
def listar_usuarios(
    session: Sesion,
    _actor: Gerencia,
    q: Annotated[str, Query(max_length=120)] = "",
    rol: RolUsuario | None = None,
    activo: bool | None = None,
):
    consulta = select(Usuario)
    if texto := q.strip():
        consulta = consulta.where(or_(
            Usuario.legajo.icontains(texto, autoescape=True),
            Usuario.nombre.icontains(texto, autoescape=True),
        ))
    if rol is not None:
        consulta = consulta.where(Usuario.rol == rol)
    if activo is not None:
        consulta = consulta.where(Usuario.activo == activo)
    return session.exec(consulta.order_by(Usuario.legajo)).all()


@router.post("", response_model=UsuarioPublico, status_code=201)
def crear_usuario(datos: UsuarioCrear, session: Sesion, actor: Gerencia):
    contrasena = hash_password(datos.password.get_secret_value())
    autorizar_escritura(session, actor)
    comprobar_correo(session, datos.email)
    usuario = Usuario(
        legajo=datos.legajo,
        nombre=datos.nombre,
        email=datos.email,
        rol=datos.rol,
        password_hash=contrasena,
    )
    session.add(usuario)
    return guardar(session, usuario)


@router.patch("/{usuario_id}", response_model=UsuarioPublico)
def editar_usuario(usuario_id: IdUsuario, datos: UsuarioEditar, session: Sesion, actor: Gerencia):
    usuario = buscar_para_editar(session, actor, usuario_id)
    if usuario.id == actor.id and datos.rol is not None and datos.rol != RolUsuario.GERENCIA:
        raise HTTPException(status_code=409, detail="No podés quitarle el rol de Gerencia a tu propia cuenta.")
    if datos.email is not None and datos.email != usuario.email:
        comprobar_correo(session, datos.email, usuario_id)
    usuario.sqlmodel_update(datos.model_dump(exclude_unset=True))
    return guardar(session, usuario)


@router.patch("/{usuario_id}/estado", response_model=UsuarioPublico)
def cambiar_estado(usuario_id: IdUsuario, datos: UsuarioEstado, session: Sesion, actor: Gerencia):
    usuario = buscar_para_editar(session, actor, usuario_id)
    # El actor vigente siempre queda como Gerencia activa durante esta operación.
    if usuario.id == actor.id and not datos.activo:
        raise HTTPException(status_code=409, detail="No podés inhabilitar tu propia cuenta.")
    if usuario.activo and not datos.activo:
        usuario.version_sesion += 1
    usuario.activo = datos.activo
    return guardar(session, usuario)


@router.patch("/{usuario_id}/contrasena", response_model=UsuarioPublico)
def restablecer_contrasena(
    usuario_id: IdUsuario, datos: ContrasenaUsuario, session: Sesion, actor: Gerencia,
):
    contrasena = hash_password(datos.password.get_secret_value())
    usuario = buscar_para_editar(session, actor, usuario_id)
    usuario.password_hash = contrasena
    usuario.version_sesion += 1
    return guardar(session, usuario)

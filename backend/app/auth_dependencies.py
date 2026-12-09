
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session

from app.database import engine
from app.jwt_utils import verificar_token
from app.models.usuario import Usuario
from collections.abc import Callable
from app.models.usuario import RolUsuario

seguridad = HTTPBearer()


def error_sesion_invalida() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Sesión inválida, vencida o revocada",
        headers={"WWW-Authenticate": "Bearer"},
    )


def obtener_usuario_actual(
    credenciales: HTTPAuthorizationCredentials = Depends(seguridad),
) -> Usuario:
    sesion = verificar_token(credenciales.credentials)
    if sesion is None:
        raise error_sesion_invalida()
    usuario_id, version_sesion = sesion

    with Session(engine) as session:
        usuario = session.get(Usuario, usuario_id)

        if usuario is None or not usuario.activo or usuario.version_sesion != version_sesion:
            raise error_sesion_invalida()

        return usuario

def requiere_roles(*roles_permitidos: RolUsuario) -> Callable:
    """Permite el acceso solamente a determinados roles."""

    def verificar_rol(
        usuario: Usuario = Depends(obtener_usuario_actual)
    ) -> Usuario:

        if usuario.rol not in roles_permitidos:
            raise HTTPException(
                status_code=403,
                detail="No tenés permisos para realizar esta acción"
            )

        return usuario

    return verificar_rol

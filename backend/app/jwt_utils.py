
from datetime import datetime, timedelta, timezone
import os

import jwt
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

if not SECRET_KEY:
    raise RuntimeError("Falta configurar JWT_SECRET_KEY")


def crear_token(usuario_id: int, version_sesion: int = 0) -> str:
    """Genera un token para identificar a un usuario."""

    vencimiento = datetime.now(timezone.utc) + timedelta(
        minutes=EXPIRE_MINUTES
    )

    datos = {
        "sub": str(usuario_id),
        "sv": version_sesion,
        "exp": vencimiento
    }

    return jwt.encode(datos, SECRET_KEY, algorithm=ALGORITHM)


def verificar_token(token: str) -> tuple[int, int] | None:
    """Verifica un token y devuelve el ID y la versión de sesión."""

    try:
        datos = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        # Los JWT anteriores a la migración corresponden a la versión inicial.
        version = datos.get("sv", 0)
        if type(version) is not int or version < 0:
            return None
        return int(datos["sub"]), version

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        return None

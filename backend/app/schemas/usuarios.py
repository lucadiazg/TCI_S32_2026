from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    StrictBool,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.models.usuario import RolUsuario


Nombre = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Correo = Annotated[str, StringConstraints(
    strip_whitespace=True, max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$",
)]
Legajo = Annotated[str, StringConstraints(pattern=r"^[0-9]{5}$")]


class ContrasenaUsuario(BaseModel):
    model_config = ConfigDict(extra="forbid")

    password: SecretStr = Field(min_length=1, max_length=128)

    @field_validator("password")
    @classmethod
    def validar_password(cls, password: SecretStr) -> SecretStr:
        if not password.get_secret_value().strip():
            raise ValueError("Ingresá una contraseña.")
        return password


class UsuarioCrear(ContrasenaUsuario):
    legajo: Legajo
    nombre: Nombre
    email: Correo
    rol: RolUsuario


class UsuarioEditar(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: Nombre | None = None
    email: Correo | None = None
    rol: RolUsuario | None = None

    @model_validator(mode="after")
    def validar_cambios(self):
        if not self.model_fields_set or any(
            getattr(self, campo) is None for campo in self.model_fields_set
        ):
            raise ValueError("Enviá al menos un dato válido para actualizar.")
        return self


class UsuarioEstado(BaseModel):
    model_config = ConfigDict(extra="forbid")

    activo: StrictBool


class UsuarioPublico(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    legajo: str
    nombre: str
    email: str
    rol: RolUsuario
    activo: bool

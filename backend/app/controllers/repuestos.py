
from io import BytesIO
from urllib.parse import quote

import qrcode
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, HttpUrl
from sqlmodel import Session, select

from app.auth_dependencies import obtener_usuario_actual
from app.database import get_session
from app.models.stock import Repuesto
from app.repositories.maquinas import listar_maquinas_compatibles
from app.repositories.usos import buscar_repuesto

router = APIRouter(tags=["Repuestos"],dependencies=[Depends(obtener_usuario_actual)])


class UbicacionResponse(BaseModel):
    codigo: str
    descripcion: str | None = None


class MaquinaCompatibleResponse(BaseModel):
    codigo: str
    nombre: str
    tag: str


class RepuestoResponse(BaseModel):
    codigo: str
    nombre: str
    descripcion: str | None = None
    lote: str | None = None
    stockFisico: int
    stockReservado: int
    stockDisponible: int
    umbralMinimo: int
    ubicacion: UbicacionResponse | None = None
    maquinasCompatibles: list[MaquinaCompatibleResponse]


# Listar todos los repuestos existentes
@router.get("/repuestos", response_model=list[Repuesto])
def listar_repuestos(
    session: Session = Depends(get_session),
):
    return session.exec(
        select(Repuesto).order_by(Repuesto.codigo)
    ).all()

@router.get("/repuestos/{codigo}", response_model=RepuestoResponse)
def obtener_repuesto(
    codigo: str,
    session: Session = Depends(get_session),
):
    resultado = buscar_repuesto(session, codigo)

    if resultado is None:
        return JSONResponse(
            status_code=404,
            content={"mensaje": "Repuesto no encontrado"},
        )

    repuesto, ubicacion = resultado

    return {
        "codigo": repuesto.codigo,
        "nombre": repuesto.nombre,
        "descripcion": repuesto.descripcion,
        "lote": repuesto.lote,
        "stockFisico": repuesto.stock_fisico,
        "stockReservado": repuesto.stock_reservado,
        "stockDisponible": repuesto.stock_disponible,
        "umbralMinimo": repuesto.umbral_minimo,
        "maquinasCompatibles": [
            {"codigo": codigo_maquina, "nombre": nombre, "tag": tag}
            for codigo_maquina, nombre, tag in listar_maquinas_compatibles(session, codigo)
        ],
        "ubicacion": (
            {
                "codigo": ubicacion.codigo,
                "descripcion": ubicacion.descripcion,
            }
            if ubicacion else None
        ),
    }

@router.get("/repuestos/{codigo}/qr")
def generar_qr_repuesto(
    codigo: str,
    base_url: HttpUrl | None = Query(
        None,
        description="URL del frontend para el formato de etiqueta anterior",
    ),
    session: Session = Depends(get_session),
):
    # Verificar que el repuesto exista.
    resultado = buscar_repuesto(session, codigo)

    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail="Repuesto no encontrado",
        )

    contenido = codigo
    if base_url is not None:
        if any(valor is not None for valor in (base_url.username, base_url.password, base_url.query, base_url.fragment)):
            raise HTTPException(
                status_code=422,
                detail="La URL del frontend no puede incluir credenciales, consulta ni fragmento",
            )
        contenido = f"{str(base_url).rstrip('/')}/repuestos/{quote(codigo, safe='')}"

    # Generar el código QR.
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )

    qr.add_data(contenido)
    qr.make(fit=True)

    imagen = qr.make_image(
        fill_color="black",
        back_color="white",
    )

    buffer = BytesIO()
    imagen.save(buffer, format="PNG")
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="image/png",
        headers={
            "Content-Disposition": f"inline; filename*=UTF-8''qr-repuesto-{quote(codigo, safe='')}.png",
        },
    )

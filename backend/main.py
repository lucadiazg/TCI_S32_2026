
import os

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.controllers.auth import router as auth_router
from app.controllers.usuarios import router as usuarios_router
from app.controllers.incidencias import router as incidencias_router
from app.controllers.recepciones import router as recepciones_router
from app.controllers.repuestos import router as repuestos_router
from app.controllers.reparaciones import router as reparaciones_router
from app.controllers.maquinas import router as maquinas_router
from app.controllers.compras import router as compras_router
from app.controllers.reservas import router as reservas_router
from app.controllers.gerencia import router as gerencia_router
from app.controllers.preventivos import router as preventivos_router
from app.controllers.notificaciones import router as notificaciones_router
from app.services.preventivos import ConflictoPreventivo, PreventivoNoEncontrado

app = FastAPI(
    title="PharmaPlant CORE API",
    version="0.1.0",
)

origenes_frontend = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://localhost:5176",
    "http://localhost:5177",
]
if origen_frontend := os.getenv("FRONTEND_ORIGIN"):
    origenes_frontend.append(origen_frontend)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origenes_frontend,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rutas de la API
app.include_router(auth_router)
app.include_router(usuarios_router)
app.include_router(incidencias_router)
app.include_router(recepciones_router)
app.include_router(repuestos_router)
app.include_router(reparaciones_router)
app.include_router(maquinas_router)
app.include_router(compras_router)
app.include_router(reservas_router)
app.include_router(gerencia_router)
app.include_router(preventivos_router)
app.include_router(notificaciones_router)


@app.exception_handler(PreventivoNoEncontrado)
async def responder_preventivo_no_encontrado(request: Request, error: PreventivoNoEncontrado):
    return JSONResponse(status_code=404, content={"detail": str(error)})


@app.exception_handler(ConflictoPreventivo)
async def responder_conflicto_preventivo(request: Request, error: ConflictoPreventivo):
    return JSONResponse(status_code=409, content={"detail": str(error)})

@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute


class RutaSinEntradaSensible(APIRoute):
    """Conserva el error por campo sin reflejar los valores recibidos."""

    def get_route_handler(self):
        manejar = super().get_route_handler()

        async def validar(request: Request):
            try:
                return await manejar(request)
            except RequestValidationError as error:
                errores = [
                    {
                        "loc": ["body"] if item["type"] == "extra_forbidden" else item["loc"],
                        "msg": item["msg"],
                        "type": item["type"],
                    }
                    for item in error.errors()
                ]
                return JSONResponse(status_code=422, content={"detail": errores})

        return validar

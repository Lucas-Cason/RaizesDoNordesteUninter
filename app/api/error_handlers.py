from datetime import datetime
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.domain.exceptions import DomainException


def _envelope(error: str, message: str, details: list, path: str) -> dict:
    return {
        "error": error,
        "message": message,
        "details": details,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": path,
    }


def register_error_handlers(app):

    @app.exception_handler(DomainException)
    async def handle_domain_exception(request: Request, exc: DomainException):
        return JSONResponse(
            status_code=exc.http_status,
            content=_envelope(exc.error_code, exc.message, exc.details, request.url.path)
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError):
        details = [
            {"field": ".".join(str(p) for p in err["loc"][1:]), "issue": err["msg"]}
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=_envelope("REQUISICAO_INVALIDA", "Erro de validação na requisição.",
                              details, request.url.path)
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content=_envelope("ERRO_INTERNO", "Erro interno inesperado.", [], request.url.path)
        )

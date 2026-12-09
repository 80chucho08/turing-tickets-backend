class AppError(Exception):
    """Error de la aplicación con su código HTTP.

    Los servicios lanzan estos errores sin depender de FastAPI;
    un handler en main.py los convierte en respuestas JSON.
    """

    status_code: int = 400
    default_detail: str = "Solicitud inválida."

    def __init__(self, detail: str | None = None, headers: dict[str, str] | None = None):
        self.detail = detail or self.default_detail
        self.headers = headers
        super().__init__(self.detail)


class UnauthorizedError(AppError):
    status_code = 401
    default_detail = "No autenticado."

    def __init__(self, detail: str | None = None):
        # El estándar pide indicar el esquema de autenticación esperado.
        super().__init__(detail, headers={"WWW-Authenticate": "Bearer"})


class ForbiddenError(AppError):
    status_code = 403
    default_detail = "No tienes permiso para realizar esta acción."


class NotFoundError(AppError):
    status_code = 404
    default_detail = "Recurso no encontrado."


class ConflictError(AppError):
    status_code = 409
    default_detail = "El recurso ya existe."

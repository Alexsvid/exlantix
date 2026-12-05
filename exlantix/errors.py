"""Ошибки приложения."""

from __future__ import annotations


class ExlantixError(Exception):
    """Базовая ошибка."""


class AuthError(ExlantixError):
    """Не удалось авторизоваться или токен недействителен."""


class ConnectionError(ExlantixError):  # noqa: A001 - намеренно своё имя
    """Сеть или сервер недоступны."""


class ApiError(ExlantixError):
    """Сервер вернул ошибку."""

    def __init__(self, message: str, *, status: int | None = None, body: str = "") -> None:
        super().__init__(message)
        self.status = status
        self.body = body


class ConsentRequired(AuthError):
    """Hydra просит экран согласия — вход нужно завершить вручную."""

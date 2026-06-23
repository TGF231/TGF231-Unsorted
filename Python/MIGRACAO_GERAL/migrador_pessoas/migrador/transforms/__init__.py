"""Importa os módulos concretos para popular o REGISTRY ao importar o pacote."""

from .base import REGISTRY, Transform, TransformResult, get, register  # noqa: F401
from . import address, dates, documents, text  # noqa: F401  (efeito: registra)

__all__ = ["REGISTRY", "Transform", "TransformResult", "get", "register"]

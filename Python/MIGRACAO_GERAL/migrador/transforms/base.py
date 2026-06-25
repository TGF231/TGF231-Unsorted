"""Base do sistema de transformações (Strategy pattern + registry).

Cada transformação é uma classe com apply()/describe(). O registry permite que a
UI liste as opções dinamicamente e que novas transformações sejam adicionadas sem
tocar no resto do sistema (extensibilidade).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class TransformResult:
    value: Any
    needs_review: bool = False
    note: str = ""


class Transform:
    id: str = "base"
    label: str = "Transformação"

    def apply(self, value: str, row: dict[str, str]) -> TransformResult:
        raise NotImplementedError

    def describe(self) -> str:
        return self.label


# registry global preenchido pelos módulos concretos via register()
REGISTRY: dict[str, Transform] = {}


def register(transform):
    """Aceita uma instância ou uma classe de Transform. Se for classe, instancia.
    Pode ser usado como decorator (@register) sobre a classe."""
    inst = transform() if isinstance(transform, type) else transform
    REGISTRY[inst.id] = inst
    return transform


def get(transform_id: str | None) -> Transform | None:
    if not transform_id:
        return None
    return REGISTRY.get(transform_id)

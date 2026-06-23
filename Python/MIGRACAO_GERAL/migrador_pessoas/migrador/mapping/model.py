"""Modelo de mapeamento: regras origem->destino e o conceito de Layout."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class MappingRule:
    col_destino: str
    col_origem: str | None = None
    transform: str | None = None
    const: str | None = None

    @classmethod
    def from_dict(cls, d: dict) -> "MappingRule":
        return cls(
            col_destino=d["col_destino"],
            col_origem=d.get("col_origem"),
            transform=d.get("transform"),
            const=d.get("const"),
        )

    def to_dict(self) -> dict:
        return {k: v for k, v in {
            "col_destino": self.col_destino,
            "col_origem": self.col_origem,
            "transform": self.transform,
            "const": self.const,
        }.items() if v is not None}


@dataclass
class Layout:
    nome: str
    rules: list[MappingRule] = field(default_factory=list)
    fonte_assinatura: str = ""

    @classmethod
    def from_dicts(cls, nome: str, rules: list[dict], assinatura: str = "") -> "Layout":
        return cls(nome, [MappingRule.from_dict(r) for r in rules], assinatura)

    def target_columns(self) -> list[str]:
        return [r.col_destino for r in self.rules]

"""Transformações simples de texto/formato."""

from __future__ import annotations

import re

from .base import Transform, TransformResult, register


@register
class UpperStrip(Transform):
    id, label = "upper_strip", "Maiúsculas + remover espaços nas pontas"

    def apply(self, value, row):
        return TransformResult((value or "").strip().upper())


@register
class CepFormat(Transform):
    id, label = "cep_format", "Formatar CEP (DDDDD-DDD)"

    def apply(self, value, row):
        d = re.sub(r"\D", "", value or "")
        if not d:
            return TransformResult("")
        if len(d) != 8:
            return TransformResult(value, needs_review=True, note="CEP fora do padrão de 8 dígitos")
        return TransformResult(f"{d[:5]}-{d[5:]}")


@register
class PhoneDigits(Transform):
    id, label = "phone_digits", "Telefone -> apenas dígitos"

    def apply(self, value, row):
        d = re.sub(r"\D", "", value or "")
        if d and not (8 <= len(d) <= 13):
            return TransformResult(d, needs_review=True, note="quantidade de dígitos incomum")
        return TransformResult(d)


@register
class NumEnd(Transform):
    """NUM_END é '0'/vazio em ~73% dos registros. Não inventamos número:
    normalizamos '0' para vazio e deixamos em branco quando não há número real."""
    id, label = "num_end", "Número do endereço (trata '0' e vazio)"

    def apply(self, value, row):
        v = (value or "").strip()
        if v in ("", "0", "9999"):
            return TransformResult("")
        if not v.isdigit():
            return TransformResult(v, needs_review=True, note="número não-numérico")
        return TransformResult(v)


@register
class EmailClean(Transform):
    id, label = "email_clean", "Limpar/validar e-mail"

    _re = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def apply(self, value, row):
        v = (value or "").strip().lower()
        if not v:
            return TransformResult("")
        if not self._re.match(v):
            return TransformResult(v, needs_review=True, note="e-mail com formato suspeito")
        return TransformResult(v)


@register
class BloqueadoNorm(Transform):
    """BLOQUEADO -> S/N. Na origem aparece como 'False'/'True'/'0'/'1'/vazio."""
    id, label = "bloqueado_norm", "Bloqueado -> S/N"

    _sim = {"S", "SIM", "1", "TRUE", "T", "Y"}
    _nao = {"N", "NAO", "NÃO", "0", "FALSE", "F", ""}

    def apply(self, value, row):
        v = (value or "").strip().upper()
        if v in self._sim:
            return TransformResult("S")
        if v in self._nao:
            return TransformResult("N")
        return TransformResult("N", needs_review=True, note=f"valor de bloqueio incomum: {value!r}")


@register
class MapValues(Transform):
    """Mapeamento fixo opcional (ex.: códigos legados). Sem mapa, copia o valor."""
    id, label = "map_values", "Mapear valores (passa direto se sem mapa)"
    table: dict = {}

    def apply(self, value, row):
        v = (value or "").strip()
        return TransformResult(self.table.get(v, v))

"""Validação de documentos: CPF (F) e CNPJ (J), com dígito verificador."""

from __future__ import annotations

import re

from .base import Transform, TransformResult, register


def _digits(v: str) -> str:
    return re.sub(r"\D", "", v or "")


def valid_cpf(cpf: str) -> bool:
    c = _digits(cpf)
    if len(c) != 11 or c == c[0] * 11:
        return False
    for i in (9, 10):
        s = sum(int(c[n]) * ((i + 1) - n) for n in range(i))
        d = (s * 10) % 11 % 10
        if d != int(c[i]):
            return False
    return True


def valid_cnpj(cnpj: str) -> bool:
    c = _digits(cnpj)
    if len(c) != 14 or c == c[0] * 14:
        return False
    pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    pesos2 = [6] + pesos1
    for pesos, pos in ((pesos1, 12), (pesos2, 13)):
        s = sum(int(c[i]) * pesos[i] for i in range(pos))
        d = s % 11
        d = 0 if d < 2 else 11 - d
        if d != int(c[pos]):
            return False
    return True


@register
class DocValidate(Transform):
    id, label = "doc_validate", "Validar CPF/CNPJ (dígito verificador)"

    def apply(self, value, row):
        digits = _digits(value)
        if not digits:
            return TransformResult("")
        tp = (row.get("TIPOPESSOA") or "").upper()
        # F = CPF(11) · J = CNPJ(14) · P (produtor rural) = pode ser CPF ou CNPJ
        if tp == "P":
            if len(digits) == 11:
                ok = valid_cpf(digits)
            elif len(digits) == 14:
                ok = valid_cnpj(digits)
            else:
                return TransformResult(digits, needs_review=True, note="produtor: tamanho inesperado")
        elif tp == "F" or len(digits) == 11:
            ok = valid_cpf(digits)
        elif tp == "J" or len(digits) == 14:
            ok = valid_cnpj(digits)
        else:
            return TransformResult(digits, needs_review=True, note="tamanho de documento inesperado")
        if not ok:
            return TransformResult(digits, needs_review=True, note="dígito verificador inválido")
        return TransformResult(digits)

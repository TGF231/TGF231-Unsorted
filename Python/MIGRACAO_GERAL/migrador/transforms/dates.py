"""Normalização e sanidade de datas."""

from __future__ import annotations

from datetime import datetime

from dateutil import parser as dateparser

from .base import Transform, TransformResult, register


@register
class DateParse(Transform):
    id, label = "date_parse", "Normalizar data -> ISO (AAAA-MM-DD)"

    def apply(self, value, row):
        v = (value or "").strip()
        if not v:
            return TransformResult("")
        try:
            d = dateparser.parse(v, dayfirst=True)
        except (ValueError, OverflowError, TypeError):
            return TransformResult(v, needs_review=True, note="data não reconhecida")
        # nos dados existem nascimentos como 27/09/1858 — flagra ano implausível
        if d.year < 1900 or d.year > datetime.now().year:
            return TransformResult(d.date().isoformat(), needs_review=True, note="ano implausível")
        return TransformResult(d.date().isoformat())

"""Profiling de colunas — alimenta sugestões de mapeamento e flagra colunas sujas."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class ColumnProfile:
    name: str
    n_total: int
    n_filled: int
    n_unique: int
    samples: list[str]
    fill_rate: float

    @property
    def is_mostly_empty(self) -> bool:
        return self.fill_rate < 0.10


def profile_columns(df: pd.DataFrame, sample_n: int = 8) -> dict[str, ColumnProfile]:
    out: dict[str, ColumnProfile] = {}
    for col in df.columns:
        s = df[col].astype(str).str.strip()
        filled = s[s != ""]
        out[col] = ColumnProfile(
            name=col,
            n_total=len(s),
            n_filled=len(filled),
            n_unique=int(filled.nunique()),
            samples=filled.drop_duplicates().head(sample_n).tolist(),
            fill_rate=(len(filled) / len(s)) if len(s) else 0.0,
        )
    return out


def suggest_mapping(source_cols: list[str], target_cols: list[str]) -> dict[str, str]:
    """Sugestão simples por similaridade de nome (sem dependência externa).

    Útil quando o usuário carrega um arquivo cujo layout não está salvo. Pode ser
    trocado por rapidfuzz para casamento mais esperto.
    """
    def norm(s: str) -> str:
        return "".join(ch for ch in s.upper() if ch.isalnum())

    src_norm = {norm(c): c for c in source_cols}
    out: dict[str, str] = {}
    for t in target_cols:
        nt = norm(t)
        if nt in src_norm:
            out[t] = src_norm[nt]
            continue
        for ns, original in src_norm.items():
            if nt and (nt in ns or ns in nt):
                out[t] = original
                break
    return out

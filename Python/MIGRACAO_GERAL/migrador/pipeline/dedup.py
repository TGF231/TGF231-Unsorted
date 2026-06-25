"""Deduplicação de cadastros.

Compara nome, CPF, CNPJ, inscrição estadual (INSCRICAO) e RG (IDENTIDADE),
normalizando os campos. Usa union-find: dois registros entram no mesmo grupo se
compartilham QUALQUER chave forte não-vazia (transitividade — A~B e B~C => A,B,C
no mesmo grupo). Em cada grupo, escolhe o registro mais completo como sobrevivente,
preenche campos vazios a partir dos demais e combina as flags de TIPO_CADASTRO.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

import pandas as pd

# ordem de prioridade das flags de cadastro (primeira = principal)
CADASTRO_PRIORITY = ["C", "F", "T", "U", "V", "O"]


def _strip_accents(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or ""))
    return "".join(ch for ch in s if not unicodedata.combining(ch))


def norm_name(s: str) -> str:
    s = _strip_accents(s).upper()
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_doc(s: str) -> str:
    return re.sub(r"\D", "", str(s or ""))


def norm_code(s: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", _strip_accents(s).upper())


# como normalizar cada coluna usada na comparação
KEY_NORMALIZERS = {
    "RAZAO_NOME": norm_name,
    "CPF": norm_doc,
    "CNPJ": norm_doc,
    "INSCRICAO": norm_code,
    "IDENTIDADE": norm_code,
}


class _UF:
    def __init__(self, n): self.p = list(range(n))
    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb: self.p[rb] = ra


@dataclass
class DedupReport:
    total_in: int
    total_out: int
    grupos_mesclados: int
    detalhes: list[dict] = field(default_factory=list)


def _merge_cadastro(values: list[str]) -> str:
    flags: list[str] = []
    for v in values:
        for ch in str(v or "").upper():
            if ch in CADASTRO_PRIORITY and ch not in flags:
                flags.append(ch)
    flags.sort(key=CADASTRO_PRIORITY.index)
    return "".join(flags)


def _completeness(row: pd.Series) -> int:
    return int((row.astype(str).str.strip() != "").sum())


def dedup(df: pd.DataFrame, *, keys: tuple[str, ...] =
          ("CPF", "CNPJ", "INSCRICAO", "IDENTIDADE", "RAZAO_NOME"),
          match_name: bool = True, keep_code: str = "min") -> tuple[pd.DataFrame, DedupReport]:
    """Remove duplicados. `match_name=False` ignora nome (mais conservador, evita
    juntar homônimos). `keep_code='min'` faz o registro fundido manter o MENOR
    CODIGO do grupo (o importado primeiro), preservando o ID original do cliente
    quando ele vira CF; use 'survivor' para manter o código do registro mais completo."""
    use_keys = [k for k in keys if k in df.columns and (match_name or k != "RAZAO_NOME")]
    n = len(df)
    uf = _UF(n)
    idx = df.index.tolist()

    # mapa valor_normalizado -> primeira linha que o possui, por chave
    for key in use_keys:
        norm = KEY_NORMALIZERS.get(key, norm_code)
        seen: dict[str, int] = {}
        for pos, i in enumerate(idx):
            val = norm(df.at[i, key])
            if not val:
                continue
            if val in seen:
                uf.union(seen[val], pos)
            else:
                seen[val] = pos

    # agrupa
    groups: dict[int, list[int]] = {}
    for pos in range(n):
        groups.setdefault(uf.find(pos), []).append(pos)

    survivors: list[dict] = []
    merged = 0
    detalhes: list[dict] = []
    for members in groups.values():
        rows = [df.iloc[m] for m in members]
        if len(rows) > 1:
            merged += 1
        # sobrevivente = mais completo (para os dados)
        survivor = max(rows, key=_completeness).to_dict()
        # preenche vazios a partir dos demais
        for r in rows:
            for col in df.columns:
                if str(survivor.get(col, "")).strip() == "" and str(r.get(col, "")).strip() != "":
                    survivor[col] = r[col]
        # combina flags de cadastro (C + F -> CF)
        if "TIPO_CADASTRO" in df.columns:
            survivor["TIPO_CADASTRO"] = _merge_cadastro([r.get("TIPO_CADASTRO") for r in rows])
        # preserva o menor código do grupo, se solicitado
        if keep_code == "min" and "CODIGO" in df.columns:
            codes = [int(str(r.get("CODIGO"))) for r in rows
                     if str(r.get("CODIGO") or "").strip().isdigit()]
            if codes:
                survivor["CODIGO"] = min(codes)
        survivors.append(survivor)
        if len(rows) > 1:
            detalhes.append({
                "codigo_final": survivor.get("CODIGO"),
                "codigos_origem": [r.get("CODIGO") for r in rows],
                "nome": survivor.get("RAZAO_NOME"),
                "tipo_cadastro": survivor.get("TIPO_CADASTRO"),
            })

    out = pd.DataFrame(survivors, columns=df.columns)
    report = DedupReport(total_in=n, total_out=len(out),
                         grupos_mesclados=merged, detalhes=detalhes)
    return out, report

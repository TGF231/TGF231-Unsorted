"""Classificação e parsing de endereço — o miolo do problema.

Estratégia: classificar ANTES de separar. Não force estrutura onde não existe;
roteie o ambíguo e o de baixa confiança para revisão humana.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .base import Transform, TransformResult, register

# \b (limite de palavra) é essencial: sem ele "CASA 21" casa como "SA"+"21" e vira
# falso "estado + rodovia" — erro real observado nos dados.
_LOGRADOURO = (r"\b(?:RUA|R\.|AV|AVENIDA|TRAVESSA|TRAV|TV|ALAMEDA|AL\.|PRACA|PRAÇA|"
               r"LARGO|BECO|LADEIRA|VILA|VL)\b")
_RURAL = (r"\b(?:ZONA RURAL|FAZENDA|FAZ\.|SITIO|SÍTIO|CHACARA|CHÁCARA|POVOADO|"
          r"CORREGO|CÓRREGO|LINHA|ASSENTAMENTO|GLEBA|LOTEAMENTO|RETIRO)\b")
_RODOVIA = r"\b(?:ROD|RODOVIA|ESTRADA|ESTR|BR|[A-Z]{2})\s?\d{2,3}\b"   # ROD/BR 262, BA 052
_KM = r"\bKM\s?\d+(?:,\d+)?"                                           # KM 132 / KM 40,5

_CONFIANCA = {"urbano": 0.85, "rural_rodovia": 0.60, "ambiguo": 0.30, "vazio": 0.0}


def classify_address(endereco: str) -> str:
    e = (endereco or "").upper().strip()
    if not e:
        return "vazio"
    if re.search(_RURAL, e) or re.search(_RODOVIA, e) or re.search(_KM, e):
        return "rural_rodovia"
    if re.search(_LOGRADOURO, e):
        return "urbano"
    return "ambiguo"


@dataclass
class ParsedAddress:
    logradouro: str
    localidade_extra: str | None
    km: str | None
    tipo: str
    confianca: float
    bruto: str


def parse_address(endereco: str) -> ParsedAddress:
    """Separa apenas o que é seguro. A parte após a vírgula NÃO vira COMPLEMENT
    automaticamente — em "RUA LAJEDAO,POSTO DA MATA" é uma localidade. Guardamos
    em localidade_extra e deixamos o humano decidir."""
    bruto = (endereco or "").strip()
    tipo = classify_address(bruto)

    km_match = re.search(_KM, bruto, flags=re.I)
    km = km_match.group(0) if km_match else None

    # protege a vírgula decimal de KM (ex.: "KM 40,5") antes de separar localidades
    masked = re.sub(_KM, lambda m: m.group(0).replace(",", "§"), bruto, flags=re.I)
    logradouro, extra = bruto, None
    if "," in masked:
        head, tail = masked.split(",", 1)
        logradouro = head.replace("§", ",").strip()
        extra = tail.replace("§", ",").strip() or None

    conf = _CONFIANCA[tipo]
    if extra:
        conf = min(conf, 0.5)
    return ParsedAddress(logradouro, extra, km, tipo, conf, bruto)


@register
class AddressSplit(Transform):
    id, label = "address_split", "Separar endereço (logradouro / localidade / km)"

    def apply(self, value, row):
        p = parse_address(value)
        # devolve dict estruturado; o pipeline grava logradouro em ENDERECO e
        # registra localidade_extra/km/tipo no log para revisão
        payload = {
            "ENDERECO": p.logradouro,
            "_localidade_extra": p.localidade_extra,
            "_km": p.km,
            "_tipo": p.tipo,
        }
        return TransformResult(
            payload,
            needs_review=p.confianca < 0.7,
            note=f"tipo={p.tipo} conf={p.confianca:.2f}"
                 + (f" extra={p.localidade_extra!r}" if p.localidade_extra else ""),
        )

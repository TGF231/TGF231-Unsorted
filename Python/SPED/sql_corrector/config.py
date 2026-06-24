# -*- coding: utf-8 -*-
"""
config.py

Espelha, campo a campo, as variáveis declaradas no topo do script T-SQL original
(CORRIGE_ENTRADA_COMPLETO.sql). Cada atributo de ScriptConfig corresponde a uma
variável @VARIAVEL do script. Os comentários reproduzem a explicação original.
"""

from dataclasses import dataclass, asdict
from typing import List
import json


def _split_csv_codes(text: str) -> List[str]:
    """Converte '04,06' ou '04, 06' em ['04', '06'], ignorando vazios."""
    if not text:
        return []
    return [p.strip() for p in text.split(",") if p.strip() != ""]


@dataclass
class ScriptConfig:
    # ===== CONFIGURAÇÃO GERAL DO SCRIPT =====
    data_inicial: str = ""          # @DATA_INICIAL  (AAAA-MM-DD)
    data_final: str = ""            # @DATA_FINAL    (AAAA-MM-DD)
    filtro_filial: int = 0          # @FILTRO_FILIAL - sempre necessário

    # ===== NOTA CABEÇALHO =====
    tipo_movimento: str = "T"               # @TIPO_MOVIMENTO  'E'/'S'/'T'
    usar_filtro_numero_nota: bool = False   # @USAR_FILTRO_NUMERO_NOTA
    numero_nota_filtro: int = 0             # @NUMERO_NOTA_FILTRO
    usar_filtro_modelo: bool = False        # @USAR_FILTRO_MODELO
    filtro_modelo: int = 0                  # @FILTRO_MODELO
    # No script original este filtro é configurado mas NUNCA é usado em
    # nenhum WHERE (variável "morta"). Mantemos o comportamento idêntico por
    # padrão; esta opção permite ativar a aplicação real do filtro como uma
    # melhoria opcional (ver README).
    aplicar_filtro_modelo_de_fato: bool = False

    # ===== NOTA PRODUTO =====
    usar_filtro_nitem: bool = False         # @USAR_FILTRO_NITEM
    filtro_nitem: int = 0                   # @FILTRO_NITEM
    usar_filtro_cod_prod: bool = False      # @USAR_FILTRO_COD_PROD
    filtro_cod_prod: int = 0                # @FILTRO_COD_PROD
    usar_filtro_ncm: bool = False           # @USAR_FILTRO_NCM
    filtro_ncm: str = "99"                  # @FILTRO_NCM

    # ===== CFOP =====
    usar_filtro_cfop: bool = False              # @USAR_FILTRO_CFOP
    cfop_filtro: int = 0                        # @CFOP_FILTRO
    usar_filtro_cfop_original: bool = False     # @USAR_FILTRO_CFOP_ORIGINAL
    cfop_original_filtro: int = 0               # @CFOP_ORIGINAL_FILTRO
    corrigir_cfop: bool = False                 # @CORRIGIR_CFOP (ação de correção)
    cfop_destino: int = 0                       # @CFOP_DESTINO

    # ===== ICMS =====
    usar_filtro_cst_icms: bool = False      # @USAR_FILTRO_CST_ICMS
    cst_icms_filtro_csv: str = "0"          # @CST_ICMS_FILTRO (lista, separada por vírgula)
    corrigir_cst_icms: bool = False         # @CORRIGIR_CST_ICMS (ação)
    cst_icms_destino: str = "0"             # @CST_ICMS_DESTINO
    zerar_icms_normal: bool = False         # @ZERAR_ICMS_NORMAL (ação)
    zerar_icms_st: bool = False             # @ZERAR_ICMS_ST (ação)

    # ===== PIS =====
    usar_filtro_cst_pis: bool = False       # @USAR_FILTRO_CST_PIS
    cst_pis_filtro_csv: str = "04,06"       # @CST_PIS_FILTRO (lista)
    corrigir_cst_pis: bool = False          # @CORRIGIR_CST_PIS (ação)
    cst_pis_destino: str = "0"              # @CST_PIS_DESTINO
    zerar_pis: bool = False                 # @ZERAR_PIS (ação)
    usar_filtro_al_pis: bool = False        # @USAR_FILTRO_AL_PIS
    filtro_al_pis: float = 10.0             # @FILTRO_AL_PIS

    # ===== COFINS =====
    usar_filtro_cst_cofins: bool = False    # @USAR_FILTRO_CST_COFINS
    cst_cofins_filtro_csv: str = "04,06"    # @CST_COFINS_FILTRO (lista)
    corrigir_cst_cofins: bool = False       # @CORRIGIR_CST_COFINS (ação)
    cst_cofins_destino: str = "0"           # @CST_COFINS_DESTINO
    zerar_cofins: bool = False              # @ZERAR_COFINS (ação)
    usar_filtro_al_cofins: bool = False     # @USAR_FILTRO_AL_COFINS
    filtro_al_cofins: float = 10.0          # @FILTRO_AL_COFINS

    # ===== MELHORIAS DE SEGURANÇA (NÃO EXISTEM NO SCRIPT ORIGINAL) =====
    # O script original NÃO filtra @FILTRO_FILIAL nos UPDATEs de correção,
    # apenas no SELECT do relatório. Isso é arriscado em bases com múltiplas
    # filiais. Por padrão deixamos ATIVO para proteger o usuário; pode ser
    # desligado para reproduzir o comportamento exato do script original.
    filtrar_filial_na_correcao: bool = True
    # No script original a "RECALCULAR TOTAIS" sempre executa, sem condição,
    # dentro do modo correção. Mantemos como padrão ligado.
    recalcular_totais: bool = True

    # ---------- helpers ----------
    @property
    def cst_icms_filtro(self) -> List[str]:
        return _split_csv_codes(self.cst_icms_filtro_csv)

    @property
    def cst_pis_filtro(self) -> List[str]:
        return _split_csv_codes(self.cst_pis_filtro_csv)

    @property
    def cst_cofins_filtro(self) -> List[str]:
        return _split_csv_codes(self.cst_cofins_filtro_csv)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "ScriptConfig":
        valid_keys = {f for f in cls.__dataclass_fields__.keys()}
        filtered = {k: v for k, v in d.items() if k in valid_keys}
        return cls(**filtered)

    def save_to_file(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, ensure_ascii=False, indent=2)

    @classmethod
    def load_from_file(cls, path: str) -> "ScriptConfig":
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return cls.from_dict(data)

    def validate(self) -> List[str]:
        """Retorna lista de mensagens de erro (vazia se tudo ok)."""
        errors = []
        if not self.data_inicial or not self.data_final:
            errors.append("Informe a Data Inicial e a Data Final.")
        if not self.filtro_filial:
            errors.append("Informe o código da Filial (@FILTRO_FILIAL é sempre obrigatório).")
        if self.tipo_movimento not in ("E", "S", "T"):
            errors.append("Tipo de Movimento deve ser E, S ou T.")
        if self.usar_filtro_cst_icms and not self.cst_icms_filtro:
            errors.append("Filtro de CST ICMS está ativo mas nenhum código foi informado.")
        if self.usar_filtro_cst_pis and not self.cst_pis_filtro:
            errors.append("Filtro de CST PIS está ativo mas nenhum código foi informado.")
        if self.usar_filtro_cst_cofins and not self.cst_cofins_filtro:
            errors.append("Filtro de CST COFINS está ativo mas nenhum código foi informado.")
        return errors

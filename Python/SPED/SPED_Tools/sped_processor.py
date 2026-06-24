"""
sped_processor.py
=================
Lógica de transformação e recálculo sobre dados SPED, totalmente
independente da interface gráfica e do banco.

Responsabilidades
-----------------
- Converter valores no padrão brasileiro (vírgula decimal) para float.
- Recalcular PIS/COFINS dos itens C170 (base x alíquota).
- Recalcular ICMS dos itens C170 (modelo 55).
- Normalizar/validar códigos CST.
- Manter um *registro de funções compiladas* (built-ins) que podem ser
  chamadas pelos procedimentos persistidos via ``ctx.call(nome, ...)``.

Desacoplamento
--------------
SpedProcessor opera sobre objetos com a interface de ``SpedFile``
(``iter_register`` e ``SpedRecord.fields``) via duck typing. O import de
``SpedFile`` é feito apenas para checagem de tipos (TYPE_CHECKING),
portanto não há dependência circular em tempo de execução.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:  # somente para type hints; não executa em runtime
    from sped_file import SpedFile, SpedRecord


class SpedProcessor:
    """Coleção de transformações puras + registro de funções built-in."""

    def __init__(self) -> None:
        # Registro de funções "compiladas" disponíveis aos procedimentos.
        self._builtins: dict[str, Callable[..., Any]] = {}
        self._register_builtins()

    # ------------------------------------------------------------------ #
    # Conversões numéricas (padrão brasileiro)
    # ------------------------------------------------------------------ #
    @staticmethod
    def to_float(valor: str) -> float:
        """'1.234,56' -> 1234.56 ; '0,05' -> 0.05 ; '' -> 0.0.

        Não tenta converter códigos como '3.1.1' (retorna 0.0).
        """
        if valor is None:
            return 0.0
        v = valor.strip()
        if not v:
            return 0.0
        # Heurística: código de conta tem mais de um ponto e nenhuma vírgula.
        if v.count(".") > 1 and "," not in v:
            return 0.0
        v = v.replace(".", "").replace(",", ".")
        try:
            return float(v)
        except ValueError:
            return 0.0

    @staticmethod
    def to_sped_number(valor: float, casas: int = 2) -> str:
        """1234.5 -> '1234,50' (formato de gravação SPED)."""
        return f"{valor:.{casas}f}".replace(".", ",")

    # ------------------------------------------------------------------ #
    # CST
    # ------------------------------------------------------------------ #
    @staticmethod
    def normalizar_cst(cst: str, tamanho: int = 2) -> str:
        """Normaliza CST preenchendo com zeros à esquerda ('6' -> '06')."""
        c = (cst or "").strip()
        if c.isdigit():
            return c.zfill(tamanho)
        return c

    # ------------------------------------------------------------------ #
    # Recálculos
    # ------------------------------------------------------------------ #
    def recalcular_pis_cofins(
        self,
        sped: "SpedFile",
        index_map: dict[str, int] | None = None,
    ) -> dict[str, Any]:
        """Recalcula VL_PIS e VL_COFINS dos itens C170 (modelo 65).

        VL_PIS    = round(VL_BC_PIS    * ALIQ_PIS    / 100, 2)
        VL_COFINS = round(VL_BC_COFINS * ALIQ_COFINS / 100, 2)

        Retorna um relatório com a lista de divergências. NÃO altera o
        arquivo (a aplicação das correções é decisão do procedimento).
        """
        # Índices padrão do C170/Contribuições (conferidos em arquivo real).
        idx = index_map or {
            "NUM_ITEM": 2, "VL_BC_PIS": 26, "ALIQ_PIS": 27, "VL_PIS": 30,
            "VL_BC_COFINS": 32, "ALIQ_COFINS": 33, "VL_COFINS": 36,
        }
        divergencias: list[dict[str, Any]] = []
        analisados = 0

        for rec in sped.iter_register("C170"):
            analisados += 1
            bc_pis = self.to_float(rec.get(idx["VL_BC_PIS"]))
            aliq_pis = self.to_float(rec.get(idx["ALIQ_PIS"]))
            bc_cof = self.to_float(rec.get(idx["VL_BC_COFINS"]))
            aliq_cof = self.to_float(rec.get(idx["ALIQ_COFINS"]))

            vl_pis_calc = round(bc_pis * aliq_pis / 100.0, 2)
            vl_cof_calc = round(bc_cof * aliq_cof / 100.0, 2)
            vl_pis_orig = self.to_float(rec.get(idx["VL_PIS"]))
            vl_cof_orig = self.to_float(rec.get(idx["VL_COFINS"]))

            if (abs(vl_pis_calc - vl_pis_orig) > 0.01
                    or abs(vl_cof_calc - vl_cof_orig) > 0.01):
                divergencias.append({
                    "item": rec.get(idx["NUM_ITEM"]),
                    "linha": rec.line_number,
                    "vl_pis_orig": self.to_sped_number(vl_pis_orig),
                    "vl_pis_calc": self.to_sped_number(vl_pis_calc),
                    "vl_cofins_orig": self.to_sped_number(vl_cof_orig),
                    "vl_cofins_calc": self.to_sped_number(vl_cof_calc),
                })

        return {"analisados": analisados, "divergencias": divergencias,
                "index_map": idx}

    def aplicar_correcao_pis_cofins(
        self,
        sped: "SpedFile",
        index_map: dict[str, int] | None = None,
    ) -> int:
        """Aplica os valores recalculados diretamente nos registros C170.

        Retorna a quantidade de itens alterados. (Side effect: muda os
        campos em memória; persistência ocorre em ``SpedFile.save``.)
        """
        idx = index_map or {
            "VL_BC_PIS": 26, "ALIQ_PIS": 27, "VL_PIS": 30,
            "VL_BC_COFINS": 32, "ALIQ_COFINS": 33, "VL_COFINS": 36,
        }
        alterados = 0
        for rec in sped.iter_register("C170"):
            bc_pis = self.to_float(rec.get(idx["VL_BC_PIS"]))
            aliq_pis = self.to_float(rec.get(idx["ALIQ_PIS"]))
            bc_cof = self.to_float(rec.get(idx["VL_BC_COFINS"]))
            aliq_cof = self.to_float(rec.get(idx["ALIQ_COFINS"]))
            novo_pis = self.to_sped_number(round(bc_pis * aliq_pis / 100.0, 2))
            novo_cof = self.to_sped_number(round(bc_cof * aliq_cof / 100.0, 2))
            if (rec.get(idx["VL_PIS"]) != novo_pis
                    or rec.get(idx["VL_COFINS"]) != novo_cof):
                if idx["VL_PIS"] < len(rec.fields):
                    rec.fields[idx["VL_PIS"]] = novo_pis
                if idx["VL_COFINS"] < len(rec.fields):
                    rec.fields[idx["VL_COFINS"]] = novo_cof
                alterados += 1
        return alterados

    def somar_campo(self, sped: "SpedFile", register: str, index: int) -> float:
        """Soma um campo numérico em todas as ocorrências de um registro."""
        total = 0.0
        for rec in sped.iter_register(register):
            total += self.to_float(rec.get(index))
        return round(total, 2)

    # ------------------------------------------------------------------ #
    # Zerar ICMS NORMAL com filtros
    # ------------------------------------------------------------------ #
    def zerar_icms_normal(
        self,
        sped: "SpedFile",
        ind_oper: str | None = None,
        cod_mod: "str | list[str] | None" = None,
        cfops: "list[str] | None" = None,
        c170_idx: dict[str, int] | None = None,
        c100_idx: dict[str, int] | None = None,
    ) -> dict[str, Any]:
        """Zera o ICMS NORMAL (VL_BC_ICMS, ALIQ_ICMS, VL_ICMS) dos itens C170.

        O ICMS-ST (VL_BC_ICMS_ST/ALIQ_ST/VL_ICMS_ST) NÃO é tocado.

        Filtros (todos opcionais; ``None`` = não filtra):
            ind_oper : '0'/'entradas' ou '1'/'saidas' — lido do C100 (IND_OPER)
            cod_mod  : modelo do documento (ex.: '55', '65' ou lista) — do C100
            cfops    : lista de CFOPs (str) a manter no filtro — do C170 (CFOP)

        Para descobrir o C100 de cada item, percorre os registros na ordem do
        arquivo mantendo o "C100 vigente" (não depende da hierarquia montada).

        Retorna ``{analisados, alterados, itens:[...]}``. Os itens trazem os
        valores ORIGINAIS (antes da zeragem) para conferência. A alteração é
        feita em memória; persista com ``SpedFile.save``.
        """
        c170 = c170_idx or {"NUM_ITEM": 2, "CFOP": 11,
                            "VL_BC_ICMS": 13, "ALIQ_ICMS": 14, "VL_ICMS": 15}
        c100 = c100_idx or {"IND_OPER": 2, "COD_MOD": 5}

        # Normaliza os filtros.
        oper = self._norm_ind_oper(ind_oper)
        mods = self._norm_cod_mod(cod_mod)
        cfop_set = {str(c).strip() for c in cfops} if cfops else None

        itens: list[dict[str, Any]] = []
        analisados = 0
        alterados = 0
        cur_oper: str = ""
        cur_mod: str = ""

        for rec in sped.records:
            if rec.register == "C100":
                cur_oper = rec.get(c100["IND_OPER"])
                cur_mod = rec.get(c100["COD_MOD"])
                continue
            if rec.register != "C170":
                continue

            # Aplica filtros.
            if oper is not None and cur_oper != oper:
                continue
            if mods is not None and cur_mod not in mods:
                continue
            cfop_val = rec.get(c170["CFOP"])
            if cfop_set is not None and cfop_val not in cfop_set:
                continue

            analisados += 1
            vl_bc = rec.get(c170["VL_BC_ICMS"])
            aliq = rec.get(c170["ALIQ_ICMS"])
            vl_icms = rec.get(c170["VL_ICMS"])

            # Só conta como alterado se havia algo diferente de zero.
            tinha_valor = any(self.to_float(v) != 0.0
                              for v in (vl_bc, aliq, vl_icms))

            if c170["VL_BC_ICMS"] < len(rec.fields):
                rec.fields[c170["VL_BC_ICMS"]] = "0"
            if c170["ALIQ_ICMS"] < len(rec.fields):
                rec.fields[c170["ALIQ_ICMS"]] = "0"
            if c170["VL_ICMS"] < len(rec.fields):
                rec.fields[c170["VL_ICMS"]] = "0"

            if tinha_valor:
                alterados += 1
            itens.append({
                "item": rec.get(c170["NUM_ITEM"]),
                "linha": rec.line_number,
                "mov": "entrada" if cur_oper == "0" else "saida",
                "cod_mod": cur_mod,
                "cfop": cfop_val,
                "vl_bc_orig": vl_bc,
                "aliq_orig": aliq,
                "vl_icms_orig": vl_icms,
            })

        return {"analisados": analisados, "alterados": alterados, "itens": itens}

    @staticmethod
    def _norm_ind_oper(ind_oper: str | None) -> str | None:
        if ind_oper is None:
            return None
        v = str(ind_oper).strip().lower()
        if v in ("0", "entrada", "entradas"):
            return "0"
        if v in ("1", "saida", "saidas", "saída", "saídas"):
            return "1"
        return None  # valor desconhecido -> não filtra

    @staticmethod
    def _norm_cod_mod(cod_mod) -> "set[str] | None":
        if cod_mod is None:
            return None
        if isinstance(cod_mod, (list, tuple, set)):
            s = {str(c).strip() for c in cod_mod if str(c).strip()}
            return s or None
        v = str(cod_mod).strip()
        return {v} if v else None

    # ------------------------------------------------------------------ #
    # Registro de funções built-in (chamáveis pelos procedimentos)
    # ------------------------------------------------------------------ #
    def _register_builtins(self) -> None:
        self._builtins["contar_por_registro"] = self._fn_contar_por_registro
        self._builtins["recalcular_pis_cofins"] = self._fn_recalcular_pis_cofins
        self._builtins["somar_campo"] = self._fn_somar_campo
        self._builtins["zerar_icms_normal"] = self.zerar_icms_normal
        self._builtins["normalizar_cst"] = lambda cst, n=2: self.normalizar_cst(cst, n)

    def get_builtins(self) -> dict[str, Callable[..., Any]]:
        """Devolve cópia do dicionário de funções compiladas."""
        return dict(self._builtins)

    # Wrappers para expor com assinaturas amigáveis aos procedimentos.
    @staticmethod
    def _fn_contar_por_registro(sped: "SpedFile") -> dict[str, int]:
        return sped.count_by_register()

    def _fn_recalcular_pis_cofins(self, sped: "SpedFile",
                                  processor: "SpedProcessor | None" = None,
                                  index_map=None) -> dict[str, Any]:
        return (processor or self).recalcular_pis_cofins(sped, index_map)

    def _fn_somar_campo(self, sped: "SpedFile", register: str,
                        index: int) -> float:
        return self.somar_campo(sped, register, index)


if __name__ == "__main__":
    # Teste isolado contra um arquivo de exemplo, se existir.
    import glob
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from sped_file import SpedFile  # import local apenas para o teste

    proc = SpedProcessor()
    print("to_float('1.234,56') =", proc.to_float("1.234,56"))
    print("to_float('0,05')     =", proc.to_float("0,05"))
    print("to_float('3.1.1')    =", proc.to_float("3.1.1"))
    print("normalizar_cst('6')  =", proc.normalizar_cst("6"))

    for f in glob.glob("/mnt/user-data/uploads/SPED_Contrib*.txt"):
        sf = SpedFile()
        sf.load(f)
        rel = proc.recalcular_pis_cofins(sf)
        print(f"\n{os.path.basename(f)} -> itens={rel['analisados']} "
              f"divergencias={len(rel['divergencias'])}")
        for d in rel["divergencias"][:3]:
            print("  ", d)

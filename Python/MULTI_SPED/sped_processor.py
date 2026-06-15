from typing import Set, List, Dict, Tuple, Optional
from sped_model import SpedFile, SpedRecord


class SpedProcessor:
    """Contém funções de transformação e recálculo independentes"""

    @staticmethod
    def parse_comma_set(text: str) -> Set[str]:
        if not text.strip():
            return set()
        return {s.strip() for s in text.split(",") if s.strip()}

    @staticmethod
    def parse_float_set(text: str) -> Set[float]:
        if not text.strip():
            return set()
        result = set()
        for s in text.split(","):
            s = s.strip().replace(",", ".")
            try:
                result.add(float(s))
            except:
                pass
        return result

    @staticmethod
    def to_float(val: str) -> float:
        try:
            return float(val.replace(",", ".")) if val else 0.0
        except:
            return 0.0

    @classmethod
    def apply_cst_correction(
        cls, record: SpedRecord, cst_filtro: Set[str], cst_destino: str
    ) -> bool:
        """Altera CST PIS (campo 5) e CST COFINS (campo 10) se necessário. Retorna True se mudou."""
        if not cst_filtro or not cst_destino:
            return False
        fields = record.fields
        changed = False
        if fields[5] in cst_filtro:
            fields[5] = cst_destino
            changed = True
        if len(fields) > 10 and fields[10] in cst_filtro:
            fields[10] = cst_destino
            changed = True
        if changed:
            record.line = "|" + "|".join(fields) + "|"
        return changed

    @classmethod
    def apply_aliquot_correction(
        cls,
        record: SpedRecord,
        aliq_pis_filtro: Set[float],
        aliq_pis_dest: Optional[float],
        aliq_cof_filtro: Set[float],
        aliq_cof_dest: Optional[float],
    ) -> bool:
        fields = record.fields
        changed = False
        # PIS
        if aliq_pis_filtro and aliq_pis_dest is not None:
            try:
                current = cls.to_float(fields[7])
                if current in aliq_pis_filtro:
                    fields[7] = f"{aliq_pis_dest:.4f}"
                    changed = True
            except:
                pass
        # COFINS
        if aliq_cof_filtro and aliq_cof_dest is not None:
            try:
                current = cls.to_float(fields[12])
                if current in aliq_cof_filtro:
                    fields[12] = f"{aliq_cof_dest:.4f}"
                    changed = True
            except:
                pass
        if changed:
            record.line = "|" + "|".join(fields) + "|"
        return changed

    @classmethod
    def recalc_item_values(cls, record: SpedRecord) -> bool:
        """Recalcula VL_PIS e VL_COFINS com base nas bases e alíquotas atuais."""
        fields = record.fields
        changed = False
        # PIS
        try:
            bc_pis = cls.to_float(fields[6])
            aliq_pis = cls.to_float(fields[7])
            new_vl_pis = bc_pis * aliq_pis / 100.0
            if abs(new_vl_pis - cls.to_float(fields[9])) > 0.01:
                fields[9] = f"{new_vl_pis:.2f}"
                changed = True
        except:
            pass
        # COFINS
        try:
            bc_cof = cls.to_float(fields[11])
            aliq_cof = cls.to_float(fields[12])
            new_vl_cof = bc_cof * aliq_cof / 100.0
            if abs(new_vl_cof - cls.to_float(fields[14])) > 0.01:
                fields[14] = f"{new_vl_cof:.2f}"
                changed = True
        except:
            pass
        if changed:
            record.line = "|" + "|".join(fields) + "|"
        return changed

    @staticmethod
    def adjust_base_calculation(record: SpedRecord) -> bool:
        """Ajusta BC PIS/COFINS para VL_OPR - VL_ICMS (se ICMS > 0)."""
        fields = record.fields
        try:
            vl_opr = SpedProcessor.to_float(fields[16])
            vl_icms = SpedProcessor.to_float(fields[19]) if len(fields) > 19 else 0.0
            new_base = vl_opr - vl_icms if vl_icms != 0 else vl_opr
            if abs(new_base - SpedProcessor.to_float(fields[6])) > 0.01:
                fields[6] = f"{new_base:.2f}"
                fields[11] = f"{new_base:.2f}"
                # Recalcula valores PIS/COFINS
                SpedProcessor.recalc_item_values(record)
                record.line = "|" + "|".join(fields) + "|"
                return True
        except:
            pass
        return False

    # --- Recálculo de totalizadores C175 e C190 ---
    @classmethod
    def recalc_c175_for_doc(cls, sped: SpedFile, doc: Dict):
        """Regenera os registros C175 do documento a partir dos C170."""
        groups = {}
        for idx in doc["c170"]:
            rec = sped.records[idx]
            f = rec.fields
            try:
                key = (
                    f[4],
                    f[5],
                    f[10],
                    f[7],
                    f[12],
                )  # CFOP, CST_PIS, CST_COFINS, ALIQ_PIS, ALIQ_COFINS
            except IndexError:
                continue
            if key not in groups:
                groups[key] = {
                    "vl_opr": 0.0,
                    "vl_desc": 0.0,
                    "vl_bc_pis": 0.0,
                    "vl_pis": 0.0,
                    "vl_bc_cof": 0.0,
                    "vl_cof": 0.0,
                    "quant_bc_pis": 0.0,
                    "quant_bc_cof": 0.0,
                    "cod_cta": f[15] if len(f) > 15 else "",
                }
            g = groups[key]
            g["vl_opr"] += cls.to_float(f[16])
            g["vl_desc"] += cls.to_float(f[17])
            g["vl_bc_pis"] += cls.to_float(f[6])
            g["vl_pis"] += cls.to_float(f[9])
            g["vl_bc_cof"] += cls.to_float(f[11])
            g["vl_cof"] += cls.to_float(f[14])
            g["quant_bc_pis"] += cls.to_float(f[8])
            g["quant_bc_cof"] += cls.to_float(f[13])

        # Remover C175 antigos
        for idx in sorted(doc["c175"], reverse=True):
            del sped.records[idx]

        # Inserir novos após o último filho (C100 ou último C170/others)
        last_child = max(doc["c170"] + doc["others"], default=doc["c100"][0])
        new_c175 = []
        for key, vals in groups.items():
            cfop, cst_pis, cst_cof, aliq_pis, aliq_cof = key
            fields = [
                "C175",
                cst_pis,
                cst_cof,
                cfop,
                f"{vals['vl_opr']:.2f}",
                f"{vals['vl_desc']:.2f}",
                f"{vals['vl_bc_pis']:.2f}",
                aliq_pis,
                f"{vals['quant_bc_pis']:.6f}" if vals["quant_bc_pis"] != 0 else "0",
                f"{vals['vl_pis']:.2f}",
                f"{vals['vl_bc_cof']:.2f}",
                aliq_cof,
                f"{vals['quant_bc_cof']:.6f}" if vals["quant_bc_cof"] != 0 else "0",
                f"{vals['vl_cof']:.2f}",
                vals["cod_cta"],
            ]
            line = "|" + "|".join(fields) + "|"
            new_c175.append(SpedRecord(line, fields))

        # Inserir
        doc["c175"] = []
        for i, rec in enumerate(new_c175):
            pos = last_child + 1 + i
            sped.records.insert(pos, rec)
            doc["c175"].append(pos)

    @classmethod
    def recalc_c190_for_doc(cls, sped: SpedFile, doc: Dict):
        """Regenera os registros C190 do documento a partir dos C170."""
        groups = {}
        for idx in doc["c170"]:
            rec = sped.records[idx]
            f = rec.fields
            try:
                key = (
                    f[4],
                    f[5],
                    f[10],
                    f[7],
                    f[12],
                )  # CFOP, CST_PIS, CST_COFINS, ALIQ_PIS, ALIQ_COFINS
            except IndexError:
                continue
            if key not in groups:
                groups[key] = {
                    "vl_opr": 0.0,
                    "vl_desc": 0.0,
                    "vl_bc_pis": 0.0,
                    "vl_pis": 0.0,
                    "vl_bc_cof": 0.0,
                    "vl_cof": 0.0,
                    "cod_cta": f[15] if len(f) > 15 else "",
                }
            g = groups[key]
            g["vl_opr"] += cls.to_float(f[16])
            g["vl_desc"] += cls.to_float(f[17])
            g["vl_bc_pis"] += cls.to_float(f[6])
            g["vl_pis"] += cls.to_float(f[9])
            g["vl_bc_cof"] += cls.to_float(f[11])
            g["vl_cof"] += cls.to_float(f[14])

        # Remover antigos
        for idx in sorted(doc["c190"], reverse=True):
            del sped.records[idx]

        last_child = max(
            doc["c170"] + doc["c175"] + doc["others"], default=doc["c100"][0]
        )
        new_c190 = []
        for key, vals in groups.items():
            cfop, cst_pis, cst_cof, aliq_pis, aliq_cof = key
            fields = [
                "C190",
                cst_pis,
                cst_cof,
                cfop,
                f"{vals['vl_opr']:.2f}",
                f"{vals['vl_desc']:.2f}",
                f"{vals['vl_bc_pis']:.2f}",
                aliq_pis,
                f"{vals['vl_pis']:.2f}",
                f"{vals['vl_bc_cof']:.2f}",
                aliq_cof,
                f"{vals['vl_cof']:.2f}",
                vals["cod_cta"],
            ]
            line = "|" + "|".join(fields) + "|"
            new_c190.append(SpedRecord(line, fields))

        doc["c190"] = []
        for i, rec in enumerate(new_c190):
            pos = last_child + 1 + i
            sped.records.insert(pos, rec)
            doc["c190"].append(pos)

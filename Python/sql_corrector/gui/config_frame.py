# -*- coding: utf-8 -*-
"""
gui/config_frame.py

Aba "Configuração": replica, seção por seção, exatamente as variáveis e
comentários do bloco de configuração do script T-SQL original.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime

from config import ScriptConfig


def _valid_date(s: str) -> bool:
    try:
        datetime.strptime(s.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False


class ScrollableFrame(ttk.Frame):
    """Frame com barra de rolagem vertical, para caber todas as seções."""

    def __init__(self, master):
        super().__init__(master)
        canvas = tk.Canvas(self, borderwidth=0, highlightthickness=0)
        vsb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.inner = ttk.Frame(canvas)

        self.inner.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.create_window((0, 0), window=self.inner, anchor="nw")
        canvas.configure(yscrollcommand=vsb.set)

        canvas.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)


class ConfigFrame(ttk.Frame):
    def __init__(self, master, cfg: ScriptConfig):
        super().__init__(master, padding=8)
        self.cfg = cfg

        scrollable = ScrollableFrame(self)
        scrollable.pack(fill="both", expand=True)
        body = scrollable.inner

        self._vars = {}
        self._dependent_widgets = []  # (flag_var, widget)

        self._build_geral(body)
        self._build_nota_cabecalho(body)
        self._build_nota_produto(body)
        self._build_cfop(body)
        self._build_icms(body)
        self._build_pis(body)
        self._build_cofins(body)
        self._build_seguranca(body)
        self._build_buttons(body)

        self.load_from_config(cfg)

    # ------------------------------------------------------------ helpers
    def _v_str(self, key, default=""):
        var = tk.StringVar(value=default)
        self._vars[key] = var
        return var

    def _v_bool(self, key, default=False):
        var = tk.BooleanVar(value=default)
        self._vars[key] = var
        return var

    def _checked_field(self, parent, row, flag_key, label_flag, value_key, label_value,
                        width=14, comment=""):
        """Checkbox (flag) + Entry (valor), com habilitação dinâmica do Entry."""
        flag_var = self._v_bool(flag_key)
        cb = ttk.Checkbutton(parent, text=label_flag, variable=flag_var)
        cb.grid(row=row, column=0, sticky="w", padx=4, pady=3)

        ttk.Label(parent, text=label_value).grid(row=row, column=1, sticky="e", padx=(10, 4))
        value_var = self._v_str(value_key)
        ent = ttk.Entry(parent, textvariable=value_var, width=width)
        ent.grid(row=row, column=2, sticky="w")

        if comment:
            ttk.Label(parent, text=comment, foreground="#666666", wraplength=420, justify="left").grid(
                row=row, column=3, sticky="w", padx=(10, 0)
            )

        def _toggle(*_):
            ent.configure(state="normal" if flag_var.get() else "disabled")

        flag_var.trace_add("write", _toggle)
        self._dependent_widgets.append((flag_var, ent))
        _toggle()
        return flag_var, value_var

    def _section(self, parent, title):
        frm = ttk.LabelFrame(parent, text=title)
        frm.pack(fill="x", padx=6, pady=6)
        return frm

    # ------------------------------------------------------------ seções
    def _build_geral(self, body):
        frm = self._section(body, "Configuração geral do script")
        ttk.Label(frm, text="Data inicial (AAAA-MM-DD):").grid(row=0, column=0, sticky="w", padx=4, pady=3)
        ttk.Entry(frm, textvariable=self._v_str("data_inicial"), width=14).grid(row=0, column=1, sticky="w")
        ttk.Label(frm, text="Data final (AAAA-MM-DD):").grid(row=0, column=2, sticky="w", padx=(14, 4))
        ttk.Entry(frm, textvariable=self._v_str("data_final"), width=14).grid(row=0, column=3, sticky="w")

        ttk.Label(frm, text="Filial (sempre obrigatório):").grid(row=1, column=0, sticky="w", padx=4, pady=3)
        ttk.Entry(frm, textvariable=self._v_str("filtro_filial"), width=10).grid(row=1, column=1, sticky="w")

    def _build_nota_cabecalho(self, body):
        frm = self._section(body, "Nota Cabeçalho")
        ttk.Label(frm, text="Tipo de movimento:").grid(row=0, column=0, sticky="w", padx=4, pady=3)
        self._var_tipo_movimento_label = tk.StringVar(value="T - Todos")
        cb = ttk.Combobox(
            frm, textvariable=self._var_tipo_movimento_label,
            values=["E - Entrada", "S - Saída", "T - Todos"], state="readonly", width=14
        )
        cb.grid(row=0, column=1, sticky="w")
        self._tipo_movimento_combo = cb

        self._checked_field(
            frm, 1, "usar_filtro_numero_nota", "Filtrar por nº da nota/NFC-e",
            "numero_nota_filtro", "Número:"
        )
        self._checked_field(
            frm, 2, "usar_filtro_modelo", "Filtrar por modelo do documento",
            "filtro_modelo", "Modelo:",
            comment="Aviso: no script original esta variável é configurada mas NUNCA é "
                    "usada em nenhum WHERE (parece ser uma variável esquecida/sem efeito)."
        )
        ttk.Checkbutton(
            frm, text="Aplicar este filtro de fato (melhoria - não existe no script original)",
            variable=self._v_bool("aplicar_filtro_modelo_de_fato")
        ).grid(row=3, column=0, columnspan=3, sticky="w", padx=24)

    def _build_nota_produto(self, body):
        frm = self._section(body, "Nota Produto")
        self._checked_field(frm, 0, "usar_filtro_nitem", "Filtrar por nº do item",
                             "filtro_nitem", "Item:")
        self._checked_field(frm, 1, "usar_filtro_cod_prod", "Filtrar por código do produto",
                             "filtro_cod_prod", "Código:")
        self._checked_field(frm, 2, "usar_filtro_ncm", "Filtrar por NCM do produto",
                             "filtro_ncm", "NCM:", width=12)

    def _build_cfop(self, body):
        frm = self._section(body, "CFOP")
        self._checked_field(frm, 0, "usar_filtro_cfop", "Filtrar por CFOP",
                             "cfop_filtro", "CFOP:")
        self._checked_field(frm, 1, "usar_filtro_cfop_original", "Filtrar por CFOP original da nota",
                             "cfop_original_filtro", "CFOP orig.:")
        ttk.Separator(frm).grid(row=2, column=0, columnspan=4, sticky="ew", pady=4)
        self._checked_field(
            frm, 3, "corrigir_cfop", "[AÇÃO] Corrigir CFOP dos itens filtrados",
            "cfop_destino", "Novo CFOP:",
            comment="Ação aplicada somente no modo Correção."
        )

    def _build_icms(self, body):
        frm = self._section(body, "ICMS")
        self._checked_field(
            frm, 0, "usar_filtro_cst_icms", "Filtrar por CST de ICMS",
            "cst_icms_filtro_csv", "CSTs (vírgula):", width=18,
            comment="Ex.: 00,40,60  — CST 000 deve ser informado como 0/00."
        )
        ttk.Separator(frm).grid(row=1, column=0, columnspan=4, sticky="ew", pady=4)
        self._checked_field(
            frm, 2, "corrigir_cst_icms", "[AÇÃO] Corrigir CST de ICMS dos itens filtrados",
            "cst_icms_destino", "Novo CST:"
        )
        ttk.Checkbutton(
            frm, text="[AÇÃO] Zerar ICMS Normal dos itens filtrados (base/alíquota/redução/valor)",
            variable=self._v_bool("zerar_icms_normal")
        ).grid(row=3, column=0, columnspan=4, sticky="w", padx=4, pady=3)
        ttk.Checkbutton(
            frm, text="[AÇÃO] Zerar ICMS ST dos itens filtrados (base/alíquota/MVA/valor)",
            variable=self._v_bool("zerar_icms_st")
        ).grid(row=4, column=0, columnspan=4, sticky="w", padx=4, pady=3)

    def _build_pis(self, body):
        frm = self._section(body, "PIS")
        self._checked_field(
            frm, 0, "usar_filtro_cst_pis", "Filtrar por CST de PIS",
            "cst_pis_filtro_csv", "CSTs (vírgula):", width=18
        )
        self._checked_field(
            frm, 1, "usar_filtro_al_pis", "Filtrar por alíquota de PIS",
            "filtro_al_pis", "Alíquota (%):"
        )
        ttk.Separator(frm).grid(row=2, column=0, columnspan=4, sticky="ew", pady=4)
        self._checked_field(
            frm, 3, "corrigir_cst_pis", "[AÇÃO] Corrigir CST de PIS dos itens filtrados",
            "cst_pis_destino", "Novo CST:"
        )
        ttk.Checkbutton(
            frm, text="[AÇÃO] Zerar PIS dos itens filtrados (base/alíquota/valor)",
            variable=self._v_bool("zerar_pis")
        ).grid(row=4, column=0, columnspan=4, sticky="w", padx=4, pady=3)

    def _build_cofins(self, body):
        frm = self._section(body, "COFINS")
        self._checked_field(
            frm, 0, "usar_filtro_cst_cofins", "Filtrar por CST de COFINS",
            "cst_cofins_filtro_csv", "CSTs (vírgula):", width=18
        )
        self._checked_field(
            frm, 1, "usar_filtro_al_cofins", "Filtrar por alíquota de COFINS",
            "filtro_al_cofins", "Alíquota (%):"
        )
        ttk.Separator(frm).grid(row=2, column=0, columnspan=4, sticky="ew", pady=4)
        self._checked_field(
            frm, 3, "corrigir_cst_cofins", "[AÇÃO] Corrigir CST de COFINS dos itens filtrados",
            "cst_cofins_destino", "Novo CST:"
        )
        ttk.Checkbutton(
            frm, text="[AÇÃO] Zerar COFINS dos itens filtrados (base/alíquota/valor)",
            variable=self._v_bool("zerar_cofins")
        ).grid(row=4, column=0, columnspan=4, sticky="w", padx=4, pady=3)

    def _build_seguranca(self, body):
        frm = self._section(body, "Segurança da correção (melhorias — não existem no script original)")
        ttk.Checkbutton(
            frm,
            text="Filtrar também por Filial nos UPDATEs de correção",
            variable=self._v_bool("filtrar_filial_na_correcao", True)
        ).grid(row=0, column=0, sticky="w", padx=4, pady=3, columnspan=2)
        ttk.Label(
            frm,
            text="Aviso: o script T-SQL original NÃO filtra a Filial nos comandos UPDATE de "
                 "correção (somente no SELECT do relatório). Em bases com múltiplas filiais isso "
                 "pode corrigir registros de outras filiais sem querer. Recomenda-se manter "
                 "marcado. Desmarque apenas se quiser reproduzir o script original fielmente.",
            foreground="#8a4b00", wraplength=620, justify="left"
        ).grid(row=1, column=0, columnspan=2, sticky="w", padx=24)

        ttk.Checkbutton(
            frm,
            text="Recalcular totais do cabeçalho (Movimento) após a correção",
            variable=self._v_bool("recalcular_totais", True)
        ).grid(row=2, column=0, sticky="w", padx=4, pady=3, columnspan=2)
        ttk.Label(
            frm,
            text="No script original este recálculo sempre ocorre, sem condição, no modo correção.",
            foreground="#666666", wraplength=620, justify="left"
        ).grid(row=3, column=0, columnspan=2, sticky="w", padx=24)

    def _build_buttons(self, body):
        frm = ttk.Frame(body)
        frm.pack(fill="x", padx=6, pady=10)
        ttk.Button(frm, text="Salvar configuração...", command=self._on_save).pack(side="left", padx=4)
        ttk.Button(frm, text="Carregar configuração...", command=self._on_load).pack(side="left", padx=4)
        ttk.Button(frm, text="Restaurar padrões", command=self._on_reset).pack(side="left", padx=4)

    # ------------------------------------------------------------ sync
    def load_from_config(self, cfg: ScriptConfig):
        self.cfg = cfg
        for key in self._vars:
            if not hasattr(cfg, key):
                continue
            value = getattr(cfg, key)
            var = self._vars[key]
            if isinstance(var, tk.BooleanVar):
                var.set(bool(value))
            else:
                var.set(str(value))
        # tipo_movimento precisa do rótulo combinado no combobox
        label_map = {"E": "E - Entrada", "S": "S - Saída", "T": "T - Todos"}
        self._tipo_movimento_combo.set(label_map.get(cfg.tipo_movimento, "T - Todos"))

    def get_config(self):
        """Lê os widgets, atualiza self.cfg e devolve (cfg, lista_de_erros)."""
        cfg = self.cfg
        for key, var in self._vars.items():
            if not hasattr(cfg, key):
                continue
            if isinstance(var, tk.BooleanVar):
                setattr(cfg, key, bool(var.get()))
            else:
                raw = var.get()
                current = getattr(cfg, key)
                try:
                    if isinstance(current, bool):
                        setattr(cfg, key, raw.strip().lower() in ("1", "true", "s", "sim"))
                    elif isinstance(current, int):
                        setattr(cfg, key, int(raw.strip() or 0))
                    elif isinstance(current, float):
                        setattr(cfg, key, float(raw.strip().replace(",", ".") or 0))
                    else:
                        setattr(cfg, key, raw.strip())
                except ValueError:
                    setattr(cfg, key, raw)

        cfg.tipo_movimento = self._tipo_movimento_combo.get()[:1] or "T"

        errors = []
        if not _valid_date(cfg.data_inicial):
            errors.append("Data inicial inválida. Use o formato AAAA-MM-DD.")
        if not _valid_date(cfg.data_final):
            errors.append("Data final inválida. Use o formato AAAA-MM-DD.")
        errors += cfg.validate()
        return cfg, errors

    # ------------------------------------------------------------ ações
    def _on_save(self):
        cfg, errors = self.get_config()
        if errors:
            messagebox.showwarning("Configuração incompleta", "\n".join(errors))
        path = filedialog.asksaveasfilename(
            title="Salvar configuração", defaultextension=".json",
            filetypes=[("Arquivo JSON", "*.json")]
        )
        if not path:
            return
        cfg.save_to_file(path)
        messagebox.showinfo("Configuração salva", f"Configuração salva em:\n{path}")

    def _on_load(self):
        path = filedialog.askopenfilename(
            title="Carregar configuração", filetypes=[("Arquivo JSON", "*.json")]
        )
        if not path:
            return
        try:
            cfg = ScriptConfig.load_from_file(path)
        except Exception as exc:
            messagebox.showerror("Erro ao carregar", str(exc))
            return
        self.load_from_config(cfg)
        messagebox.showinfo("Configuração carregada", f"Configuração carregada de:\n{path}")

    def _on_reset(self):
        if messagebox.askyesno("Restaurar padrões", "Restaurar todos os campos para os valores padrão?"):
            self.load_from_config(ScriptConfig())

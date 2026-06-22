# -*- coding: utf-8 -*-
"""
gui/connection_frame.py

Aba "Conexão": gerenciador de conexão com o SQL Server.
Permite salvar/carregar perfis, escolher autenticação Windows ou SQL Server,
testar a conexão e conectar de fato (a conexão fica disponível para as
demais abas via ConnectionManager compartilhado).
"""

import tkinter as tk
from tkinter import ttk, messagebox

from db_connection import ConnectionManager, ConnectionProfile
from gui.threading_utils import run_in_background


class ConnectionFrame(ttk.Frame):
    def __init__(self, master, connection_manager: ConnectionManager, on_status_change=None):
        super().__init__(master, padding=12)
        self.cm = connection_manager
        self.on_status_change = on_status_change or (lambda: None)

        self.var_profile_name = tk.StringVar(value="Padrão")
        self.var_server = tk.StringVar(value="localhost")
        self.var_port = tk.StringVar(value="1433")
        self.var_database = tk.StringVar(value="ETRADE")
        self.var_driver = tk.StringVar(value="ODBC Driver 17 for SQL Server")
        self.var_auth_type = tk.StringVar(value="windows")
        self.var_username = tk.StringVar(value="")
        self.var_password = tk.StringVar(value="")
        self.var_encrypt = tk.BooleanVar(value=True)
        self.var_trust_cert = tk.BooleanVar(value=True)
        self.var_timeout = tk.StringVar(value="10")

        self._build_ui()
        self._refresh_profiles_combo()
        self._on_auth_type_change()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        # --- perfis salvos ---
        frm_profiles = ttk.LabelFrame(self, text="Perfis salvos")
        frm_profiles.pack(fill="x", pady=(0, 10))

        ttk.Label(frm_profiles, text="Perfil:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.cmb_profiles = ttk.Combobox(frm_profiles, state="readonly", width=30)
        self.cmb_profiles.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        self.cmb_profiles.bind("<<ComboboxSelected>>", self._on_profile_selected)

        ttk.Button(frm_profiles, text="Carregar", command=self._on_profile_selected).grid(
            row=0, column=2, padx=5
        )
        ttk.Button(frm_profiles, text="Excluir", command=self._on_delete_profile).grid(
            row=0, column=3, padx=5
        )

        # --- dados da conexão ---
        frm = ttk.LabelFrame(self, text="Dados da conexão")
        frm.pack(fill="x", pady=(0, 10))

        r = 0
        ttk.Label(frm, text="Nome do perfil:").grid(row=r, column=0, sticky="w", padx=5, pady=4)
        ttk.Entry(frm, textvariable=self.var_profile_name, width=30).grid(row=r, column=1, sticky="w", padx=5)

        r += 1
        ttk.Label(frm, text="Servidor:").grid(row=r, column=0, sticky="w", padx=5, pady=4)
        ttk.Entry(frm, textvariable=self.var_server, width=30).grid(row=r, column=1, sticky="w", padx=5)
        ttk.Label(frm, text="Porta:").grid(row=r, column=2, sticky="w", padx=5)
        ttk.Entry(frm, textvariable=self.var_port, width=8).grid(row=r, column=3, sticky="w", padx=5)

        r += 1
        ttk.Label(frm, text="Banco de dados:").grid(row=r, column=0, sticky="w", padx=5, pady=4)
        ttk.Entry(frm, textvariable=self.var_database, width=30).grid(row=r, column=1, sticky="w", padx=5)

        r += 1
        ttk.Label(frm, text="Driver ODBC:").grid(row=r, column=0, sticky="w", padx=5, pady=4)
        drivers = ConnectionManager.available_drivers() or [
            "ODBC Driver 18 for SQL Server",
            "ODBC Driver 17 for SQL Server",
            "SQL Server",
        ]
        self.cmb_driver = ttk.Combobox(frm, textvariable=self.var_driver, values=drivers, width=33)
        self.cmb_driver.grid(row=r, column=1, columnspan=2, sticky="w", padx=5)

        r += 1
        ttk.Label(frm, text="Autenticação:").grid(row=r, column=0, sticky="w", padx=5, pady=4)
        ttk.Radiobutton(
            frm, text="Windows (Trusted Connection)", value="windows",
            variable=self.var_auth_type, command=self._on_auth_type_change
        ).grid(row=r, column=1, sticky="w")
        r += 1
        ttk.Radiobutton(
            frm, text="SQL Server (usuário/senha)", value="sql",
            variable=self.var_auth_type, command=self._on_auth_type_change
        ).grid(row=r, column=1, sticky="w")

        r += 1
        ttk.Label(frm, text="Usuário:").grid(row=r, column=0, sticky="w", padx=5, pady=4)
        self.ent_username = ttk.Entry(frm, textvariable=self.var_username, width=30)
        self.ent_username.grid(row=r, column=1, sticky="w", padx=5)

        r += 1
        ttk.Label(frm, text="Senha:").grid(row=r, column=0, sticky="w", padx=5, pady=4)
        self.ent_password = ttk.Entry(frm, textvariable=self.var_password, width=30, show="*")
        self.ent_password.grid(row=r, column=1, sticky="w", padx=5)

        r += 1
        ttk.Checkbutton(frm, text="Encrypt (Encrypt=yes)", variable=self.var_encrypt).grid(
            row=r, column=1, sticky="w", pady=4
        )
        r += 1
        ttk.Checkbutton(
            frm, text="Confiar no certificado do servidor (TrustServerCertificate)",
            variable=self.var_trust_cert
        ).grid(row=r, column=1, sticky="w")

        r += 1
        ttk.Label(frm, text="Timeout (s):").grid(row=r, column=0, sticky="w", padx=5, pady=4)
        ttk.Entry(frm, textvariable=self.var_timeout, width=8).grid(row=r, column=1, sticky="w", padx=5)

        # --- botões de ação ---
        frm_btn = ttk.Frame(self)
        frm_btn.pack(fill="x", pady=(0, 10))
        ttk.Button(frm_btn, text="Salvar perfil", command=self._on_save_profile).pack(side="left", padx=4)
        ttk.Button(frm_btn, text="Testar conexão", command=self._on_test_connection).pack(side="left", padx=4)
        self.btn_connect = ttk.Button(frm_btn, text="Conectar", command=self._on_connect)
        self.btn_connect.pack(side="left", padx=4)
        ttk.Button(frm_btn, text="Desconectar", command=self._on_disconnect).pack(side="left", padx=4)

        # --- status ---
        frm_status = ttk.LabelFrame(self, text="Status")
        frm_status.pack(fill="both", expand=True)
        self.txt_status = tk.Text(frm_status, height=10, wrap="word", state="disabled")
        self.txt_status.pack(fill="both", expand=True, padx=5, pady=5)

        self._set_status("Nenhuma conexão ativa.\n\nDica: para usar autenticação Windows, o usuário do "
                          "Windows logado precisa ter acesso ao SQL Server.\nPara SQL Server Auth, "
                          "preencha usuário e senha.")

    # ------------------------------------------------------------ helpers
    def _set_status(self, text: str):
        self.txt_status.configure(state="normal")
        self.txt_status.delete("1.0", "end")
        self.txt_status.insert("1.0", text)
        self.txt_status.configure(state="disabled")

    def _on_auth_type_change(self):
        is_sql = self.var_auth_type.get() == "sql"
        state = "normal" if is_sql else "disabled"
        self.ent_username.configure(state=state)
        self.ent_password.configure(state=state)

    def _refresh_profiles_combo(self):
        profiles = ConnectionManager.list_profiles()
        names = [p.name for p in profiles]
        self.cmb_profiles["values"] = names
        if names:
            self.cmb_profiles.set(names[0])

    def _build_profile_from_fields(self) -> ConnectionProfile:
        try:
            port = int(self.var_port.get() or 1433)
        except ValueError:
            port = 1433
        try:
            timeout = int(self.var_timeout.get() or 10)
        except ValueError:
            timeout = 10

        profile = ConnectionProfile(
            name=self.var_profile_name.get().strip() or "Padrão",
            server=self.var_server.get().strip(),
            port=port,
            database=self.var_database.get().strip(),
            auth_type=self.var_auth_type.get(),
            username=self.var_username.get().strip(),
            encrypt=self.var_encrypt.get(),
            trust_server_certificate=self.var_trust_cert.get(),
            driver=self.var_driver.get().strip(),
            timeout=timeout,
        )
        if profile.auth_type == "sql":
            profile.set_password(self.var_password.get())
        return profile

    # ------------------------------------------------------------ ações
    def _on_profile_selected(self, event=None):
        name = self.cmb_profiles.get()
        if not name:
            return
        for p in ConnectionManager.list_profiles():
            if p.name == name:
                self.var_profile_name.set(p.name)
                self.var_server.set(p.server)
                self.var_port.set(str(p.port))
                self.var_database.set(p.database)
                self.var_driver.set(p.driver)
                self.var_auth_type.set(p.auth_type)
                self.var_username.set(p.username)
                try:
                    self.var_password.set(p.get_password())
                except Exception:
                    self.var_password.set("")
                self.var_encrypt.set(p.encrypt)
                self.var_trust_cert.set(p.trust_server_certificate)
                self.var_timeout.set(str(p.timeout))
                self._on_auth_type_change()
                self._set_status(f"Perfil '{p.name}' carregado. Clique em 'Testar conexão' ou 'Conectar'.")
                break

    def _on_save_profile(self):
        profile = self._build_profile_from_fields()
        ConnectionManager.save_profile(profile)
        self._refresh_profiles_combo()
        self.cmb_profiles.set(profile.name)
        self._set_status(
            f"Perfil '{profile.name}' salvo.\nArquivo: ~/.sql_corrector/connections.json"
        )

    def _on_delete_profile(self):
        name = self.cmb_profiles.get()
        if not name:
            return
        if messagebox.askyesno("Excluir perfil", f"Excluir o perfil '{name}'?"):
            ConnectionManager.delete_profile(name)
            self._refresh_profiles_combo()
            self._set_status(f"Perfil '{name}' excluído.")

    def _on_test_connection(self):
        profile = self._build_profile_from_fields()
        self._set_status("Testando conexão...")

        def work():
            return self.cm.test_connection(profile)

        def done(result):
            ok, message = result
            self._set_status(message)

        def err(exc, tb):
            self._set_status(f"Erro inesperado ao testar conexão:\n{exc}")

        run_in_background(self, work, done, err)

    def _on_connect(self):
        profile = self._build_profile_from_fields()
        self._set_status("Conectando...")
        self.btn_connect.configure(state="disabled")

        def work():
            self.cm.connect(profile)
            return True

        def done(_result):
            self.btn_connect.configure(state="normal")
            self._set_status(f"Conectado com sucesso!\n{self.cm.active_profile_label()}")
            self.on_status_change()

        def err(exc, tb):
            self.btn_connect.configure(state="normal")
            self._set_status(f"Falha ao conectar:\n{exc}")
            self.on_status_change()

        run_in_background(self, work, done, err)

    def _on_disconnect(self):
        self.cm.disconnect()
        self._set_status("Desconectado.")
        self.on_status_change()

"""
tests_headless.py
=================
Testes de integração SEM PyQt6 — comprovam que database, sped_file e
sped_processor são testáveis independentemente da GUI.

Reproduz a lógica que a MainWindow usa (resolução de funções, execução de
procedimentos e disparo de botões dinâmicos) com widgets "fake".

Execução:
    python tests_headless.py
    python tests_headless.py /caminho/arquivo_sped.txt
"""

from __future__ import annotations

import glob
import os
import sys

from database import Database, SPED_TYPES
from sped_file import SpedFile
from sped_processor import SpedProcessor


# --- Widgets fake (replicam só os métodos que os procedimentos usam) ------- #
class FakeCombo:
    def __init__(self, value=""):
        self._v = value
    def currentText(self):
        return self._v

class FakeText:
    def __init__(self, value=""):
        self._v = value
    def text(self):
        return self._v

class FakeCheck:
    def __init__(self, checked=False):
        self._c = checked
    def isChecked(self):
        return self._c


class FakeCtx:
    """Réplica headless de ProcedureContext (sem QWidget)."""

    def __init__(self, sped, processor, db) -> None:
        self.sped, self.processor, self.db = sped, processor, db
        self.results: list[str] = []
        self.logs: list[str] = []
        self.dynamic: list[tuple[str, str]] = []
        self.buttons: dict[str, object] = {}
        self._output_path = ""

    def call(self, name, *a, **k):
        b = self.processor.get_builtins()
        if name in b:
            return b[name](*a, **k)
        row = self.db.get_function(name)
        if not row:
            raise NameError(name)
        ns: dict = {}
        exec(compile(row["code"], f"<func:{name}>", "exec"), ns, ns)
        return ns[name](*a, **k)

    def add_text_field(self, r):
        self.dynamic.append(("text", r)); return FakeText()
    def add_checkbox(self, r):
        self.dynamic.append(("check", r)); return FakeCheck()
    def add_filter(self, r, o):
        self.dynamic.append(("filter", r)); return FakeCombo(o[0] if o else "")
    def add_button(self, r, callback):
        self.dynamic.append(("button", r)); self.buttons[r] = callback
    def get_output_path(self):
        return self._output_path
    def save_output(self):
        if self._output_path and self.sped is not None:
            self.sped.save(self._output_path); return True
        return False
    def log(self, t):
        self.logs.append(str(t))
    def show_result(self, t):
        self.results.append(str(t))


def run_procedure(db, processor, sped, name):
    row = db.get_procedure(name)
    assert row is not None, f"procedimento '{name}' inexistente"
    ctx = FakeCtx(sped, processor, db)
    ns: dict = {}
    exec(compile(row["code"], f"<proc:{name}>", "exec"), ns, ns)
    ns["executar"](ctx)
    return ctx


def main(argv):
    files = argv[1:] or sorted(glob.glob("/mnt/user-data/uploads/SPED_*.txt"))
    if not files:
        print("Nenhum arquivo informado/encontrado."); return 1

    db = Database(db_path="_headless_test.db")
    processor = SpedProcessor()
    try:
        for path in files:
            sped = SpedFile(layout_provider=db)
            sped.load(path)
            print("=" * 66)
            print(os.path.basename(path), "->", sped.type_label(),
                  f"({sped.total_records} registros)")
            print("  Empresa:", sped.header.empresa, "| versão",
                  sped.header.versao_layout)
            for p in db.list_procedures(sped.sped_type):
                ctx = run_procedure(db, processor, sped, p["name"])
                print(f"  [proc] {p['name']}: {len(ctx.dynamic)} widget(s) "
                      f"dinâmico(s), {len(ctx.logs)} log(s)")

        # Teste focado: dispara o botão do 'Zerar ICMS normal' com filtros.
        print("=" * 66)
        print("TESTE INTERATIVO — Zerar ICMS normal (Entradas + 55 + CFOP 1101)")
        icms_file = next((f for f in files if "ICMS" in f), files[0])
        sped = SpedFile(layout_provider=db); sped.load(icms_file)
        ctx = run_procedure(db, processor, sped, "Zerar ICMS normal (C170)")
        # Localiza os widgets criados e define valores de filtro.
        # (No app real isso vem da interação do usuário.)
        # Recria via execução controlada para capturar refs dos widgets:
        ns: dict = {}
        row = db.get_procedure("Zerar ICMS normal (C170)")
        exec(compile(row["code"], "<proc>", "exec"), ns, ns)

        captured = {}
        class CtxCap(FakeCtx):
            def add_filter(self, r, o):
                w = FakeCombo({"Tipo de movimento": "Entradas",
                               "Modelo do documento (COD_MOD)": "55"}.get(r, o[0]))
                captured[r] = w; self.dynamic.append(("filter", r)); return w
            def add_text_field(self, r):
                w = FakeText("1101"); captured[r] = w
                self.dynamic.append(("text", r)); return w
            def add_checkbox(self, r):
                w = FakeCheck(False); captured[r] = w
                self.dynamic.append(("check", r)); return w
        cap = CtxCap(sped, processor, db)
        ns["executar"](cap)
        cap.buttons["Aplicar (zerar ICMS normal)"]()  # dispara a ação
        print("  logs:", cap.logs[-1])
        print("  resultado (3 primeiras linhas):")
        for ln in cap.results[-1].splitlines()[:3]:
            print("   ", ln)

        print("=" * 66)
        print("OK — todos os módulos rodaram sem GUI. Tipos:", list(SPED_TYPES))
        return 0
    finally:
        db.close()
        if os.path.exists("_headless_test.db"):
            os.remove("_headless_test.db")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

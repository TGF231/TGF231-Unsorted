# -*- coding: utf-8 -*-
"""
gui/threading_utils.py

Pequeno utilitário para executar operações de banco de dados (potencialmente
lentas) em uma thread separada, sem congelar a interface Tkinter, e entregar
o resultado de volta na thread principal via widget.after(...).
"""

import threading
import traceback
from typing import Callable, Any


def run_in_background(widget, func: Callable[[], Any],
                       on_success: Callable[[Any], None],
                       on_error: Callable[[BaseException, str], None]) -> None:
    """
    Executa func() em uma thread separada. Quando terminar, agenda
    on_success(resultado) ou on_error(exececao, traceback_str) para rodar na
    thread principal da GUI (via widget.after), que é o único lugar seguro
    para atualizar widgets Tkinter.
    """

    def _worker():
        try:
            result = func()
        except BaseException as exc:  # noqa: BLE001 - queremos capturar tudo e mostrar ao usuário
            tb = traceback.format_exc()
            widget.after(0, lambda: on_error(exc, tb))
        else:
            widget.after(0, lambda: on_success(result))

    t = threading.Thread(target=_worker, daemon=True)
    t.start()

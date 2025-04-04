# Workers/MainWorker.py
from PySide6.QtCore import QObject, Signal, Slot, QTimer

class AsyncFileLoader(QObject):
    finished = Signal(list)
    progress = Signal(int)
    error = Signal(str)

    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path
        self._cancelled = False

    @Slot()
    def start_loading(self):
        try:
            registros = []
            with open(self.file_path, 'r', encoding='latin-1') as file:
                lines = file.readlines()
                total = len(lines)
                for i, line in enumerate(lines):
                    if self._cancelled:
                        return
                    line = line.strip()
                    if line:
                        registros.append(line.split('|')[1:-1])
                        # Atualiza progresso (por exemplo, até 40% do progresso total)
                        self.progress.emit(int((i/total)*40))
            self.finished.emit(registros)
        except Exception as e:
            self.error.emit(str(e))

class AsyncUIBuilder(QObject):
    progress = Signal(int)
    finished = Signal()
    item_ready = Signal(object)
    error = Signal(str)

    def __init__(self, hierarchy):
        super().__init__()
        self.hierarchy = hierarchy
        self._current_index = 0
        # Total de itens para atualizar o progresso (C100 + seus filhos)
        self._total_items = sum(1 + len(c100.children) for c100 in hierarchy)

    @Slot()
    def start_building(self):
        QTimer.singleShot(0, self._process_next_item)

    def _process_next_item(self):
        try:
            if self._current_index >= len(self.hierarchy):
                self.finished.emit()
                return

            c100 = self.hierarchy[self._current_index]
            self.item_ready.emit(c100)
            # Progresso entre 40% e 100%
            progress = 40 + int((self._current_index / len(self.hierarchy)) * 60)
            self.progress.emit(progress)
            self._current_index += 1
            QTimer.singleShot(0, self.start_building)
        except Exception as e:
            self.error.emit(str(e))

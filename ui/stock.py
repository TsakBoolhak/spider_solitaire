
from PySide6.QtCore import Qt, Signal
from PySide6.QtSvgWidgets import QSvgWidget


class StockWidget(QSvgWidget):
    clicked = Signal()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            event.accept()
            return

        super().mousePressEvent(event)

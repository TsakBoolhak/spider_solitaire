from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter

from spider import Card
from ui.card_assets import CardAssets


class CardWidget(QWidget):
    CARD_WIDTH = 90
    CARD_HEIGHT = 130

    drag_started = Signal(object, object)
    drag_moved = Signal(object, object)
    drag_finished = Signal(object, object)

    def __init__(self, card: Card, assets: CardAssets):
        super().__init__()

        self.card = card
        self.displayed_shown = None
        self.assets = assets

        self.setFixedSize(self.CARD_WIDTH, self.CARD_HEIGHT)

        self.refresh()

    def refresh(self) -> None:
        if self.card.shown:
            path = self.assets.get_front_path(self.card)
        else:
            path = self.assets.get_back_path()

        self.renderer = self.assets.get_renderer(path)
        self.displayed_shown = self.card.shown
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        self.renderer.render(painter)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_started.emit(self, event.globalPosition().toPoint())
            event.accept()
            return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self.drag_moved.emit(self, event.globalPosition().toPoint())
            event.accept()
            return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_finished.emit(self, event.globalPosition().toPoint())
            event.accept()
            return

        super().mouseReleaseEvent(event)
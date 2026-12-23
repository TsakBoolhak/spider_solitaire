from PySide6.QtWidgets import QWidget
from PySide6.QtCore import QSize

from spider import Card
from ui.card import CardWidget
from ui.card_assets import CardAssets
from ui.empty_slot import EmptySlot


class ColumnWidget(QWidget):
    HIDDEN_CARD_OFFSET = 12
    SHOWN_CARD_OFFSET = 25

    def __init__(self, assets: CardAssets):
        super().__init__()

        self.assets = assets
        self.cards = []
        self.card_widgets = []
        self.empty_slot = None

        self.set_card_widgets([], [])

    def set_card_widgets(self, cards: list[Card], widgets: list[CardWidget]):
        self.cards = cards
        self.card_widgets = widgets

        if not cards:
            if self.empty_slot is None:
                self.empty_slot = EmptySlot(self)

            self.empty_slot.show()
        else:
            if self.empty_slot is not None:
                self.empty_slot.hide()
                self.empty_slot.deleteLater()
                self.empty_slot = None

        offsets = self.get_card_offsets(cards)

        for widget, y in zip(widgets, offsets):
            if widget.parent() is not self:
                widget.setParent(self)

            widget.move(0, y)
            widget.show()

        self.updateGeometry()

    def sizeHint(self):
        if not self.cards:
            return QSize(CardWidget.CARD_WIDTH, CardWidget.CARD_HEIGHT)

        offsets = self.get_card_offsets(self.cards)
        height = offsets[-1] + CardWidget.CARD_HEIGHT

        return QSize(CardWidget.CARD_WIDTH, height)
        
    def update_empty_slot(self):
        if not self.cards and self.empty_slot is not None:
            self.empty_slot.show()
        elif self.cards and self.empty_slot is not None:
            self.empty_slot.hide()

    @classmethod
    def get_card_offsets(cls, cards):
        offsets = []
        y = 0

        for index, card in enumerate(cards):
            offsets.append(y)

            if index < len(cards) - 1:
                if card.shown:
                    y += cls.SHOWN_CARD_OFFSET
                else:
                    y += cls.HIDDEN_CARD_OFFSET

        return offsets
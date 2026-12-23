from PySide6.QtCore import Qt, Signal, QPoint
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QWidget,
    QGridLayout,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QGraphicsOpacityEffect,
)
from PySide6.QtGui import QColor

from spider import Spider, Rank
from ui.card import CardWidget
from ui.card_assets import CardAssets
from ui.stock import StockWidget
from ui.column import ColumnWidget
from ui.stack import HorizontalStack
from ui.empty_slot import EmptySlot

class Board(QWidget):
    game_updated = Signal()
    def __init__(self, spider_game: Spider, assets: CardAssets):
        super().__init__()

        self.setAutoFillBackground(True)

        palette = self.palette()
        palette.setColor(self.backgroundRole(), QColor("#168A35"))
        self.setPalette(palette)

        self.spider_game = spider_game
        self.assets = assets
        self.column_widgets = []
        self.card_widgets = {}

        self.drag_preview = None
        self.drag_source_widget = None
        self.dragged_widgets = []
        self.drag_offset = None

        self.drag_from_column = None
        self.drag_from_card = None

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 12, 20, 12)

        # Game columns
        columns_layout = QGridLayout()
        columns_layout.setContentsMargins(0, 0, 0, 0)
        columns_layout.setSpacing(8)


        for column_index, column in enumerate(spider_game.columns):
            column_widget = ColumnWidget(assets)

            for card_widget in column_widget.card_widgets:
                card_widget.drag_started.connect(self.on_drag_started)
                card_widget.drag_moved.connect(self.on_drag_moved)
                card_widget.drag_finished.connect(self.on_drag_finished)

            self.column_widgets.append(column_widget)
            columns_layout.addWidget(column_widget, 0, column_index)
            columns_layout.setColumnStretch(column_index, 1)

        main_layout.addLayout(columns_layout, 1)

        # Bottom area
        bottom_layout = QGridLayout()
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        bottom_layout.setColumnStretch(0, 1)
        bottom_layout.setColumnStretch(1, 1)
        bottom_layout.setColumnStretch(2, 1)

        # Completed suits (left)
        self.completed_widget = QWidget()

        bottom_layout.addWidget(
            self.completed_widget,
            0,
            0,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
        )

        # Score and moves (center)
        info_layout = QVBoxLayout()

        self.score_label = QLabel()
        self.moves_label = QLabel()

        self.score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.moves_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        info_layout.addWidget(self.score_label)
        info_layout.addWidget(self.moves_label)

        info_widget = QWidget()
        info_widget.setLayout(info_layout)
        info_widget.setMinimumSize(300, 150)

        info_layout.setContentsMargins(15, 10, 15, 10)
        info_layout.setSpacing(8)
        info_widget.setStyleSheet("""
            background-color: #008000;
            color: white;
        """)
        bottom_layout.addWidget(
            info_widget,
            0,
            1,
            Qt.AlignmentFlag.AlignCenter,
        )

        # Stock (right)
        self.stock_widget = QWidget()

        bottom_layout.addWidget(
            self.stock_widget,
            0,
            2,
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )

        main_layout.addLayout(bottom_layout)

        self.refresh()

    def get_or_create_card_widget(self, card):
        if card not in self.card_widgets:
            card_widget = CardWidget(card, self.assets)

            card_widget.drag_started.connect(self.on_drag_started)
            card_widget.drag_moved.connect(self.on_drag_moved)
            card_widget.drag_finished.connect(self.on_drag_finished)

            self.card_widgets[card] = card_widget

        else:
            card_widget = self.card_widgets[card]

            if card_widget.displayed_shown != card.shown:
                card_widget.refresh()

        return card_widget

    def get_card_position(self, card_widget):
        for column_index, column_widget in enumerate(self.column_widgets):
            for card_index, widget in enumerate(column_widget.card_widgets):
                if widget is card_widget:
                    return column_index, card_index

        return None

    def get_column_at(self, global_pos):
        board_pos = self.mapFromGlobal(global_pos)

        closest_column = None
        smallest_distance = float("inf")

        for column_index, column_widget in enumerate(self.column_widgets):
            card_center = column_widget.mapTo(
                self,
                QPoint(CardWidget.CARD_WIDTH // 2, 0)
            )

            distance = abs(board_pos.x() - card_center.x())

            if distance < smallest_distance:
                smallest_distance = distance
                closest_column = column_index

        return closest_column

    def refresh(self):
        # Collect all cards currently present on the board
        current_cards = [
            card
            for column in self.spider_game.columns
            for card in column.cards
        ]

        current_cards_set = set(current_cards)

        # Remove widgets belonging to cards no longer on the board
        for card in list(self.card_widgets):
            if card not in current_cards_set:
                widget = self.card_widgets.pop(card)
                widget.hide()
                widget.deleteLater()

        # Update each column using existing widgets
        for column_widget, column in zip(
            self.column_widgets,
            self.spider_game.columns
        ):
            widgets = [
                self.get_or_create_card_widget(card)
                for card in column.cards
            ]

            column_widget.set_card_widgets(column.cards, widgets)

        # Refresh completed suits
        for widget in self.completed_widget.findChildren(QSvgWidget):
            widget.hide()
            widget.deleteLater()

        completed_suits = self.spider_game.completed_suits
        offsets = HorizontalStack.get_card_offsets(len(completed_suits))

        if offsets:
            width = offsets[-1] + CardWidget.CARD_WIDTH
        else:
            width = 0

        self.completed_widget.setFixedSize(width, CardWidget.CARD_HEIGHT)

        for suit, x in zip(completed_suits, offsets):
            king_widget = QSvgWidget(self.completed_widget)
            king_widget.setFixedSize(CardWidget.CARD_WIDTH, CardWidget.CARD_HEIGHT)
            king_widget.load(str(self.assets.get_card_path(Rank.KING, suit)))
            king_widget.move(x, 0)
            king_widget.show()

        # Refresh stock
        for widget in self.stock_widget.findChildren(StockWidget):
            widget.hide()
            widget.deleteLater()

        remaining_deals = len(self.spider_game.deck.cards) // 10
        offsets = HorizontalStack.get_card_offsets(remaining_deals, reverse=True)

        if offsets:
            width = offsets[0] + CardWidget.CARD_WIDTH
        else:
            width = 0

        self.stock_widget.setFixedSize(width, CardWidget.CARD_HEIGHT)

        for x in offsets:
            stock_widget = StockWidget(self.stock_widget)
            stock_widget.setFixedSize(CardWidget.CARD_WIDTH, CardWidget.CARD_HEIGHT)
            stock_widget.load(str(self.assets.get_back_path()))
            stock_widget.clicked.connect(self.on_stock_clicked)
            stock_widget.move(x, 0)
            stock_widget.show()

        # Refresh game information
        self.score_label.setText(f"Score: {self.spider_game.get_score()}")
        self.moves_label.setText(f"Moves: {self.spider_game.turn}")

    def on_drag_started(self, card_widget, global_pos):
        position = self.get_card_position(card_widget)

        if position is None:
            return

        column_index, card_index = position

        column = self.spider_game.columns[column_index].cards

        if not Spider.is_selectable(column, card_index):
            return

        if card_index == 0:
            column_widget = self.column_widgets[column_index]
            if column_widget.empty_slot is None:
                column_widget.empty_slot = EmptySlot(column_widget)
            column_widget.empty_slot.show()

        self.drag_from_column = column_index
        self.drag_from_card = card_index
        


        # Retrieve the selected sequence
        selected_cards = column[card_index:]

        # Create the temporary preview
        self.drag_preview = QWidget(self)

        offsets = ColumnWidget.get_card_offsets(selected_cards)

        for card, y in zip(selected_cards, offsets):
            preview_card = CardWidget(card, self.assets)
            preview_card.setParent(self.drag_preview)
            preview_card.move(0, y)
            preview_card.show()

        preview_height = offsets[-1] + CardWidget.CARD_HEIGHT

        self.drag_preview.setFixedSize(
            CardWidget.CARD_WIDTH,
            preview_height,
        )

        # Calculate cursor offset
        card_top_left = card_widget.mapToGlobal(
            card_widget.rect().topLeft()
        )
        self.drag_offset = global_pos - card_top_left

        # Make original widgets transparent
        column_widget = self.column_widgets[column_index]

        for widget in column_widget.card_widgets[card_index:]:
            opacity_effect = QGraphicsOpacityEffect(widget)
            opacity_effect.setOpacity(0.0)

            widget.setGraphicsEffect(opacity_effect)
            self.dragged_widgets.append(widget)

        self.drag_source_widget = card_widget

        # Position and display preview
        preview_pos = self.mapFromGlobal(global_pos) - self.drag_offset

        self.drag_preview.move(preview_pos)
        self.drag_preview.show()
        self.drag_preview.raise_()
    
    def on_drag_moved(self, card_widget, global_pos):
        if self.drag_preview is None:
            return

        if card_widget is not self.drag_source_widget:
            return

        preview_pos = self.mapFromGlobal(global_pos) - self.drag_offset

        self.drag_preview.move(preview_pos)

    def clear_drag_preview(self, restore_originals=True):
        if self.drag_preview is not None:
            self.drag_preview.hide()
            self.drag_preview.deleteLater()
            self.drag_preview = None

        for widget in self.dragged_widgets:
            widget.setGraphicsEffect(None)
        if restore_originals:

            if self.drag_from_column is not None:
                column_widget = self.column_widgets[self.drag_from_column]
                column_widget.update_empty_slot()

        self.dragged_widgets.clear()
        self.drag_source_widget = None
        self.drag_offset = None
        self.drag_from_column = None
        self.drag_from_card = None
    
    def on_drag_finished(self, card_widget, global_pos):
        if card_widget is not self.drag_source_widget:
            return

        preview_center = self.drag_preview.mapToGlobal(
            QPoint(self.drag_preview.width() // 2, 0)
        )

        destination = self.get_column_at(preview_center)

        from_column = self.drag_from_column
        from_card = self.drag_from_card

        if destination is None:
            self.clear_drag_preview()
            return

        if self.spider_game.move_card(
            from_column,
            from_card,
            destination,
        ):
            self.clear_drag_preview(restore_originals=False)
            self.refresh()
            self.game_updated.emit()
        else:
            self.clear_drag_preview()

        self.drag_from_column = None
        self.drag_from_card = None

    def on_stock_clicked(self):
        if self.spider_game.deal_new_row():
            self.refresh()
            self.game_updated.emit()
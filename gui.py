import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QMessageBox,
)
from PySide6.QtGui import QAction, QActionGroup, QKeySequence, QFont

from spider import Spider, Difficulty
from ui.board import Board
from ui.card_assets import CardAssets

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Spider Solitaire")
        self.setMinimumSize(1100, 700)
        self.resize(1280, 720)

        self.spider_game = Spider(difficulty=Difficulty.EASY)
        self.assets = CardAssets()
        self.board = Board(self.spider_game, self.assets)
        self.setCentralWidget(self.board)
        self.selected_difficulty = Difficulty.EASY

        self.create_menu_bar()

        self.board.game_updated.connect(self.update_menu_state)
        self.board.game_updated.connect(self.check_victory)

        self.victory_dialog_shown = False

        self.update_menu_state()

    def create_menu_bar(self):
        menu_bar = self.menuBar()
        menu_bar.setMinimumHeight(30)

        # Game
        game_menu = menu_bar.addMenu("Game")

        new_game_action = QAction("New Game", self)
        new_game_action.triggered.connect(
            lambda checked=False: self.start_new_game()
        )
        game_menu.addAction(new_game_action)

        self.undo_action = QAction("Undo", self)
        self.undo_action.setShortcut(QKeySequence("U"))
        self.undo_action.triggered.connect(self.on_undo)
        game_menu.addAction(self.undo_action)

        game_menu.addSeparator()

        difficulty_menu = game_menu.addMenu("Difficulty")

        self.difficulty_group = QActionGroup(self)
        self.difficulty_group.setExclusive(True)
        self.difficulty_actions = {}

        difficulties = [
            ("Easy", Difficulty.EASY),
            ("Medium", Difficulty.MEDIUM),
            ("Hard", Difficulty.HARD),
        ]

        for label, difficulty in difficulties:
            action = QAction(label, self)
            action.setCheckable(True)
            action.setChecked(difficulty == self.selected_difficulty)

            action.triggered.connect(
                lambda checked=False, value=difficulty:
                    self.set_difficulty(value)
            )

            self.difficulty_group.addAction(action)
            difficulty_menu.addAction(action)
            self.difficulty_actions[difficulty] = action

        game_menu.addSeparator()

        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.close)
        game_menu.addAction(quit_action)

        # Deal!
        self.deal_action = QAction("Deal!", self)
        self.deal_action.triggered.connect(self.on_deal)
        menu_bar.addAction(self.deal_action)

        # Help (placeholder)
        help_menu = menu_bar.addMenu("Help")
        help_menu.menuAction().setEnabled(False)

    def set_difficulty(self, difficulty):
        self.selected_difficulty = difficulty


    def on_deal(self):
        if self.spider_game.deal_new_row():
            self.board.refresh()
            self.board.game_updated.emit()


    def update_menu_state(self):
        # Undo disponible uniquement si l'historique n'est pas vide.
        self.undo_action.setEnabled(bool(self.spider_game.undo_history))

        # Deal disponible uniquement si les conditions du moteur sont réunies.
        can_deal = (
            len(self.spider_game.deck.cards) >= 10
            and all(column.cards for column in self.spider_game.columns)
        )

        self.deal_action.setEnabled(can_deal)

    def on_undo(self):
        if self.spider_game.undo():
            self.board.refresh()

        self.update_menu_state()
    
    def check_victory(self):
        if not self.spider_game.is_game_won():
            return
        if self.victory_dialog_shown:
            return
        
        self.victory_dialog_shown = True
        dialog = QMessageBox(self)
        dialog.setWindowTitle("Congratulations!")
        dialog.setText("You won the game!")
        dialog.setInformativeText(
            f"Final Score : {self.spider_game.get_score()}\n"
            f"Total Moves : {self.spider_game.turn}"
        )

        new_game_button = dialog.addButton(
            "New Game",
            QMessageBox.ButtonRole.AcceptRole,
        )
        dialog.addButton(
            "Close",
            QMessageBox.ButtonRole.RejectRole,
        )

        dialog.exec()

        if dialog.clickedButton() == new_game_button:
            self.start_new_game(confirm=False)
    
    def start_new_game(self, confirm=True):
        if (
            confirm
            and self.spider_game.turn > 0
            and not self.spider_game.is_game_won()
        ):
            answer = QMessageBox.question(
                self,
                "New Game",
                "Are you sure you want to start a new game?\n"
                "Your current game will be lost.",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
    
            if answer != QMessageBox.StandardButton.Yes:
                return
    
        self.spider_game = Spider(self.selected_difficulty)
        self.board.spider_game = self.spider_game
        self.board.refresh()
        self.victory_dialog_shown = False
        self.update_menu_state()

def main():
    app = QApplication(sys.argv)

    font = app.font()
    font.setPointSize(12)
    app.setFont(font)

    window = MainWindow()
    window.show()

    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
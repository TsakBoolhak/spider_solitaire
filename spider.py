from enum import Enum
from sys import stderr

class Suit(Enum):
    HEARTS = "♥"
    DIAMONDS = "♦"
    CLUBS = "♣"
    SPADES = "♠"

class Rank(Enum):
    TWO = "2"
    THREE = "3"
    FOUR = "4"
    FIVE = "5"
    SIX = "6"
    SEVEN = "7"
    EIGHT = "8"
    NINE = "9"
    TEN = "10"
    JACK = "J"
    QUEEN = "Q"
    KING = "K"
    ACE = "A"

basic_dict_rank_values = {
    Rank.ACE: 1,
    Rank.TWO: 2,
    Rank.THREE: 3,
    Rank.FOUR: 4,
    Rank.FIVE: 5,
    Rank.SIX: 6,
    Rank.SEVEN: 7,
    Rank.EIGHT: 8,
    Rank.NINE: 9,
    Rank.TEN: 10,
    Rank.JACK: 11,
    Rank.QUEEN: 12,
    Rank.KING: 13
}

def is_inbound_index(index:int, iterable: list) -> bool:
    if index < 0 or index >= len(iterable):
        return False
    return True

class Card:
    def __init__(self, rank: Rank, suit: Suit, value: int):
        self.rank = rank
        self.suit = suit
        self.value = value
        self.shown = False

    def __str__(self):
        return f"{self.rank.value} of {self.suit.value} (Value: {self.value}, Face {'up' if self.shown else 'down'})"

class Deck:
    def __init__(self, rank_values: dict = basic_dict_rank_values, exclude_suits: list | None = None, exclude_ranks: list | None = None, exclude_cards: list | None = None, deck_count: int = 1):
        self.rank_values = rank_values
        self.cards = []
        self.build_deck(exclude_suits, exclude_ranks, exclude_cards, deck_count)

    def build_deck(self, exclude_suits: list | None = None, exclude_ranks: list | None = None, exclude_cards: list | None = None, deck_count: int = 1):
        exclude_suits = exclude_suits or []
        exclude_ranks = exclude_ranks or []
        exclude_cards = exclude_cards or []

        for _ in range(deck_count):
            for suit in Suit:
                if suit in exclude_suits:
                    continue
                for rank in Rank:
                    if rank in exclude_ranks:
                        continue
                    if (rank, suit) in exclude_cards:
                        continue
                    value = self.get_card_value(rank)
                    card = Card(rank, suit, value)
                    self.cards.append(card)

    def get_card_value(self, rank: Rank) -> int:
        return self.rank_values.get(rank, 0)

    def shuffle(self):
        import random
        random.shuffle(self.cards)

    def deal_card(self, shown: bool = False) -> Card | None:
        if self.cards:
            card = self.cards.pop()
            card.shown = shown
            return card
        return None

    def __str__(self):
        return ', '.join(str(card) for card in self.cards)

class Difficulty(Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"

dict_difficulty_values = {
    Difficulty.EASY: {"Exclude_suits": [Suit.HEARTS, Suit.DIAMONDS, Suit.CLUBS], "deck_count": 8},
    Difficulty.MEDIUM: {"Exclude_suits": [Suit.DIAMONDS, Suit.CLUBS], "deck_count": 4},
    Difficulty.HARD: {"Exclude_suits": [], "deck_count": 2}
}

class MoveSnapshot:
    def __init__(self, from_index: int, to_index: int, from_column: list[Card], to_column: list[Card]):
        self.from_index = from_index
        self.to_index = to_index

        self.from_cards = from_column.copy()
        self.to_cards = to_column.copy()

        self.shown_states = {
            card: card.shown
            for card in self.from_cards + self.to_cards
        }

    def restore(self, columns: list[Deck]):
        columns[self.from_index].cards = self.from_cards.copy()
        columns[self.to_index].cards = self.to_cards.copy()

        for card, shown in self.shown_states.items():
            card.shown = shown

class Spider():
    def __init__(self, difficulty: Difficulty = Difficulty.EASY, verbose: bool = False):
        difficulty_settings = dict_difficulty_values[difficulty]
        exclude_suits = difficulty_settings["Exclude_suits"]
        deck_count = difficulty_settings["deck_count"]
        self.columns = [Deck(deck_count=0) for _ in range(10)]
        self.deck = Deck(exclude_suits=exclude_suits, deck_count=deck_count)
        self.completed_suits = []
        self.verbose = verbose
        self.turn = 0
        self.undo_history: list[MoveSnapshot] = []
        self.deck.shuffle()
        for i in range(54):
            card = self.deck.deal_card(shown=(i >= 44))
            self.columns[i % 10].cards.append(card)   

    @staticmethod
    def get_first_shown_card_index(cards: list[Card]) -> int:
        for i, card in enumerate(cards):
            if card.shown:
                return i
        return -1

    @staticmethod
    def get_shown_cards_length(cards: list[Card]) -> int:
        first_shown_index = Spider.get_first_shown_card_index(cards)
        if first_shown_index == -1:
            return 0
        return len(cards) - first_shown_index

    @staticmethod
    def is_selectable(cards: list[Card], index: int) -> bool:
        first_shown_index = Spider.get_first_shown_card_index(cards)
        if first_shown_index == -1 or index < first_shown_index or index >= len(cards):
            return False
        for i in range(index, len(cards) - 1):
            if not (cards[i].value == cards[i + 1].value + 1 and cards[i].suit == cards[i + 1].suit):
                return False
        return True

    @staticmethod
    def check_valid_move(columns: list[Deck], from_column_index: int, from_card_index: int, to_column_index: int, verbose: bool = False) -> bool:
        if not is_inbound_index(from_column_index, columns):
            if verbose:
                print(f"Invalid from_column_index: {from_column_index}", file=stderr)
            return False
        if not is_inbound_index(to_column_index, columns):
            if verbose:
                print(f"Invalid to_column_index: {to_column_index}", file=stderr)
            return False
        from_column = columns[from_column_index].cards
        if not from_column:
            if verbose:
                print(f"Column {from_column_index} is empty.", file=stderr)
            return False
        if not is_inbound_index(from_card_index, from_column):
            if verbose:
                print(f"Invalid from_card_index: {from_card_index}", file=stderr)
            return False
        if not Spider.is_selectable(from_column, from_card_index):
            if verbose:
                print(f"Card at index {from_card_index} in Column {from_column_index} is not selectable.", file=stderr)
            return False
        if from_column_index == to_column_index:
            if verbose:
                print(f"Cannot move cards within the same column.", file=stderr)
            return False
        card_to_move = from_column[from_card_index]
        to_column = columns[to_column_index].cards
        if len(to_column) > 0:
            top_card = to_column[-1]
            if not top_card.shown:
                if verbose:
                    print(f"Top card in Column {to_column_index} is not shown.", file=stderr)
                return False
            if not (top_card.value == card_to_move.value + 1):
                if verbose:
                    print(f"Cannot move {card_to_move} to Column {to_column_index}.", file=stderr)
                return False
        return True

    def check_column_for_completed_suits(self, column: list[Card]) -> bool:
        if Spider.get_shown_cards_length(column) >= 13 and column[-13].rank == Rank.KING and Spider.is_selectable(column, len(column) - 13):
            self.completed_suits.append(column[-1].suit)
            self.undo_history.clear()
            for _ in range(13):
                column.pop()
            if len(column) > 0 and not column[-1].shown:
                column[-1].shown = True
            return True
        return False

    def move_card(self, from_column_index: int, from_card_index: int, to_column_index: int) -> bool:
        if not Spider.check_valid_move(self.columns, from_column_index, from_card_index, to_column_index, verbose=self.verbose):
            return False
        from_column = self.columns[from_column_index].cards
        to_column = self.columns[to_column_index].cards
        card_to_move = from_column[from_card_index]
        self.undo_history.append(MoveSnapshot(from_column_index, to_column_index, from_column, to_column))
        to_column.append(card_to_move)
        from_column.pop(from_card_index)
        while len(from_column) > from_card_index:
            card_to_move = from_column[from_card_index]
            to_column.append(card_to_move)
            from_column.pop(from_card_index)
        if len(from_column) > 0 and not from_column[-1].shown:
            from_column[-1].shown = True
        self.check_column_for_completed_suits(to_column)
        self.turn += 1
        return True

    def deal_new_row(self) -> bool:
        if len(self.deck.cards) < 10:
            if self.verbose:
                print("Not enough cards in the deck to deal a new row.")
            return False
        if any(len(column.cards) == 0 for column in self.columns):
            if self.verbose:
                print("Cannot deal a new row when there are empty columns.")
            return False
        for column in self.columns:
            card = self.deck.deal_card(shown=True)
            if card:
                column.cards.append(card)
                self.check_column_for_completed_suits(column.cards)
        if self.verbose:
            print("Dealt a new row of cards.")
        self.undo_history.clear()
        self.turn += 1
        return True

    def undo(self) -> bool:
        if not self.undo_history:
            if self.verbose:
                print("No moves to undo.")
            return False
        last_move = self.undo_history.pop()
        last_move.restore(self.columns)
        self.turn += 1
        if self.verbose:
            print(f"Undid the last move from Column {last_move.from_index + 1} to Column {last_move.to_index + 1}.")
        return True

    def get_score(self) -> int:
        return 500 - self.turn + len(self.completed_suits) * 100

    def is_game_won(self) -> bool:
        return len(self.completed_suits) == 8

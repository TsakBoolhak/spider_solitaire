from pathlib import Path

from PySide6.QtSvg import QSvgRenderer

from spider import Card, Rank, Suit


class CardAssets:
    RANK_NAMES = {
        Rank.TWO: "2",
        Rank.THREE: "3",
        Rank.FOUR: "4",
        Rank.FIVE: "5",
        Rank.SIX: "6",
        Rank.SEVEN: "7",
        Rank.EIGHT: "8",
        Rank.NINE: "9",
        Rank.TEN: "10",
        Rank.JACK: "jack",
        Rank.QUEEN: "queen",
        Rank.KING: "king",
        Rank.ACE: "ace",
    }

    SUIT_NAMES = {
        Suit.CLUBS: "clubs",
        Suit.DIAMONDS: "diamonds",
        Suit.HEARTS: "hearts",
        Suit.SPADES: "spades",
    }

    def __init__(self, preset: str = "default"):
        self.preset_path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "cards"
            / preset
        )
        self._renderer_cache: dict[Path, QSvgRenderer] = {}
    
    def get_front_path(self, card: Card) -> Path:
        return self.get_card_path(card.rank, card.suit)
    
    def get_card_path(self, rank: Rank, suit: Suit) -> Path:
        rank = self.RANK_NAMES[rank]
        suit = self.SUIT_NAMES[suit]

        path = self.preset_path / "fronts" / suit / f"{rank} of {suit}.svg"

        if not path.is_file():
            raise FileNotFoundError(f"Card asset not found: {path}")
        
        return path

    def get_back_path(self) -> Path:
        path = self.preset_path / "backs" / "card back blue.svg"

        if not path.is_file():
            raise FileNotFoundError(f"Card back asset not found: {path}")
        
        return path

    def get_renderer(self, path: Path) -> QSvgRenderer:
        path = path.resolve()

        if path not in self._renderer_cache:
            renderer = QSvgRenderer(str(path))

            if not renderer.isValid():
                raise ValueError(f"Invalid SVG asset: {path}")

            self._renderer_cache[path] = renderer

        return self._renderer_cache[path]
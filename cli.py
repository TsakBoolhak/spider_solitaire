from spider import Spider, Difficulty, Deck, Card, Suit, Rank

def display_column(column_id: int, column: Deck)-> None:
    i: int = 0
    has_shown_card: bool = False
    output: str = f"Column {column_id}:"
    while i < len(column.cards):
        card: Card = column.cards[i]
        if card.shown:
            if not has_shown_card:
                if i > 0:
                    output += f" ({i} Unshown cards)"
                has_shown_card = True
            output += f" {card.rank.value}{card.suit.value}"
        i += 1
    output += "\n"
    print(output)

def display_columns(columns: list[Deck]) -> None:
    for i, column in enumerate(columns):
        display_column(i + 1, column)

def display_deck(deck: Deck):
    print(f"Deck: {len(deck.cards)} cards remaining\n")

def display_completed_suits(completed_suits: list[Suit]) -> None:
    print(f"Completed Suits:{' None' if not completed_suits else ''}", end='')
    for suit in completed_suits:
        print(f" {Rank.KING.value}{suit.value}", end='')
    print("\n")

def display_game_state(spider_game: Spider) -> None:
        print("-----\n")
        print(f"Turn: {spider_game.turn}")
        print(f"Score: {spider_game.get_score()}")
        display_columns(spider_game.columns)
        display_completed_suits(spider_game.completed_suits)
        display_deck(spider_game.deck)
        if spider_game.is_game_won():
            print("Congratulations! You've won the game!")

def main():
    spider_game = Spider(difficulty=Difficulty.EASY, verbose=True)
    stop = False
    while spider_game.is_game_won() == False and stop == False:
        display_game_state(spider_game)
        commands = [str(i) for i in range (11)]
        commands.append("U")
        commands.append("Q")
        print("Input your choice: 0 to deal a new row , 1-10 to pick a card to move from the corresponding column, U to undo, Q to quit")
        user_input = input().upper()
        if user_input not in commands:
            print("Invalid choice.")
            continue
        if user_input == "Q":
            print("Thanks for playing!")
            exit(0)
        if user_input == "U":
            spider_game.undo()
            continue
        num = int(user_input)
        if num == 0:
            spider_game.deal_new_row()
        else:
            selected_column = num - 1
            while True:
                commands = [str(i) for i in range(len(spider_game.columns[selected_column].cards) + 1)]
                i = 0
                print("Input your choice: 0=Go Back", end ="")
                while i < len(spider_game.columns[selected_column].cards):
                    card = spider_game.columns[selected_column].cards[i]
                    if card.shown:
                        print(f" {i + 1}={card.rank.value}{card.suit.value}", end ="")
                    i = i + 1
                print("")
                user_input = input()
                if user_input not in commands:
                    print("Invalid choice.")
                    continue
                num = int(user_input)
                if num == 0:
                    break
                selected_card = num - 1
                has_moved = False
                while True:
                    commands = [str(i) for i in range (11)]
                    print("Input your choice: 0=Go Back, , 1-10 to pick the destination Column.")
                    user_input = input()
                    if user_input not in commands:
                        print("Invalid choice.")
                        continue
                    num = int(user_input)
                    if num == 0:
                        break
                    has_moved = spider_game.move_card(selected_column, selected_card, num - 1)
                    break
                if has_moved:
                    break
    display_game_state(spider_game)

if __name__ == "__main__":
    raise SystemExit(main())
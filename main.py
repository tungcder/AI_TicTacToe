import time

from game import Game
from ui.pygame_ui import run_game


def main():
    game = Game(size=10, win_length=5)
    run_game(game)
        


if __name__ == "__main__":
    main()
from game import Game
from ui.pygame_ui import run_game


def main():
    game = Game()
    # Giao diện dùng Minimax; mức độ khó quyết định độ sâu tìm kiếm.
    run_game(game)


if __name__ == "__main__":
    main()
